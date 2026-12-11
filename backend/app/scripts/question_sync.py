"""Guarded, insert-only synchronization of question banks into production.

Local database is fixed to 127.0.0.1:5432/ssc_prep.  Production is reached only
through the process-level DATABASE_URL using the same Neon target validation as
``app.scripts.neon_beta_db``; this module never reads .env or any other source.

Reports contain natural keys, UUIDs, counts and status flags only.  Question
text, option text, explanations, credentials, emails and token hashes are never
printed.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import enum
import hashlib
import re
import sys
import unicodedata
import uuid
from typing import Mapping, Sequence

from sqlalchemy import (
    Boolean,
    Enum as SAEnum,
    Integer,
    String,
    Text,
    Uuid,
    bindparam,
    create_engine,
    inspect,
    text,
)
from sqlalchemy.engine import Connection, URL
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import NullPool

from app.scripts.neon_beta_db import (
    EXPECTED_DATABASE,
    EXPECTED_ROLE,
    BetaDatabaseError,
    _safe_postgres_diagnostic,
    beta_url_from_environment,
)


LOCAL_DATABASE_URL = "postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep"
PRODUCTION_CONFIRMATION = "SYNC VERIFIED QUESTION BANKS TO ssc-prep-beta/neondb"
_WHITESPACE = re.compile(r"\s+")
_URL_NAMESPACE = uuid.UUID("6f9619ff-8b86-d011-b42d-00cf4fc964ff")

INSERT_BATCH_SIZE = 50
"""Questions per bounded INSERT batch (well below SQLite's 999 parameters)."""
OPTION_BATCH_SIZE = 25
"""Questions whose options share one bounded INSERT batch."""
PRODUCTION_LOCK_TIMEOUT = "15s"
PRODUCTION_STATEMENT_TIMEOUT = "300s"

_EXPECTED_INSERT_SCHEMA = {
    "questions": {
        "id": ("uuid", False),
        "chapter_id": ("uuid", False),
        "question_text": ("text", False),
        "image_url": ("text", True),
        "explanation": ("text", True),
        "difficulty": ("enum:difficulty_level", False),
        "is_pyq": ("boolean", False),
        "pyq_year": ("integer", True),
        "pyq_exam_name": ("varchar", True),
        "source": ("varchar", True),
        "is_active": ("boolean", False),
        "section": ("varchar", True),
    },
    "question_options": {
        "id": ("uuid", False),
        "question_id": ("uuid", False),
        "option_key": ("varchar", False),
        "option_text": ("text", False),
        "display_order": ("integer", False),
        "is_correct": ("boolean", False),
    },
}
"""Every column written by the importer, with its expected type family/nullability."""
_COMPATIBLE_TYPE_TOKENS = {
    "uuid": {"uuid"},
    "text": {"text", "varchar"},
    "varchar": {"varchar", "text"},
    "boolean": {"boolean"},
    "integer": {"integer", "smallint", "bigint"},
}


def normalize_text(value: str | None) -> str:
    """Normalize text for identity comparison only; never returned in reports."""
    if not value:
        return ""
    normalized = unicodedata.normalize("NFC", value.replace("\u00a0", " "))
    return _WHITESPACE.sub(" ", normalized).strip().casefold()


def question_fingerprint(
    question_text: str | None,
    options: Sequence[tuple[str, str | None, bool]],
    image_url: str | None = None,
) -> str:
    """Stable identity from text, option content/correctness and image presence.

    ``image_url`` contributes only a has-image flag, so environment-specific
    storage paths cannot create false mismatches between local and production.
    """
    parts = [
        normalize_text(question_text),
        f"image:{int(bool(image_url and str(image_url).strip()))}",
    ]
    for key, option_text, is_correct in sorted(
        (str(key).strip().upper(), normalize_text(option_text), bool(is_correct))
        for key, option_text, is_correct in options
    ):
        parts.append(f"{key}:{option_text}:{int(is_correct)}")
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


def option_integrity_reasons(options: Sequence[tuple[str, str | None, bool]]) -> list[str]:
    """Explain why an option set is not a valid single-answer MCQ (no text)."""
    reasons: list[str] = []
    keys = [key for key, _, _ in options]
    if len(set(keys)) != len(keys):
        reasons.append("duplicate_option_keys")
    if len(options) not in (4, 5):
        reasons.append(f"option_count:{len(options)}")
    if set(keys) not in ({"A", "B", "C", "D"}, {"A", "B", "C", "D", "E"}):
        reasons.append("option_keys_not_abcd_or_abcde")
    if any(not (option_text or "").strip() for _, option_text, _ in options):
        reasons.append("blank_option_text")
    correct = sum(1 for _, _, is_correct in options if is_correct)
    if correct != 1:
        reasons.append(f"correct_answer_count:{correct}")
    return reasons


def valid_options(options: Sequence[tuple[str, str | None, bool]]) -> bool:
    return not option_integrity_reasons(options)


def _table_columns(inspector, table: str) -> set[str]:
    if table not in inspector.get_table_names():
        return set()
    return {column["name"] for column in inspector.get_columns(table)}


def _column_type_token(column_type) -> str:
    """Classify a reflected column type without touching any stored value."""
    if isinstance(column_type, SAEnum):
        return f"enum:{column_type.name}"
    if isinstance(column_type, Uuid):
        return "uuid"
    if isinstance(column_type, Boolean):
        return "boolean"
    if isinstance(column_type, Integer):
        return "integer"
    if isinstance(column_type, Text):
        return "text"
    if isinstance(column_type, String):
        return "varchar"
    return type(column_type).__name__.lower()


def _type_token_compatible(expected: str, actual: str) -> bool:
    if expected.startswith("enum:"):
        return expected == actual
    return actual in _COMPATIBLE_TYPE_TOKENS.get(expected, {expected})


def validate_production_insert_schema(connection: Connection) -> None:
    """Fail before writing if an INSERT target column is absent or incompatible.

    Non-PostgreSQL test databases enforce column presence only; PostgreSQL also
    checks the type family and nullability of every written column.  Messages
    contain table/column names and expected/actual kinds, never row values.
    """
    inspector = inspect(connection)
    tables = set(inspector.get_table_names())
    strict = connection.dialect.name == "postgresql"
    problems: list[str] = []
    for table, expected_columns in _EXPECTED_INSERT_SCHEMA.items():
        if table not in tables:
            problems.append(f"{table}: table missing")
            continue
        actual_columns = {
            column["name"]: column for column in inspector.get_columns(table)
        }
        for name, (expected_token, expected_nullable) in expected_columns.items():
            column = actual_columns.get(name)
            if column is None:
                problems.append(f"{table}.{name}: column missing")
                continue
            if not strict:
                continue
            actual_token = _column_type_token(column["type"])
            if not _type_token_compatible(expected_token, actual_token):
                problems.append(
                    f"{table}.{name}: expected {expected_token}, found {actual_token}"
                )
            actual_nullable = bool(column.get("nullable", True))
            if actual_nullable != expected_nullable:
                problems.append(
                    f"{table}.{name}: expected nullable={expected_nullable}, "
                    f"found nullable={actual_nullable}"
                )
    if problems:
        details = "; ".join(problems[:20])
        if len(problems) > 20:
            details += f"; ... {len(problems) - 20} more"
        raise BetaDatabaseError(
            "production schema", "PRODUCTION_SCHEMA_MISMATCH",
            "Production schema does not accept the insert payload: " + details + ".",
        )


def load_catalog(connection: Connection) -> dict:
    """Load exams/subjects/chapters keyed by natural keys (slugs), never UUIDs."""
    inspector = inspect(connection)
    tables = set(inspector.get_table_names())
    missing = {"exams", "subjects", "chapters"} - tables
    if missing:
        raise BetaDatabaseError(
            "catalog discovery", "CATALOG_TABLES_MISSING",
            "Required catalog tables are missing: " + ", ".join(sorted(missing)) + ".",
        )
    chapter_columns = _table_columns(inspector, "chapters")
    subcategory_join = ""
    subcategory_expr = "NULL"
    subcategory_name_expr = "NULL"
    if "subcategories" in tables and "subcategory_id" in chapter_columns:
        subcategory_join = "LEFT JOIN subcategories sc ON sc.id = c.subcategory_id"
        subcategory_expr = "sc.slug"
        subcategory_name_expr = "sc.name"
    rows = connection.execute(text(
        f"""
        SELECT e.slug AS exam_slug, e.name AS exam_name, e.id AS exam_id,
               s.slug AS subject_slug, s.name AS subject_name,
               s.id AS subject_id,
               c.slug AS chapter_slug, c.name AS chapter_name, c.id AS chapter_id,
               {subcategory_expr} AS subcategory_slug,
               {subcategory_name_expr} AS subcategory_name
        FROM chapters c
        JOIN subjects s ON s.id = c.subject_id
        JOIN exams e ON e.id = s.exam_id
        {subcategory_join}
        ORDER BY e.slug, s.slug, c.slug, c.name
        """
    )).mappings().all()

    exams: dict[str, dict] = {}
    subjects: dict[tuple[str, str], dict] = {}
    chapters: dict[tuple[str, str, str], list[dict]] = {}
    subcategories: dict[tuple[str, str, str], dict] = {}
    for row in rows:
        exams.setdefault(row["exam_slug"], {"slug": row["exam_slug"], "name": row["exam_name"], "id": str(row["exam_id"])})
        subjects.setdefault(
            (row["exam_slug"], row["subject_slug"]),
            {"slug": row["subject_slug"], "name": row["subject_name"], "id": str(row["subject_id"])},
        )
        chapters.setdefault(
            (row["exam_slug"], row["subject_slug"], row["chapter_slug"]), []
        ).append(
            {
                "id": str(row["chapter_id"]),
                "name": row["chapter_name"],
                "subcategory_slug": row["subcategory_slug"],
                "subcategory_name": row["subcategory_name"],
            }
        )
        if row["subcategory_slug"]:
            subcategories.setdefault(
                (row["exam_slug"], row["subject_slug"], row["subcategory_slug"]),
                {"slug": row["subcategory_slug"], "name": row["subcategory_name"]},
            )
    if "subcategories" in tables and "subject_id" in _table_columns(inspector, "subcategories"):
        for row in connection.execute(text(
            "SELECT e.slug AS exam_slug, s.slug AS subject_slug, "
            "sc.slug AS subcategory_slug, sc.name AS subcategory_name "
            "FROM subcategories sc "
            "JOIN subjects s ON s.id = sc.subject_id "
            "JOIN exams e ON e.id = s.exam_id"
        )).mappings().all():
            subcategories[(row["exam_slug"], row["subject_slug"], row["subcategory_slug"])] = {
                "slug": row["subcategory_slug"],
                "name": row["subcategory_name"],
            }
    return {
        "exams": exams,
        "subjects": subjects,
        "chapters": chapters,
        "subcategories": subcategories,
        "ambiguous_chapter_keys": {
            "/".join(key): value for key, value in chapters.items() if len(value) > 1
        },
    }


def collect_chapter_question_index(connection: Connection) -> dict[str, dict]:
    """Index questions per chapter by fingerprint with aggregate metadata only."""
    inspector = inspect(connection)
    question_columns = _table_columns(inspector, "questions")
    option_columns = _table_columns(inspector, "question_options")
    if "chapter_id" not in question_columns:
        raise BetaDatabaseError(
            "question discovery", "QUESTIONS_TABLE_MISSING",
            "The questions table is missing chapter_id; cannot build a synchronization index.",
        )
    section_expr = "q.section" if "section" in question_columns else "NULL"
    active_expr = "q.is_active" if "is_active" in question_columns else "true"
    pyq_expr = "q.is_pyq" if "is_pyq" in question_columns else "false"
    option_join = (
        "LEFT JOIN question_options o ON o.question_id = q.id"
        if "question_id" in option_columns
        else "LEFT JOIN (SELECT CAST(NULL AS TEXT) AS question_id, CAST(NULL AS TEXT) AS option_key, "
        "CAST(NULL AS TEXT) AS option_text, CAST(NULL AS BOOLEAN) AS is_correct, "
        "CAST(NULL AS INTEGER) AS display_order) o ON false"
    )
    rows = connection.execute(text(
        f"""
        SELECT q.id AS question_id, q.chapter_id AS chapter_id, q.question_text AS question_text,
               q.image_url AS image_url,
               {section_expr} AS section, {active_expr} AS is_active, {pyq_expr} AS is_pyq,
               o.option_key AS option_key, o.option_text AS option_text,
               o.is_correct AS is_correct
        FROM questions q
        {option_join}
        ORDER BY q.id, o.display_order
        """
    )).mappings().all()

    questions: dict[str, dict] = {}
    current: dict | None = None
    for row in rows:
        question_id = str(row["question_id"])
        if current is None or current["id"] != question_id:
            if current is not None:
                questions[current["id"]] = current
            current = {
                "id": question_id,
                "chapter_id": str(row["chapter_id"]),
                "question_text": row["question_text"],
                "image_url": row["image_url"],
                "section": row["section"],
                "is_active": bool(row["is_active"]),
                "is_pyq": bool(row["is_pyq"]),
                "options": [],
            }
        if row["option_key"] is not None:
            current["options"].append(
                (row["option_key"], row["option_text"], bool(row["is_correct"]))
            )
    if current is not None:
        questions[current["id"]] = current

    index: dict[str, dict] = {}
    for question in questions.values():
        chapter = index.setdefault(question["chapter_id"], _empty_chapter_index())
        fingerprint = question_fingerprint(
            question["question_text"], question["options"], question["image_url"]
        )
        reasons = option_integrity_reasons(question["options"])
        chapter["total_questions"] += 1
        if question["is_active"]:
            chapter["active_questions"] += 1
            if question["section"] is not None:
                chapter["active_sectioned"] += 1
            if reasons:
                chapter["invalid_active_records"].append(
                    {"id": question["id"], "reasons": reasons}
                )
        chapter["fingerprint_records"].setdefault(fingerprint, []).append(
            {
                "id": question["id"],
                "section": question["section"],
                "is_active": question["is_active"],
                "is_pyq": question["is_pyq"],
                "valid_options": not reasons,
            }
        )

    for chapter in index.values():
        chapter["invalid_active_options"] = len(chapter["invalid_active_records"])
        for fingerprint, records in chapter["fingerprint_records"].items():
            # Prefer an active, valid representative; otherwise keep the first
            # (rows are ordered by question ID, so this is deterministic).
            retained = next(
                (record for record in records if record["is_active"] and record["valid_options"]),
                records[0],
            )
            chapter["fingerprints"][fingerprint] = {
                "id": retained["id"],
                "section": retained["section"],
                "is_active": retained["is_active"],
                "is_pyq": retained["is_pyq"],
                "valid_options": retained["valid_options"],
            }
            if len(records) > 1:
                chapter["duplicate_fingerprints"][fingerprint] = len(records) - 1
    return index


def _empty_chapter_index() -> dict:
    return {
        "fingerprints": {},
        "fingerprint_records": {},
        "duplicate_fingerprints": {},
        "invalid_active_records": [],
        "total_questions": 0,
        "active_questions": 0,
        "active_sectioned": 0,
        "invalid_active_options": 0,
    }


def _active_fingerprint_count(index: Mapping[str, Mapping], chapters: Sequence[Mapping]) -> int:
    active: set[str] = set()
    for chapter in chapters:
        chapter_index = index.get(chapter["id"], _empty_chapter_index())
        active |= {
            fingerprint
            for fingerprint, record in chapter_index["fingerprints"].items()
            if record["is_active"]
        }
    return len(active)


def _invalid_active_count(index: Mapping[str, Mapping], chapters: Sequence[Mapping]) -> int:
    return sum(
        len(index.get(chapter["id"], _empty_chapter_index()).get("invalid_active_records", []))
        for chapter in chapters
    )


def build_reconciliation(
    local_catalog: Mapping,
    production_catalog: Mapping,
    local_index: Mapping[str, Mapping],
    production_index: Mapping[str, Mapping],
) -> dict:
    """Compare both sides using exam/subject/chapter slugs and fingerprint sets."""
    entries: list[dict] = []
    for key, local_chapters in sorted(local_catalog["chapters"].items()):
        exam_slug, subject_slug, chapter_slug = key
        production_chapters = production_catalog["chapters"].get(key, [])
        entry = {
            "exam": exam_slug,
            "subject": subject_slug,
            "chapter": chapter_slug,
            "local_chapter_ids": [chapter["id"] for chapter in local_chapters],
            "production_chapter_ids": [chapter["id"] for chapter in production_chapters],
            "status": "ok",
            "local_active": 0,
            "production_active": 0,
            "missing_active_questions": 0,
            "existing_active_questions": 0,
            "production_only_active_questions": 0,
            "section_mismatches": 0,
            "duplicate_local_fingerprints": 0,
            "blocked_active_questions": 0,
            "invalid_active_questions": 0,
        }
        if not production_chapters:
            entry["status"] = "missing_chapter_in_production"
            entry["local_active"] = _active_fingerprint_count(local_index, local_chapters)
            entry["missing_active_questions"] = entry["local_active"]
            entry["blocked_active_questions"] = entry["local_active"]
            entry["invalid_active_questions"] = _invalid_active_count(
                local_index, local_chapters
            )
        elif len(local_chapters) != 1 or len(production_chapters) != 1:
            entry["status"] = "manual_mapping_required"
            entry["local_active"] = _active_fingerprint_count(local_index, local_chapters)
            entry["blocked_active_questions"] = entry["local_active"]
            entry["invalid_active_questions"] = _invalid_active_count(
                local_index, local_chapters
            )
            entry["production_active"] = _active_fingerprint_count(
                production_index, production_chapters
            )
        else:
            entry["invalid_active_questions"] = _invalid_active_count(
                local_index, local_chapters
            )
            local = local_index.get(local_chapters[0]["id"], _empty_chapter_index())
            production = production_index.get(production_chapters[0]["id"], _empty_chapter_index())
            local_active = {
                fingerprint for fingerprint, record in local["fingerprints"].items() if record["is_active"]
            }
            production_active = {
                fingerprint for fingerprint, record in production["fingerprints"].items() if record["is_active"]
            }
            entry["local_active"] = len(local_active)
            entry["production_active"] = len(production_active)
            entry["missing_active_questions"] = len(local_active - production_active)
            entry["existing_active_questions"] = len(local_active & production_active)
            entry["production_only_active_questions"] = len(production_active - local_active)
            entry["section_mismatches"] = sum(
                1
                for fingerprint in local_active & production_active
                if local["fingerprints"][fingerprint]["section"]
                != production["fingerprints"][fingerprint]["section"]
            )
            entry["duplicate_local_fingerprints"] = len(local["duplicate_fingerprints"])
            if entry["missing_active_questions"]:
                entry["status"] = "needs_question_import"
            elif entry["section_mismatches"]:
                entry["status"] = "needs_section_backfill"
        entries.append(entry)

    production_only_chapters = sorted(
        "/".join(key) for key in production_catalog["chapters"] if key not in local_catalog["chapters"]
    )
    production_only_active = sum(
        _active_fingerprint_count(production_index, production_catalog["chapters"][key])
        for key in production_catalog["chapters"]
        if key not in local_catalog["chapters"]
    )
    production_only_subjects = sorted(
        "/".join(key) for key in production_catalog["subjects"] if key not in local_catalog["subjects"]
    )
    missing_subjects = sorted(
        "/".join(key) for key in local_catalog["subjects"] if key not in production_catalog["subjects"]
    )
    return {
        "chapters": entries,
        "missing_subjects": missing_subjects,
        "production_only_subjects": production_only_subjects,
        "production_only_chapters": production_only_chapters,
        "ambiguous_local_chapter_keys": local_catalog["ambiguous_chapter_keys"],
        "ambiguous_production_chapter_keys": production_catalog["ambiguous_chapter_keys"],
        "totals": {
            "local_active": sum(entry["local_active"] for entry in entries),
            "production_active": (
                sum(entry["production_active"] for entry in entries) + production_only_active
            ),
            "missing_active_questions": sum(entry["missing_active_questions"] for entry in entries),
            "existing_active_questions": sum(entry["existing_active_questions"] for entry in entries),
            "production_only_active_questions": (
                sum(entry["production_only_active_questions"] for entry in entries)
                + production_only_active
            ),
            "section_mismatches": sum(entry["section_mismatches"] for entry in entries),
            "blocked_active_questions": sum(
                entry["blocked_active_questions"] for entry in entries
            ),
            "manual_mapping_active_questions": sum(
                entry["blocked_active_questions"]
                for entry in entries
                if entry["status"] == "manual_mapping_required"
            ),
            "invalid_active_questions": sum(
                entry["invalid_active_questions"] for entry in entries
            ),
            "chapters_missing_in_production": sum(
                1 for entry in entries if entry["status"] == "missing_chapter_in_production"
            ),
            "chapters_manual_mapping": sum(
                1 for entry in entries if entry["status"] == "manual_mapping_required"
            ),
        },
    }


def build_duplicate_audit(local_catalog: Mapping, local_index: Mapping[str, Mapping]) -> list[dict]:
    """Group duplicate fingerprints by natural chapter key; never returns text."""
    groups: list[dict] = []
    for key, chapters in sorted(local_catalog["chapters"].items()):
        exam, subject, chapter_slug = key
        for chapter in chapters:
            data = local_index.get(chapter["id"], _empty_chapter_index())
            for fingerprint, records in data.get("fingerprint_records", {}).items():
                if len(records) < 2:
                    continue
                retained = data["fingerprints"][fingerprint]
                groups.append(
                    {
                        "exam": exam,
                        "subject": subject,
                        "chapter": chapter_slug,
                        "chapter_id": chapter["id"],
                        "fingerprint": fingerprint,
                        "record_count": len(records),
                        "active_count": sum(1 for record in records if record["is_active"]),
                        "retained_question_id": retained["id"],
                        "retained_is_active": retained["is_active"],
                        "duplicate_question_ids": [
                            record["id"] for record in records if record["id"] != retained["id"]
                        ],
                    }
                )
    return groups


def build_integrity_audit(local_catalog: Mapping, local_index: Mapping[str, Mapping]) -> list[dict]:
    """List active invalid-option questions with IDs and validation reasons only."""
    findings: list[dict] = []
    for key, chapters in sorted(local_catalog["chapters"].items()):
        exam, subject, chapter_slug = key
        for chapter in chapters:
            data = local_index.get(chapter["id"], _empty_chapter_index())
            for record in data.get("invalid_active_records", []):
                findings.append(
                    {
                        "exam": exam,
                        "subject": subject,
                        "chapter": chapter_slug,
                        "chapter_id": chapter["id"],
                        "question_id": record["id"],
                        "reasons": record["reasons"],
                    }
                )
    return findings


def build_insert_plan(
    reconciliation: Mapping,
    local_index: Mapping[str, Mapping],
    production_index: Mapping[str, Mapping],
    local_catalog: Mapping,
    *,
    exam: str | None = None,
    subject: str | None = None,
    chapter: str | None = None,
) -> dict:
    """Plan insert-only imports for unambiguously matched, filtered chapters.

    ``local_index`` only contains chapters that have question rows. A chapter
    present in ``local_catalog`` with zero questions is a valid empty chapter;
    a chapter ID absent from the catalog is an unresolved mapping and blocks.
    """
    inserts: list[dict] = []
    blocked: list[dict] = []
    excluded_invalid: list[dict] = []
    matched_chapters: list[str] = []
    catalog_chapter_ids = {
        chapter_row["id"]
        for group in local_catalog["chapters"].values()
        for chapter_row in group
    }
    filters = {"exam": exam, "subject": subject, "chapter": chapter}
    for entry in reconciliation["chapters"]:
        if exam and entry["exam"] != exam:
            continue
        if subject and entry["subject"] != subject:
            continue
        if chapter and entry["chapter"] != chapter:
            continue
        key = f"{entry['exam']}/{entry['subject']}/{entry['chapter']}"
        matched_chapters.append(key)
        if entry["status"] in {"manual_mapping_required", "missing_chapter_in_production"}:
            blocked.append(
                {
                    "key": key,
                    "reason": entry["status"],
                    "blocked_active_questions": entry["blocked_active_questions"],
                }
            )
            continue
        if len(entry["local_chapter_ids"]) != 1 or len(entry["production_chapter_ids"]) != 1:
            continue
        local_chapter_id = entry["local_chapter_ids"][0]
        if local_chapter_id not in catalog_chapter_ids:
            blocked.append(
                {
                    "key": key,
                    "reason": "local_chapter_not_in_catalog",
                    "blocked_active_questions": entry["local_active"],
                }
            )
            continue
        local = local_index.get(local_chapter_id, _empty_chapter_index())
        production_chapter_id = entry["production_chapter_ids"][0]
        production = production_index.get(production_chapter_id, _empty_chapter_index())
        invalid_by_id = {
            record["id"]: record["reasons"]
            for record in local.get("invalid_active_records", [])
        }
        for fingerprint, record in local["fingerprints"].items():
            if not record["is_active"] or fingerprint in production["fingerprints"]:
                continue
            if not record["valid_options"]:
                excluded_invalid.append(
                    {
                        "local_question_id": record["id"],
                        "key": key,
                        "reasons": invalid_by_id.get(record["id"], ["invalid_options"]),
                    }
                )
                continue
            inserts.append(
                {
                    "local_question_id": record["id"],
                    "production_chapter_id": production_chapter_id,
                    "fingerprint": fingerprint,
                    "local_section": record["section"],
                    "key": key,
                }
            )
    return {
        "inserts": inserts,
        "blocked": blocked,
        "excluded_invalid": excluded_invalid,
        "matched_chapter_keys": matched_chapters,
        "filters": filters,
    }


CATALOG_CONFIRMATION = "RESTORE SSC CATALOG TO ssc-prep-beta/neondb"


def build_catalog_insert_plan(local_catalog: Mapping, production_catalog: Mapping) -> dict:
    """Plan insert-only subjects/chapters using natural keys; never reassign.

    GK/GS chapters are scoped by subcategory, so the three ``introduction``
    chapters are matched deterministically by subcategory rather than slug.
    """
    subjects: list[dict] = []
    chapters: list[dict] = []
    subcategories: dict[tuple[str, str, str], dict] = {}
    conflicts: set[tuple[str, str]] = set()
    skipped_subjects = 0
    skipped_chapters = 0
    skipped_subcategories = 0

    for key, subject in sorted(local_catalog["subjects"].items()):
        if key in production_catalog["subjects"]:
            skipped_subjects += 1
        else:
            subjects.append({"exam": key[0], "subject": key[1], "name": subject["name"]})

    local_subcategory_names: dict[tuple[str, str, str], set[str]] = {}
    for key, group in local_catalog["chapters"].items():
        exam, subject, _ = key
        if subject != "gk-gs":
            continue
        for chapter in group:
            scope = chapter.get("subcategory_slug")
            if scope and chapter.get("subcategory_name"):
                local_subcategory_names.setdefault(
                    (exam, subject, scope), set()
                ).add(chapter["subcategory_name"])

    production_scoped: dict[tuple[str, str, str, str], Mapping] = {}
    for key, group in production_catalog["chapters"].items():
        exam, subject, slug = key
        for chapter in group:
            scope = (chapter.get("subcategory_slug") or "") if subject == "gk-gs" else ""
            scoped_key = (exam, subject, scope, slug)
            if scoped_key in production_scoped:
                conflicts.add((f"{exam}/{subject}/{slug}", "duplicate_production_scope"))
                continue
            production_scoped[scoped_key] = chapter

    local_scoped: dict[tuple[str, str, str, str], Mapping] = {}
    for key, group in local_catalog["chapters"].items():
        exam, subject, slug = key
        scopes: set[str] = set()
        for chapter in group:
            scope = (chapter.get("subcategory_slug") or "") if subject == "gk-gs" else ""
            scoped_key = (exam, subject, scope, slug)
            if scoped_key in local_scoped:
                conflicts.add((f"{exam}/{subject}/{slug}", "duplicate_local_scope"))
                continue
            local_scoped[scoped_key] = chapter
            scopes.add(scope)
        for production_key in production_scoped:
            if (
                production_key[:2] == (exam, subject)
                and production_key[3] == slug
                and production_key[2] not in scopes
            ):
                conflicts.add(
                    (
                        f"{exam}/{subject}/{slug}",
                        f"unverified_production_scope:{production_key[2] or 'none'}",
                    )
                )

    referenced_scopes = sorted(
        {scoped_key[:3] for scoped_key in local_scoped if scoped_key[2]}
    )
    for exam, subject, scope in referenced_scopes:
        subcategory_key = (exam, subject, scope)
        if subcategory_key in production_catalog.get("subcategories", {}):
            skipped_subcategories += 1
        elif subcategory_key not in subcategories:
            names = local_subcategory_names.get(subcategory_key, set())
            if len(names) != 1:
                conflicts.add(
                    (
                        f"{exam}/{subject}/{scope}",
                        "subcategory_name_missing" if not names else "ambiguous_subcategory_name",
                    )
                )
            else:
                subcategories[subcategory_key] = {
                    "exam": exam,
                    "subject": subject,
                    "slug": scope,
                    "name": next(iter(names)),
                }

    for scoped_key, chapter in sorted(local_scoped.items()):
        exam, subject, scope, slug = scoped_key
        if scoped_key in production_scoped:
            skipped_chapters += 1
            continue
        chapters.append(
            {
                "exam": exam,
                "subject": subject,
                "scope": scope or None,
                "slug": slug,
                "name": chapter["name"],
            }
        )

    return {
        "subjects": subjects,
        "subcategories": list(subcategories.values()),
        "chapters": chapters,
        "conflicts": [
            {"key": key, "reason": reason} for key, reason in sorted(conflicts)
        ],
        "skipped_subjects": skipped_subjects,
        "skipped_subcategories": skipped_subcategories,
        "skipped_chapters": skipped_chapters,
    }


def apply_catalog_plan(
    production_connection: Connection,
    plan: Mapping,
    confirmation: str,
) -> dict:
    """Insert missing subjects/chapters only. Never updates or deletes."""
    if confirmation != CATALOG_CONFIRMATION:
        raise BetaDatabaseError(
            "production confirmation", "CONFIRMATION_REQUIRED",
            "Catalog writes require the exact confirmation string.",
        )
    if plan["conflicts"]:
        raise BetaDatabaseError(
            "catalog mapping", "CATALOG_MAPPING_UNRESOLVED",
            "Ambiguous catalog mappings must be resolved before any catalog write.",
        )
    inspector = inspect(production_connection)
    tables = set(inspector.get_table_names())
    subject_columns = _table_columns(inspector, "subjects")
    subcategory_columns = _table_columns(inspector, "subcategories")
    chapter_columns = _table_columns(inspector, "chapters")
    if "subcategories" not in tables and (
        plan.get("subcategories") or any(item["scope"] for item in plan["chapters"])
    ):
        raise BetaDatabaseError(
            "catalog mapping", "SUBCATEGORY_TABLE_MISSING",
            "GK/GS catalog restoration requires the subcategories table.",
        )
    if "subcategories" in tables and "subject_id" not in subcategory_columns:
        raise BetaDatabaseError(
            "catalog mapping", "SUBCATEGORY_SUBJECT_COLUMN_MISSING",
            "The subcategories table has no subject_id; natural-key mapping is ambiguous.",
        )

    exam_ids = {
        row[0]: str(row[1])
        for row in production_connection.execute(text("SELECT slug, id FROM exams")).all()
    }
    subject_ids = {
        (row[0], row[1]): str(row[2])
        for row in production_connection.execute(text(
            "SELECT e.slug, s.slug, s.id FROM subjects s JOIN exams e ON e.id = s.exam_id"
        )).all()
    }
    subcategory_ids = (
        {
            (str(row[0]), row[1]): str(row[2])
            for row in production_connection.execute(text(
                "SELECT subject_id, slug, id FROM subcategories"
            )).all()
        }
        if "subcategories" in tables else {}
    )

    inserted_subjects = skipped_subjects = 0
    for item in plan["subjects"]:
        if (item["exam"], item["subject"]) in subject_ids:
            skipped_subjects += 1
            continue
        exam_id = exam_ids.get(item["exam"])
        if exam_id is None:
            raise BetaDatabaseError(
                "catalog mapping", "PRODUCTION_EXAM_MISSING",
                "A planned subject references a production exam slug that does not exist.",
            )
        new_id = str(uuid.uuid4())
        values = {"id": new_id, "exam_id": exam_id, "name": item["name"], "slug": item["subject"]}
        if "display_order" in subject_columns:
            values["display_order"] = 0
        if "is_active" in subject_columns:
            values["is_active"] = True
        production_connection.execute(
            text(
                f"INSERT INTO subjects ({', '.join(values)}) "
                f"VALUES ({', '.join(':' + key for key in values)}) ON CONFLICT DO NOTHING"
            ),
            values,
        )
        stored = production_connection.execute(
            text("SELECT id FROM subjects WHERE exam_id = :exam AND slug = :slug"),
            {"exam": exam_id, "slug": item["subject"]},
        ).scalar_one()
        subject_ids[(item["exam"], item["subject"])] = str(stored)
        if str(stored) == new_id:
            inserted_subjects += 1
        else:
            skipped_subjects += 1

    inserted_subcategories = skipped_subcategories = 0
    for item in plan.get("subcategories", []):
        subject_id = subject_ids.get((item["exam"], item["subject"]))
        if subject_id is None:
            raise BetaDatabaseError(
                "catalog mapping", "PRODUCTION_SUBJECT_MISSING",
                "A planned subcategory references a production subject that does not exist.",
            )
        subcategory_key = (subject_id, item["slug"])
        if subcategory_key in subcategory_ids:
            skipped_subcategories += 1
            continue
        new_id = str(uuid.uuid4())
        values = {
            "id": new_id,
            "subject_id": subject_id,
            "name": item["name"],
            "slug": item["slug"],
        }
        if "display_order" in subcategory_columns:
            values["display_order"] = 0
        if "is_active" in subcategory_columns:
            values["is_active"] = True
        production_connection.execute(
            text(
                f"INSERT INTO subcategories ({', '.join(values)}) "
                f"VALUES ({', '.join(':' + key for key in values)}) ON CONFLICT DO NOTHING"
            ),
            values,
        )
        stored = production_connection.execute(
            text("SELECT id FROM subcategories WHERE subject_id = :subject AND slug = :slug"),
            {"subject": subject_id, "slug": item["slug"]},
        ).scalar_one_or_none()
        if stored is None:
            raise BetaDatabaseError(
                "catalog insert", "SUBCATEGORY_INSERT_NOT_CONFIRMED",
                "A planned subcategory was not found after insert; aborting.",
            )
        subcategory_ids[subcategory_key] = str(stored)
        if str(stored) == new_id:
            inserted_subcategories += 1
        else:
            skipped_subcategories += 1

    inserted_chapters = skipped_chapters = 0
    for item in plan["chapters"]:
        subject_id = subject_ids.get((item["exam"], item["subject"]))
        if subject_id is None:
            raise BetaDatabaseError(
                "catalog mapping", "PRODUCTION_SUBJECT_MISSING",
                "A planned chapter references a production subject that does not exist.",
            )
        subcategory_id = None
        if item["scope"]:
            subcategory_id = subcategory_ids.get((subject_id, item["scope"]))
            if subcategory_id is None:
                raise BetaDatabaseError(
                    "catalog mapping", "PRODUCTION_SUBCATEGORY_MISSING",
                    "A planned GK/GS chapter references a production subcategory that does not exist.",
                )
        existing_where = "subject_id = :subject AND slug = :slug"
        existing_params = {"subject": subject_id, "slug": item["slug"]}
        if subcategory_id is None:
            existing_where += " AND subcategory_id IS NULL"
        else:
            existing_where += " AND subcategory_id = :subcategory"
            existing_params["subcategory"] = subcategory_id
        existing = production_connection.execute(
            text(f"SELECT id FROM chapters WHERE {existing_where}"), existing_params
        ).scalar_one_or_none()
        if existing is not None:
            skipped_chapters += 1
            continue
        new_id = str(uuid.uuid4())
        values = {
            "id": new_id,
            "subject_id": subject_id,
            "subcategory_id": subcategory_id,
            "name": item["name"],
            "slug": item["slug"],
        }
        if "display_order" in chapter_columns:
            values["display_order"] = 0
        if "is_active" in chapter_columns:
            values["is_active"] = True
        production_connection.execute(
            text(
                f"INSERT INTO chapters ({', '.join(values)}) "
                f"VALUES ({', '.join(':' + key for key in values)}) ON CONFLICT DO NOTHING"
            ),
            values,
        )
        stored = production_connection.execute(
            text(f"SELECT id FROM chapters WHERE {existing_where}"), existing_params
        ).scalar_one_or_none()
        if stored is None:
            raise BetaDatabaseError(
                "catalog insert", "CATALOG_INSERT_NOT_CONFIRMED",
                "A planned catalog row was not found after insert; aborting.",
            )
        if str(stored) == new_id:
            inserted_chapters += 1
        else:
            skipped_chapters += 1

    return {
        "inserted_subjects": inserted_subjects,
        "skipped_subjects": skipped_subjects,
        "inserted_subcategories": inserted_subcategories,
        "skipped_subcategories": skipped_subcategories,
        "inserted_chapters": inserted_chapters,
        "skipped_chapters": skipped_chapters,
    }


@contextmanager
def read_only_connection(url: URL):
    """Context manager for a verified read-only PostgreSQL transaction."""
    engine = create_engine(
        url,
        poolclass=NullPool,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 10},
    )
    try:
        with engine.connect() as connection:
            with connection.begin():
                connection.execute(text("SET TRANSACTION READ ONLY"))
                database, role, read_only = connection.execute(text(
                    "SELECT current_database(), current_user, "
                    "current_setting('transaction_read_only')"
                )).one()
                if (database, role, read_only) != (EXPECTED_DATABASE, EXPECTED_ROLE, "on"):
                    raise BetaDatabaseError(
                        "connected identity check", "CONNECTED_TARGET_MISMATCH",
                        "Connected database identity/read-only state does not match the expected beta target.",
                    )
                yield connection
    finally:
        engine.dispose()


@contextmanager
def production_write_connection(url: URL):
    """Verified production transaction; rolls back unless the caller succeeds."""
    engine = create_engine(
        url,
        poolclass=NullPool,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 10},
    )
    try:
        with engine.begin() as connection:
            database, role = connection.execute(
                text("SELECT current_database(), current_user")
            ).one()
            if (database, role) != (EXPECTED_DATABASE, EXPECTED_ROLE):
                raise BetaDatabaseError(
                    "connected identity check", "CONNECTED_TARGET_MISMATCH",
                    "Connected database identity does not match the expected beta target.",
                )
            # Bound lock waits and per-statement runtime so a stale lock or an
            # unresponsive pooled connection fails the transaction instead of
            # hanging the importer indefinitely.
            connection.execute(
                text(f"SET LOCAL lock_timeout = '{PRODUCTION_LOCK_TIMEOUT}'")
            )
            connection.execute(
                text(f"SET LOCAL statement_timeout = '{PRODUCTION_STATEMENT_TIMEOUT}'")
            )
            yield connection
    finally:
        engine.dispose()


def _fetch_question_payload(connection: Connection, question_id: str) -> tuple[dict, list[dict]]:
    question = connection.execute(
        text("SELECT * FROM questions WHERE id = :id"), {"id": question_id}
    ).mappings().one()
    options = connection.execute(
        text(
            "SELECT option_key, option_text, display_order, is_correct "
            "FROM question_options WHERE question_id = :id ORDER BY display_order"
        ),
        {"id": question_id},
    ).mappings().all()
    return dict(question), [dict(option) for option in options]


def _stable_question_id(production_chapter_id: str, fingerprint: str) -> uuid.UUID:
    return uuid.uuid5(
        _URL_NAMESPACE,
        f"https://ssc-prep.local/sync/question/{production_chapter_id}/{fingerprint}",
    )


def _stable_option_id(question_id: uuid.UUID, option_key: str) -> uuid.UUID:
    return uuid.uuid5(
        _URL_NAMESPACE,
        f"https://ssc-prep.local/sync/option/{question_id}/{option_key}",
    )


QUESTION_INSERT_COLUMNS = (
    "id", "chapter_id", "question_text", "image_url", "explanation", "difficulty",
    "is_pyq", "pyq_year", "pyq_exam_name", "source", "is_active", "section",
)
OPTION_INSERT_COLUMNS = (
    "id", "question_id", "option_key", "option_text", "display_order", "is_correct",
)


def _normalize_bind_value(value):
    """Reduce driver-facing values to plain supported scalars, preserving content."""
    if isinstance(value, uuid.UUID):
        return str(value)
    if isinstance(value, enum.Enum):
        return value.value
    if isinstance(value, str) and type(value) is not str:
        return str.__str__(value)
    return value


def _parameter_summary(params: Mapping) -> str:
    """Type and size metadata for bind parameters; values are never included."""
    if not params:
        return "none"
    parts: list[str] = []
    for name, value in params.items():
        kind = type(value).__name__
        if isinstance(value, uuid.UUID):
            size: int | None = 36
        elif isinstance(value, (str, bytes, bytearray, memoryview, list, tuple, dict, set)):
            size = len(value)
        else:
            size = None
        parts.append(f"{name}={kind}" + (f":{size}" if size is not None else ""))
    return ", ".join(parts)


def _execute_production(connection: Connection, operation: str, statement, params=None):
    """Execute one production statement, reporting only operation and param shapes."""
    try:
        return connection.execute(statement, params or {})
    except Exception as exc:
        if isinstance(exc, BetaDatabaseError):
            raise
        message = (
            f"Operation {operation} failed; parameters: "
            f"{_parameter_summary(params or {})}."
        )
        diagnostic = _safe_postgres_diagnostic(exc)
        if diagnostic:
            message += f" Safe PostgreSQL diagnostic: {diagnostic}."
        raise BetaDatabaseError(
            f"production {operation}", "PRODUCTION_OPERATION_FAILED", message
        ) from exc


def _batch_insert_statement(
    table: str, columns: Sequence[str], row_count: int
) -> str:
    values = ", ".join(
        "(" + ", ".join(f":{column}_{index}" for column in columns) + ")"
        for index in range(row_count)
    )
    return (
        f"INSERT INTO {table} ({', '.join(columns)}) VALUES {values} "
        f"ON CONFLICT (id) DO NOTHING RETURNING id"
    )


def _insert_batch(
    connection: Connection,
    operation: str,
    table: str,
    columns: Sequence[str],
    rows: Sequence[Mapping],
) -> set[str]:
    """Insert a bounded batch and return the IDs PostgreSQL actually inserted."""
    if not rows:
        return set()
    statement = text(_batch_insert_statement(table, columns, len(rows)))
    params = {
        f"{column}_{index}": row[column]
        for index, row in enumerate(rows)
        for column in columns
    }
    result = _execute_production(connection, operation, statement, params)
    return {str(value) for value in result.scalars().all()}


def _existing_question_fingerprints(
    connection: Connection, question_ids: Sequence[str]
) -> dict[str, str]:
    """Fingerprints of production questions that already use these IDs."""
    if not question_ids:
        return {}
    rows = _execute_production(
        connection,
        "read_existing_questions",
        text(
            "SELECT id, question_text, image_url FROM questions WHERE id IN :ids"
        ).bindparams(bindparam("ids", expanding=True)),
        {"ids": list(question_ids)},
    ).mappings().all()
    if not rows:
        return {}
    option_rows = _execute_production(
        connection,
        "read_existing_options",
        text(
            "SELECT question_id, option_key, option_text, is_correct "
            "FROM question_options WHERE question_id IN :ids "
            "ORDER BY question_id, display_order"
        ).bindparams(bindparam("ids", expanding=True)),
        {"ids": [str(row["id"]) for row in rows]},
    ).all()
    options_by_question: dict[str, list[tuple]] = {}
    for question_id, option_key, option_text, is_correct in option_rows:
        options_by_question.setdefault(str(question_id), []).append(
            (option_key, option_text, bool(is_correct))
        )
    return {
        str(row["id"]): question_fingerprint(
            row["question_text"],
            options_by_question.get(str(row["id"]), []),
            row["image_url"],
        )
        for row in rows
    }


def required_difficulty_counts(
    local_connection: Connection, plan: Mapping
) -> dict[str, int]:
    """Difficulty label counts for the questions a plan would insert."""
    question_ids = [item["local_question_id"] for item in plan["inserts"]]
    if not question_ids:
        return {}
    statement = text(
        "SELECT difficulty, count(*) FROM questions WHERE id IN :ids GROUP BY difficulty"
    ).bindparams(bindparam("ids", expanding=True))
    counts: dict[str, int] = {}
    for difficulty, total in local_connection.execute(
        statement, {"ids": question_ids}
    ).all():
        label = str(difficulty)
        counts[label] = counts.get(label, 0) + int(total)
    return counts


def unsupported_difficulty_labels(
    required: Mapping[str, int], available: set[str]
) -> dict[str, int]:
    """Labels required by the plan that the production enum cannot accept."""
    return {
        label: count for label, count in sorted(required.items()) if label not in available
    }


def production_difficulty_labels(connection: Connection) -> set[str] | None:
    """Labels of public.difficulty_level, or None on a non-PostgreSQL test DB."""
    if connection.dialect.name != "postgresql":
        return None
    return set(
        connection.execute(text(
            "SELECT enumlabel FROM pg_enum "
            "JOIN pg_type ON pg_type.oid = pg_enum.enumtypid "
            "WHERE typname = 'difficulty_level'"
        )).scalars().all()
    )


def apply_insert_plan(
    local_connection: Connection,
    production_connection: Connection,
    plan: Mapping,
    confirmation: str,
) -> dict:
    """Insert missing questions/options only. Never updates or deletes."""
    if confirmation != PRODUCTION_CONFIRMATION:
        raise BetaDatabaseError(
            "production confirmation", "CONFIRMATION_REQUIRED",
            "Production writes require the exact confirmation string.",
        )
    filters = plan.get("filters") or {}
    if any(filters.values()) and not plan.get("matched_chapter_keys"):
        raise BetaDatabaseError(
            "batch filter", "BATCH_FILTER_EMPTY",
            "The requested exam/subject/chapter filter matched no chapters; nothing to apply.",
        )
    for item in plan["inserts"]:
        parts = item["key"].split("/")
        if (
            (filters.get("exam") and parts[0] != filters["exam"])
            or (filters.get("subject") and parts[1] != filters["subject"])
            or (filters.get("chapter") and parts[2] != filters["chapter"])
        ):
            raise BetaDatabaseError(
                "batch filter", "BATCH_FILTER_VIOLATION",
                "The insert plan contains a chapter outside the requested batch filter.",
            )
    if plan["blocked"]:
        raise BetaDatabaseError(
            "production mapping", "MAPPING_UNRESOLVED",
            "Resolve manual chapter mappings before importing.",
        )
    validate_production_insert_schema(production_connection)
    available_difficulties = production_difficulty_labels(production_connection)
    if available_difficulties is not None:
        required_difficulties = required_difficulty_counts(local_connection, plan)
        unsupported = unsupported_difficulty_labels(
            required_difficulties, available_difficulties
        )
        if unsupported:
            details = ", ".join(
                f"{label}={count}" for label, count in unsupported.items()
            )
            raise BetaDatabaseError(
                "difficulty enum preflight", "ENUM_VALUE_UNSUPPORTED",
                f"Production difficulty_level does not accept planned labels: {details}.",
            )
    inserted_questions = 0
    skipped_questions = 0
    inserted_options = 0
    verified_chapters: set[str] = set()
    for start in range(0, len(plan["inserts"]), INSERT_BATCH_SIZE):
        batch = plan["inserts"][start:start + INSERT_BATCH_SIZE]
        chapter_ids = sorted({str(item["production_chapter_id"]) for item in batch})
        unchecked = [
            chapter_id for chapter_id in chapter_ids
            if chapter_id not in verified_chapters
        ]
        if unchecked:
            found = {
                str(value)
                for value in _execute_production(
                    production_connection,
                    "verify_chapters",
                    text("SELECT id FROM chapters WHERE id IN :ids").bindparams(
                        bindparam("ids", expanding=True)
                    ),
                    {"ids": unchecked},
                ).scalars().all()
            }
            missing = [
                chapter_id for chapter_id in unchecked if chapter_id not in found
            ]
            if missing:
                raise BetaDatabaseError(
                    "catalog reference", "PRODUCTION_CHAPTER_MISSING",
                    f"{len(missing)} planned production chapter reference(s) do not exist; aborting.",
                )
            verified_chapters.update(unchecked)

        candidates: dict[str, dict] = {}
        for item in batch:
            question_id = str(
                _stable_question_id(item["production_chapter_id"], item["fingerprint"])
            )
            previous = candidates.get(question_id)
            if previous is not None:
                if previous["fingerprint"] != item["fingerprint"]:
                    raise BetaDatabaseError(
                        "insert conflict", "DETERMINISTIC_ID_CONFLICT",
                        "Two planned questions share the deterministic ID but have different identities; aborting without overwriting.",
                    )
                skipped_questions += 1
                continue
            candidates[question_id] = {
                "question_id": question_id,
                "local_question_id": item["local_question_id"],
                "production_chapter_id": str(item["production_chapter_id"]),
                "fingerprint": item["fingerprint"],
            }

        existing = _existing_question_fingerprints(
            production_connection, list(candidates)
        )
        pending: list[dict] = []
        for question_id, candidate in candidates.items():
            existing_fingerprint = existing.get(question_id)
            if existing_fingerprint is not None:
                if existing_fingerprint != candidate["fingerprint"]:
                    raise BetaDatabaseError(
                        "insert conflict", "DETERMINISTIC_ID_CONFLICT",
                        "An existing production question has the deterministic ID but a different identity; aborting without overwriting.",
                    )
                skipped_questions += 1
                continue
            pending.append(candidate)

        question_rows: list[dict] = []
        option_rows_by_question: dict[str, list[dict]] = {}
        for candidate in pending:
            payload, options = _fetch_question_payload(
                local_connection, candidate["local_question_id"]
            )
            option_tuples = [
                (option["option_key"], option["option_text"], bool(option["is_correct"]))
                for option in options
            ]
            if not payload["is_active"]:
                raise BetaDatabaseError(
                    "question validation", "INACTIVE_QUESTION_PLANNED",
                    "The insert plan contains an inactive question; aborting.",
                )
            if not valid_options(option_tuples):
                raise BetaDatabaseError(
                    "question validation", "INVALID_QUESTION_OPTIONS",
                    "A planned question does not have a valid single-answer MCQ option set; aborting.",
                )
            question_id = candidate["question_id"]
            question_rows.append(
                {
                    "id": question_id,
                    "chapter_id": candidate["production_chapter_id"],
                    "question_text": _normalize_bind_value(payload["question_text"]),
                    "image_url": _normalize_bind_value(payload.get("image_url")),
                    "explanation": _normalize_bind_value(payload.get("explanation")),
                    "difficulty": _normalize_bind_value(payload["difficulty"]),
                    "is_pyq": _normalize_bind_value(payload["is_pyq"]),
                    "pyq_year": _normalize_bind_value(payload.get("pyq_year")),
                    "pyq_exam_name": _normalize_bind_value(payload.get("pyq_exam_name")),
                    "source": _normalize_bind_value(payload.get("source")),
                    "is_active": _normalize_bind_value(payload["is_active"]),
                    "section": None,
                }
            )
            option_rows_by_question[question_id] = [
                {
                    "id": str(
                        _stable_option_id(
                            uuid.UUID(question_id), option["option_key"]
                        )
                    ),
                    "question_id": question_id,
                    "option_key": _normalize_bind_value(option["option_key"]),
                    "option_text": _normalize_bind_value(option["option_text"]),
                    "display_order": _normalize_bind_value(option["display_order"]),
                    "is_correct": _normalize_bind_value(bool(option["is_correct"])),
                }
                for option in options
            ]

        inserted_ids = _insert_batch(
            production_connection,
            "insert_question_batch",
            "questions",
            QUESTION_INSERT_COLUMNS,
            question_rows,
        )
        expected_question_ids = {row["id"] for row in question_rows}
        if inserted_ids != expected_question_ids:
            raise BetaDatabaseError(
                "insert conflict", "QUESTION_INSERT_NOT_CONFIRMED",
                f"Question batch was not confirmed: expected {len(expected_question_ids)}, "
                f"returned {len(inserted_ids)}, "
                f"unexpected {len(inserted_ids - expected_question_ids)}; aborting.",
            )
        inserted_questions += len(inserted_ids)

        inserted_order = [row["id"] for row in question_rows]
        for option_start in range(0, len(inserted_order), OPTION_BATCH_SIZE):
            question_chunk = inserted_order[
                option_start:option_start + OPTION_BATCH_SIZE
            ]
            rows = [
                row
                for question_id in question_chunk
                for row in option_rows_by_question[question_id]
            ]
            inserted_option_ids = _insert_batch(
                production_connection,
                "insert_option_batch",
                "question_options",
                OPTION_INSERT_COLUMNS,
                rows,
            )
            expected_option_ids = {row["id"] for row in rows}
            if inserted_option_ids != expected_option_ids:
                raise BetaDatabaseError(
                    "insert conflict", "OPTION_INSERT_NOT_CONFIRMED",
                    f"Option batch was not confirmed: expected {len(expected_option_ids)}, "
                    f"returned {len(inserted_option_ids)}, "
                    f"unexpected {len(inserted_option_ids - expected_option_ids)}; aborting.",
                )
            inserted_options += len(inserted_option_ids)
    return {
        "inserted_questions": inserted_questions,
        "skipped_questions": skipped_questions,
        "inserted_options": inserted_options,
    }


def _print_inventory() -> None:
    engine = create_engine(LOCAL_DATABASE_URL)
    try:
        with engine.connect() as connection:
            catalog = load_catalog(connection)
            index = collect_chapter_question_index(connection)
    finally:
        engine.dispose()
    print("Local catalog inventory (natural keys, no question text):")
    for key, chapters in sorted(catalog["chapters"].items()):
        if len(chapters) != 1:
            print(f"  {'/'.join(key)}: AMBIGUOUS ({len(chapters)} chapters)")
            continue
        chapter = index.get(chapters[0]["id"], _empty_chapter_index())
        print(
            f"  {'/'.join(key)}: active={chapter['active_questions']} "
            f"sectioned={chapter['active_sectioned']} "
            f"duplicate_fingerprints={len(chapter['duplicate_fingerprints'])} "
            f"invalid_active_options={chapter['invalid_active_options']}"
        )
    print(f"Ambiguous chapter keys: {len(catalog['ambiguous_chapter_keys'])}")


def _matches_filters(entry: Mapping, exam: str | None, subject: str | None, chapter: str | None) -> bool:
    return (
        (not exam or entry["exam"] == exam)
        and (not subject or entry["subject"] == subject)
        and (not chapter or entry["chapter"] == chapter)
    )


def _run_audit(
    exam: str | None = None,
    subject: str | None = None,
    chapter: str | None = None,
) -> None:
    url = beta_url_from_environment()
    local_engine = create_engine(LOCAL_DATABASE_URL)
    try:
        with local_engine.connect() as local_connection:
            local_catalog = load_catalog(local_connection)
            local_index = collect_chapter_question_index(local_connection)
        with read_only_connection(url) as production_connection:
            production_catalog = load_catalog(production_connection)
            production_index = collect_chapter_question_index(production_connection)
    finally:
        local_engine.dispose()
    reconciliation = build_reconciliation(
        local_catalog, production_catalog, local_index, production_index
    )
    plan = build_insert_plan(
        reconciliation,
        local_index,
        production_index,
        local_catalog,
        exam=exam,
        subject=subject,
        chapter=chapter,
    )
    filters = plan["filters"]
    print(
        "Batch filters: "
        + ", ".join(f"{key}={value}" for key, value in filters.items() if value)
        if any(filters.values())
        else "Batch filters: none (whole plan)"
    )
    print("Reconciliation totals (global, natural keys only):")
    for key, value in reconciliation["totals"].items():
        print(f"  {key}: {value}")
    print(f"  planned_inserts: {len(plan['inserts'])}")
    print(f"  excluded_invalid_options: {len(plan['excluded_invalid'])}")
    print(f"  blocked_chapters: {len(plan['blocked'])}")
    for item in plan["blocked"]:
        print(
            f"    BLOCKED {item['key']}: {item['reason']}; "
            f"blocked_active_questions={item['blocked_active_questions']}"
        )
    if plan["excluded_invalid"]:
        print("  Excluded invalid records (IDs only):")
        for item in plan["excluded_invalid"][:20]:
            print(
                f"    {item['key']} question={item['local_question_id']} "
                f"reasons={','.join(item['reasons'])}"
            )
        if len(plan["excluded_invalid"]) > 20:
            print(f"    ... {len(plan['excluded_invalid']) - 20} more; run the integrity action")

    summary: dict[tuple, dict] = {}
    for entry in reconciliation["chapters"]:
        if not _matches_filters(entry, exam, subject, chapter):
            continue
        key = (entry["exam"], entry["subject"], entry["chapter"]) if chapter else (entry["exam"], entry["subject"])
        aggregate = summary.setdefault(
            key,
            {
                "chapters": 0,
                "local_active": 0,
                "production_active": 0,
                "existing": 0,
                "missing": 0,
                "blocked": 0,
                "invalid": 0,
                "production_only": 0,
                "section_mismatches": 0,
            },
        )
        aggregate["chapters"] += 1
        aggregate["local_active"] += entry["local_active"]
        aggregate["production_active"] += entry["production_active"]
        aggregate["existing"] += entry["existing_active_questions"]
        aggregate["missing"] += entry["missing_active_questions"]
        aggregate["blocked"] += entry["blocked_active_questions"]
        aggregate["invalid"] += entry["invalid_active_questions"]
        aggregate["production_only"] += entry["production_only_active_questions"]
        aggregate["section_mismatches"] += entry["section_mismatches"]
    print("Apply-readiness by natural key (filtered):")
    for key, aggregate in sorted(summary.items()):
        print(f"  {'/'.join(key)}: {aggregate}")
    print("Missing subjects:", reconciliation["missing_subjects"] or "none")
    print("Production-only chapters:", len(reconciliation["production_only_chapters"]))
    print("Dry run only; no production writes were performed.")


def _run_apply(
    confirmation: str,
    exam: str | None = None,
    subject: str | None = None,
    chapter: str | None = None,
) -> None:
    if confirmation != PRODUCTION_CONFIRMATION:
        raise BetaDatabaseError(
            "production confirmation", "CONFIRMATION_REQUIRED",
            "Production writes require the exact confirmation string.",
        )
    url = beta_url_from_environment()
    local_engine = create_engine(LOCAL_DATABASE_URL)
    try:
        with local_engine.connect() as local_connection:
            local_catalog = load_catalog(local_connection)
            local_index = collect_chapter_question_index(local_connection)
            with production_write_connection(url) as production_connection:
                production_catalog = load_catalog(production_connection)
                production_index = collect_chapter_question_index(production_connection)
                reconciliation = build_reconciliation(
                    local_catalog, production_catalog, local_index, production_index
                )
                plan = build_insert_plan(
                    reconciliation,
                    local_index,
                    production_index,
                    local_catalog,
                    exam=exam,
                    subject=subject,
                    chapter=chapter,
                )
                result = apply_insert_plan(
                    local_connection, production_connection, plan, confirmation
                )
    finally:
        local_engine.dispose()
    print("Insert-only production import result (no updates or deletes):")
    for key, value in result.items():
        print(f"  {key}: {value}")
    print("Section assignments were not modified; they require a separate reviewed backfill.")


def _print_duplicate_audit() -> None:
    engine = create_engine(LOCAL_DATABASE_URL)
    try:
        with engine.connect() as connection:
            catalog = load_catalog(connection)
            index = collect_chapter_question_index(connection)
    finally:
        engine.dispose()
    groups = build_duplicate_audit(catalog, index)
    print(
        f"Duplicate fingerprint groups: {len(groups)}; "
        f"extra records beyond the retained representative: "
        f"{sum(group['record_count'] - 1 for group in groups)}"
    )
    for group in groups:
        print(
            f"  {group['exam']}/{group['subject']}/{group['chapter']} "
            f"fingerprint={group['fingerprint']} records={group['record_count']} "
            f"active={group['active_count']} retained={group['retained_question_id']} "
            f"retained_active={group['retained_is_active']} "
            f"duplicates={','.join(group['duplicate_question_ids'])}"
        )


def _print_integrity_audit() -> None:
    engine = create_engine(LOCAL_DATABASE_URL)
    try:
        with engine.connect() as connection:
            catalog = load_catalog(connection)
            index = collect_chapter_question_index(connection)
    finally:
        engine.dispose()
    findings = build_integrity_audit(catalog, index)
    print(f"Invalid active option sets: {len(findings)}")
    for finding in findings:
        print(
            f"  {finding['exam']}/{finding['subject']}/{finding['chapter']} "
            f"question={finding['question_id']} reasons={','.join(finding['reasons'])}"
        )


def _run_catalog_plan() -> None:
    url = beta_url_from_environment()
    local_engine = create_engine(LOCAL_DATABASE_URL)
    try:
        with local_engine.connect() as local_connection:
            local_catalog = load_catalog(local_connection)
        with read_only_connection(url) as production_connection:
            production_catalog = load_catalog(production_connection)
    finally:
        local_engine.dispose()
    plan = build_catalog_insert_plan(local_catalog, production_catalog)
    print("Catalog restoration dry run (natural keys only):")
    print(f"  planned_subjects: {len(plan['subjects'])}")
    print(f"  planned_subcategories: {len(plan['subcategories'])}")
    print(f"  planned_chapters: {len(plan['chapters'])}")
    print(f"  already_present_subjects: {plan['skipped_subjects']}")
    print(f"  already_present_subcategories: {plan['skipped_subcategories']}")
    print(f"  already_present_chapters: {plan['skipped_chapters']}")
    print(f"  conflicts: {len(plan['conflicts'])}")
    for conflict in plan["conflicts"]:
        print(f"    {conflict['key']}: {conflict['reason']}")
    print("Dry run only; no production catalog rows were written.")


def _run_catalog_apply(confirmation: str) -> None:
    if confirmation != CATALOG_CONFIRMATION:
        raise BetaDatabaseError(
            "production confirmation", "CONFIRMATION_REQUIRED",
            "Catalog writes require the exact confirmation string.",
        )
    url = beta_url_from_environment()
    local_engine = create_engine(LOCAL_DATABASE_URL)
    try:
        with local_engine.connect() as local_connection:
            local_catalog = load_catalog(local_connection)
            with production_write_connection(url) as production_connection:
                production_catalog = load_catalog(production_connection)
                plan = build_catalog_insert_plan(local_catalog, production_catalog)
                result = apply_catalog_plan(production_connection, plan, confirmation)
    finally:
        local_engine.dispose()
    print("Catalog restoration result (insert-only; no updates or deletes):")
    for key, value in result.items():
        print(f"  {key}: {value}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=(
            "inventory", "audit", "plan", "apply", "catalog-plan", "catalog-apply",
            "duplicates", "integrity",
        ),
    )
    parser.add_argument("--confirm", default="")
    parser.add_argument("--exam", default=None)
    parser.add_argument("--subject", default=None)
    parser.add_argument("--chapter", default=None)
    args = parser.parse_args(argv)
    try:
        if args.action == "inventory":
            _print_inventory()
        elif args.action == "duplicates":
            _print_duplicate_audit()
        elif args.action == "integrity":
            _print_integrity_audit()
        elif args.action == "apply":
            _run_apply(args.confirm, args.exam, args.subject, args.chapter)
        elif args.action == "catalog-plan":
            _run_catalog_plan()
        elif args.action == "catalog-apply":
            _run_catalog_apply(args.confirm)
        else:
            _run_audit(args.exam, args.subject, args.chapter)
    except BetaDatabaseError as exc:
        print(
            f"Question sync failed at {exc.stage} [{exc.code}]: {exc}",
            file=sys.stderr,
        )
        return 1
    except SQLAlchemyError as exc:
        message = (
            f"Question sync failed [{type(exc).__name__}]; "
            "connection details were suppressed."
        )
        diagnostic = _safe_postgres_diagnostic(exc)
        if diagnostic:
            message += f" Safe PostgreSQL diagnostic: {diagnostic}."
        print(message, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
