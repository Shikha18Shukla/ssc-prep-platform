"""Read-only inspection and guarded Alembic upgrade for the Neon beta DB.

The URL must be supplied through the process environment. This deliberately
does not fall back to the local .env file, and only accepts the named Neon beta
database/role on a pooled Neon TLS endpoint.
"""

import argparse
import os
from pathlib import Path
import re
import sys
from typing import Mapping, Sequence
import uuid

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError, SQLAlchemyError
from sqlalchemy.pool import NullPool


EXPECTED_DATABASE = "neondb"
EXPECTED_ROLE = "neondb_owner"
EXPECTED_HEAD = "0012_auth_replacement"
CONFIRMATION = "APPLY 0001-0012 TO ssc-prep-beta/neondb"
REQUIRED_TABLES = {
    "users", "exams", "subjects", "subcategories", "chapters", "questions",
    "question_options", "test_attempts", "test_questions", "user_answers",
    "user_chapter_rotations", "user_question_history", "rate_limit_windows",
    "auth_sessions", "oauth_identities", "oauth_states", "oauth_exchange_codes",
    "password_reset_tokens",
}
REQUIRED_CONSTRAINTS = {
    "rate_limit_windows_pkey",
    "uq_subject_exam_slug",
    "uq_subcategory_subject_slug",
    "uq_subcategory_id_subject",
    "uq_chapter_subcategory_slug",
    "fk_chapter_subcategory_subject",
    "uq_question_option_key",
    "uq_test_attempt_question",
    "uq_test_attempt_question_order",
    "uq_test_attempt_test_question_answer",
    "uq_user_chapter_rotation_mode",
    "uq_user_chapter_mode_question_history",
}
REQUIRED_INDEXES = {
    "ix_users_email",
    "ix_users_email_normalized",
    "ix_exams_slug",
    "uq_chapter_subject_slug_without_subcategory",
    "ix_auth_sessions_user_id",
    "ix_oauth_identity_provider_email",
    "uq_oauth_identity_provider_subject",
    "uq_oauth_identity_user_provider",
    "ix_oauth_exchange_codes_user_id",
    "uq_password_reset_one_live_per_user",
}
COUNT_TABLES = ("users", "exams", "subjects", "chapters", "questions", "test_attempts", "auth_sessions")

CURRENT_AFFAIRS_CHAPTER_ID = "cf6ad0da-7cec-439c-a5f0-ede65dc39f29"
"""Current Affairs chapter UUID hardcoded in migration 0011_current_affairs_sections."""

CA_BACKFILL_MAX_RANK = 444
"""Highest ROW_NUMBER rank assigned by migration 0011 (sections cover ranks 1..444)."""

BETA_INVITATIONS_TABLES = ("beta_invitations", "beta_invitations_legacy")
BETA_CAPACITY_TABLES = ("beta_capacity", "beta_capacity_legacy")


class BetaDatabaseError(Exception):
    """A stage-labeled, credential-safe failure message."""

    def __init__(self, stage: str, code: str, safe_message: str):
        super().__init__(safe_message)
        self.stage = stage
        self.code = code


def _safe_postgres_diagnostic(error: BaseException) -> str | None:
    """Format only allowlisted PostgreSQL diagnostic fields, never raw errors."""
    fields: dict[str, str] = {}
    pending = [error]
    visited: set[int] = set()
    while pending and len(visited) < 12:
        current = pending.pop(0)
        if id(current) in visited:
            continue
        visited.add(id(current))
        candidates = [current]
        original = getattr(current, "orig", None)
        if isinstance(original, BaseException):
            candidates.append(original)
            pending.append(original)
        pending.extend(
            chained for chained in (current.__cause__, current.__context__)
            if isinstance(chained, BaseException)
        )

        for candidate in candidates:
            sqlstate = getattr(candidate, "sqlstate", None) or getattr(candidate, "pgcode", None)
            if isinstance(sqlstate, str) and re.fullmatch(r"[0-9A-Z]{5}", sqlstate):
                fields.setdefault("SQLSTATE", sqlstate)
            diagnostic = getattr(candidate, "diag", None)
            if diagnostic is None:
                continue
            for key, attribute in (
                ("primary_message", "message_primary"),
                ("table_name", "table_name"),
                ("column_name", "column_name"),
                ("constraint_name", "constraint_name"),
            ):
                value = getattr(diagnostic, attribute, None)
                if isinstance(value, str) and value:
                    # PostgreSQL's primary message is distinct from DETAIL,
                    # which can include row data. Flatten controls and cap it.
                    safe_value = " ".join(value.split())[:500]
                    fields.setdefault(key, safe_value)

    if not fields:
        return None
    order = ("SQLSTATE", "primary_message", "table_name", "column_name", "constraint_name")
    return "; ".join(f"{key}={fields[key]}" for key in order if key in fields)


def beta_url_from_environment() -> URL:
    raw_url = os.environ.get("DATABASE_URL")
    if not raw_url:
        raise BetaDatabaseError(
            "environment", "DATABASE_URL_MISSING",
            "DATABASE_URL is not set in this process; the local .env file is not used as a fallback.",
        )

    try:
        url = make_url(raw_url)
    except (ArgumentError, ValueError, TypeError) as exc:
        raise BetaDatabaseError(
            "URL parse", "DATABASE_URL_INVALID",
            "DATABASE_URL could not be parsed; use a PostgreSQL URL and percent-encode reserved password characters.",
        ) from exc

    # Neon Console commonly provides postgresql:// (and some clients show
    # postgres://). SQLAlchemy otherwise chooses psycopg2 for those schemes;
    # explicitly select the project's installed psycopg 3 driver instead.
    if url.drivername in {"postgresql", "postgres"}:
        url = url.set(drivername="postgresql+psycopg")
    elif url.drivername != "postgresql+psycopg":
        raise BetaDatabaseError(
            "URL driver", "DATABASE_DRIVER_UNSUPPORTED",
            "Use postgresql://, postgres://, or postgresql+psycopg://; this project uses psycopg 3.",
        )

    hostname = (url.host or "").lower()
    sslmode = url.query.get("sslmode")
    if not url.username or not url.password:
        raise BetaDatabaseError(
            "URL credentials", "DATABASE_CREDENTIALS_MISSING",
            "The URL must contain the configured database role and password.",
        )
    if url.username != EXPECTED_ROLE or url.database != EXPECTED_DATABASE:
        raise BetaDatabaseError(
            "beta target validation", "DATABASE_TARGET_MISMATCH",
            "Expected database neondb and role neondb_owner; supplied values were not displayed.",
        )
    if not hostname.endswith(".neon.tech") or "-pooler" not in hostname:
        raise BetaDatabaseError(
            "pooled host validation", "NEON_POOLER_HOST_REQUIRED",
            "Expected a pooled Neon hostname ending in .neon.tech with -pooler in its endpoint name; hostname was not displayed.",
        )
    if sslmode not in {"require", "verify-ca", "verify-full"}:
        raise BetaDatabaseError(
            "TLS validation", "TLS_REQUIRED",
            "TLS is required; set sslmode=require (channel_binding=require is also accepted).",
        )
    channel_binding = url.query.get("channel_binding")
    if channel_binding is not None and channel_binding not in {"require", "prefer", "disable"}:
        raise BetaDatabaseError(
            "channel binding validation", "CHANNEL_BINDING_INVALID",
            "channel_binding must be require, prefer, or disable.",
        )
    return url


def verify_read_only_connection(url: URL) -> None:
    try:
        engine = create_engine(
            url,
            poolclass=NullPool,
            pool_pre_ping=True,
            connect_args={"connect_timeout": 10},
        )
    except (ValueError, TypeError, ImportError) as exc:
        raise BetaDatabaseError(
            "SQLAlchemy driver setup", "SQLALCHEMY_DRIVER_SETUP_FAILED",
            "SQLAlchemy could not configure the psycopg 3 driver; verify the installed backend dependencies.",
        ) from exc
    try:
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
                            "The server returned a database, role, or read-only state different from the required beta target.",
                        )
        except BetaDatabaseError:
            raise
        except SQLAlchemyError as exc:
            raise BetaDatabaseError(
                "database connection/query", "DATABASE_CONNECTION_FAILED",
                "The read-only PostgreSQL connection or identity query failed; check Neon availability, URL credentials, SSL, and network access.",
            ) from exc
        except ValueError as exc:
            raise BetaDatabaseError(
                "database connection setup", "DATABASE_CONNECTION_SETUP_FAILED",
                "The PostgreSQL driver rejected a connection option; confirm the URL query options are supported by psycopg 3.",
            ) from exc
    finally:
        engine.dispose()

    print(
        "Read-only connection verified: "
        f"database={EXPECTED_DATABASE}, role={EXPECTED_ROLE}, "
        f"pooled=yes, TLS={url.query.get('sslmode')}. No schema changes made."
    )


def _format_table_counts(counts: Mapping[str, int]) -> str:
    return ", ".join(f"{name}={count}" for name, count in sorted(counts.items())) or "NONE"


def collect_beta_table_counts(connection, tables: set[str]) -> tuple[dict[str, int], dict[str, int]]:
    """Count rows in every existing beta table name (original or legacy)."""
    invitation_counts = {
        name: connection.execute(
            text(f'SELECT count(*) FROM "{name}"')
        ).scalar_one()
        for name in BETA_INVITATIONS_TABLES if name in tables
    }
    capacity_counts = {
        name: connection.execute(
            text(f'SELECT count(*) FROM "{name}"')
        ).scalar_one()
        for name in BETA_CAPACITY_TABLES if name in tables
    }
    return invitation_counts, capacity_counts


def build_migration_preflight_report(
    revisions: Sequence[str],
    beta_invitation_counts: Mapping[str, int],
    beta_capacity_counts: Mapping[str, int],
    duplicate_normalized_email_count: int,
    null_password_hash_count: int,
    current_affairs_chapter_exists: bool,
    current_affairs_active_question_count: int,
    data_counts: Mapping[str, int | None],
) -> dict:
    """Build a PII-safe migration preflight report from read-only findings.

    Beta counts are keyed by the table name that actually exists, so original
    and legacy names are both reported instead of being treated as absent.

    The duplicate-email check is performed upstream via ``lower(btrim(email))``
    because the production schema is still at revision 0009, where the
    ``users.email_normalized`` column added by 0012 does not exist yet.
    """
    return {
        "alembic_revisions": list(revisions),
        "expected_head": EXPECTED_HEAD,
        "beta_invitations": {
            "exists": bool(beta_invitation_counts),
            "row_count": (
                sum(beta_invitation_counts.values()) if beta_invitation_counts else None
            ),
            "tables": dict(beta_invitation_counts),
        },
        "beta_capacity": {
            "exists": bool(beta_capacity_counts),
            "tables": dict(beta_capacity_counts),
        },
        "duplicate_normalized_email_count": duplicate_normalized_email_count,
        "null_password_hash_count": null_password_hash_count,
        "current_affairs": {
            "chapter_id": CURRENT_AFFAIRS_CHAPTER_ID,
            "exists": current_affairs_chapter_exists,
            "active_question_count": current_affairs_active_question_count,
            "backfill_covers_all_active": (
                current_affairs_chapter_exists
                and current_affairs_active_question_count <= CA_BACKFILL_MAX_RANK
            ),
        },
        "data_counts": dict(data_counts),
    }


def inspect_beta_database(url: URL) -> None:
    """Print migration/schema/capacity/data counts using one read-only transaction."""
    try:
        engine = create_engine(
            url,
            poolclass=NullPool,
            pool_pre_ping=True,
            connect_args={"connect_timeout": 10},
        )
    except (ValueError, TypeError, ImportError) as exc:
        raise BetaDatabaseError(
            "SQLAlchemy driver setup", "SQLALCHEMY_DRIVER_SETUP_FAILED",
            "SQLAlchemy could not configure the psycopg 3 driver; verify the backend dependencies.",
        ) from exc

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

                revisions = connection.execute(
                    text("SELECT version_num FROM alembic_version")
                ).scalars().all()
                tables = set(connection.execute(text(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = current_schema() AND table_type = 'BASE TABLE'"
                )).scalars().all())
                constraints = set(connection.execute(text(
                    "SELECT conname FROM pg_constraint "
                    "WHERE connamespace = current_schema()::regnamespace"
                )).scalars().all())
                indexes = set(connection.execute(text(
                    "SELECT indexname FROM pg_indexes WHERE schemaname = current_schema()"
                )).scalars().all())
                user_columns = set(connection.execute(text(
                    "SELECT column_name FROM information_schema.columns "
                    "WHERE table_schema = current_schema() AND table_name = 'users'"
                )).scalars().all())
                counts = {}
                for table in COUNT_TABLES:
                    if table in tables:
                        counts[table] = connection.execute(
                            text(f'SELECT count(*) FROM "{table}"')
                        ).scalar_one()
                    else:
                        counts[table] = None

                # Migration preflight findings (read-only). The duplicate-email
                # check uses the pre-0012 normalized form lower(btrim(email)) and
                # does not assume users.email_normalized exists yet.
                # Beta tables may still have their original names or may have
                # been renamed to *_legacy by migration 0012; count whichever exist.
                beta_invitation_counts, beta_capacity_counts = collect_beta_table_counts(
                    connection, tables
                )
                duplicate_normalized_email_count = connection.execute(text(
                    "SELECT count(*) FROM ("
                    "    SELECT lower(btrim(email)) AS normalized_email"
                    "    FROM users"
                    "    WHERE email IS NOT NULL"
                    "    GROUP BY lower(btrim(email))"
                    "    HAVING COUNT(*) > 1"
                    ") AS duplicate_normalized_email_groups"
                )).scalar_one()
                null_password_hash_count = connection.execute(
                    text("SELECT count(*) FROM users WHERE password_hash IS NULL")
                ).scalar_one()
                current_affairs_chapter_exists = (
                    connection.execute(
                        text(
                            f"SELECT count(*) FROM chapters "
                            f"WHERE id = '{CURRENT_AFFAIRS_CHAPTER_ID}'"
                        )
                    ).scalar_one()
                    > 0
                )
                current_affairs_active_question_count = connection.execute(
                    text(
                        f"SELECT count(*) FROM questions "
                        f"WHERE chapter_id = '{CURRENT_AFFAIRS_CHAPTER_ID}' "
                        f"AND is_active = true"
                    )
                ).scalar_one()
    except BetaDatabaseError:
        raise
    except SQLAlchemyError as exc:
        raise BetaDatabaseError(
            "read-only schema inspection", "READ_ONLY_INSPECTION_FAILED",
            "A read-only inspection query failed; the database was not modified.",
        ) from exc
    finally:
        engine.dispose()

    missing_tables = sorted(REQUIRED_TABLES - tables)
    missing_constraints = sorted(REQUIRED_CONSTRAINTS - constraints)
    missing_indexes = sorted(REQUIRED_INDEXES - indexes)
    print(f"Database identity: {database}/{role}; transaction_read_only={read_only}")
    print(f"Alembic revision: {', '.join(revisions) if revisions else 'MISSING'} (expected {EXPECTED_HEAD})")
    print(f"Required tables: {len(REQUIRED_TABLES) - len(missing_tables)}/{len(REQUIRED_TABLES)} present")
    if missing_tables:
        print("Missing tables: " + ", ".join(missing_tables))
    print(f"Required constraints: {len(REQUIRED_CONSTRAINTS) - len(missing_constraints)}/{len(REQUIRED_CONSTRAINTS)} present")
    if missing_constraints:
        print("Missing constraints: " + ", ".join(missing_constraints))
    print(f"Required unique indexes: {len(REQUIRED_INDEXES) - len(missing_indexes)}/{len(REQUIRED_INDEXES)} present")
    if missing_indexes:
        print("Missing indexes: " + ", ".join(missing_indexes))
    print(f"users.is_admin column: {'present' if 'is_admin' in user_columns else 'MISSING'}")
    print("Row counts (no identifiers or personal data):")
    for table in COUNT_TABLES:
        print(f"  {table}: {counts[table] if counts[table] is not None else 'MISSING TABLE'}")

    preflight = build_migration_preflight_report(
        revisions=revisions,
        beta_invitation_counts=beta_invitation_counts,
        beta_capacity_counts=beta_capacity_counts,
        duplicate_normalized_email_count=duplicate_normalized_email_count,
        null_password_hash_count=null_password_hash_count,
        current_affairs_chapter_exists=current_affairs_chapter_exists,
        current_affairs_active_question_count=current_affairs_active_question_count,
        data_counts=counts,
    )
    print("Migration preflight (read-only):")
    beta_invitation_state = preflight["beta_invitations"]
    print(
        f"  beta_invitations: exists={beta_invitation_state['exists']}; "
        f"tables={_format_table_counts(beta_invitation_state['tables'])}; "
        f"row_count={beta_invitation_state['row_count'] if beta_invitation_state['exists'] else 'ABSENT'}"
    )
    beta_capacity_state = preflight["beta_capacity"]
    print(
        f"  beta_capacity: exists={beta_capacity_state['exists']}; "
        f"tables={_format_table_counts(beta_capacity_state['tables'])}"
    )
    print(
        f"  duplicate_normalized_email_count: {preflight['duplicate_normalized_email_count']} "
        f"(migration 0012 blocks the upgrade if any normalized duplicates exist)"
    )
    print(f"  null_password_hash_count: {preflight['null_password_hash_count']}")
    current_affairs_state = preflight["current_affairs"]
    print(
        f"  current_affairs_chapter: id={current_affairs_state['chapter_id']}; "
        f"exists={current_affairs_state['exists']}; "
        f"active_question_count={current_affairs_state['active_question_count']}; "
        f"backfill_covers_all_active={current_affairs_state['backfill_covers_all_active']}"
    )
    print("Inspection completed in a read-only transaction; no data was changed.")


CATALOG_CHAPTER_TERMS = (
    "current affairs",
    "banking awareness",
    "general awareness",
    "general knowledge",
    "gk",
)
"""Case-insensitive phrases identifying awareness/Current Affairs catalog chapters."""


def _canonical_uuid(value: object) -> str:
    """Return a canonical hyphenated UUID when possible, else the raw text."""
    if value is None:
        return ""
    raw = str(value).strip()
    try:
        return str(uuid.UUID(raw))
    except (ValueError, AttributeError):
        return raw


def chapter_is_catalog_related(name: str | None, slug: str | None = None) -> bool:
    """Whether a chapter name/slug refers to Current Affairs or awareness topics."""
    tokens = re.findall(r"[a-z0-9]+", f"{name or ''} {slug or ''}".lower())
    label = " " + " ".join(tokens) + " "
    return any(f" {term} " in label for term in CATALOG_CHAPTER_TERMS)


def _table_columns(inspector, table: str, tables: set[str]) -> set[str]:
    if table not in tables:
        return set()
    return {column["name"] for column in inspector.get_columns(table)}


def _select_column(alias: str, column: str, columns: set[str], output_name: str | None = None) -> str:
    label = output_name or column
    if column in columns:
        return f"{alias}.{column} AS {label}"
    return f"NULL AS {label}"


def collect_catalog_metadata(connection) -> dict:
    """Collect catalog mapping and aggregate counts from one read-only connection.

    Only catalog metadata and aggregate counts are selected; question text,
    credentials, personal data, and token hashes are never read into the report.
    """
    inspector = inspect(connection)
    tables = set(inspector.get_table_names())
    missing = {"subjects", "chapters"} - tables
    if missing:
        raise BetaDatabaseError(
            "catalog discovery", "CATALOG_TABLES_MISSING",
            "Required catalog tables are missing: " + ", ".join(sorted(missing)) + ".",
        )

    exam_columns = _table_columns(inspector, "exams", tables)
    subject_columns = _table_columns(inspector, "subjects", tables)
    chapter_columns = _table_columns(inspector, "chapters", tables)
    question_columns = _table_columns(inspector, "questions", tables)

    join_subject_exams = "exams" in tables and "exam_id" in subject_columns
    subject_sql = (
        "SELECT s.id AS id, "
        + _select_column("s", "name", subject_columns)
        + ", " + _select_column("s", "slug", subject_columns)
        + ", " + _select_column("s", "exam_id", subject_columns)
        + ", " + (_select_column("e", "name", exam_columns, "exam_name") if join_subject_exams else "NULL AS exam_name")
        + ", " + (_select_column("e", "slug", exam_columns, "exam_slug") if join_subject_exams else "NULL AS exam_slug")
        + " FROM subjects s"
        + (" LEFT JOIN exams e ON e.id = s.exam_id" if join_subject_exams else "")
        + " ORDER BY 2"
    )

    join_chapter_subjects = "subject_id" in chapter_columns
    join_chapter_exams = join_chapter_subjects and join_subject_exams
    chapter_sql = (
        "SELECT c.id AS id, "
        + _select_column("c", "name", chapter_columns)
        + ", " + _select_column("c", "slug", chapter_columns)
        + ", " + _select_column("c", "subject_id", chapter_columns)
        + ", " + (_select_column("s", "name", subject_columns, "subject_name") if join_chapter_subjects else "NULL AS subject_name")
        + ", " + (_select_column("s", "slug", subject_columns, "subject_slug") if join_chapter_subjects else "NULL AS subject_slug")
        + ", " + (_select_column("e", "name", exam_columns, "exam_name") if join_chapter_exams else "NULL AS exam_name")
        + " FROM chapters c"
        + (" LEFT JOIN subjects s ON s.id = c.subject_id" if join_chapter_subjects else "")
        + (" LEFT JOIN exams e ON e.id = s.exam_id" if join_chapter_exams else "")
        + " ORDER BY 2"
    )

    active_counts: dict[str, int] = {}
    section_counts: dict[str, dict[str, int]] = {}
    section_column_present = "section" in question_columns
    if "questions" in tables and "chapter_id" in question_columns:
        active_filter = " WHERE is_active" if "is_active" in question_columns else ""
        for chapter_id, total in connection.execute(text(
            f"SELECT chapter_id, count(*) FROM questions{active_filter} GROUP BY chapter_id"
        )).all():
            active_counts[_canonical_uuid(chapter_id)] = int(total)
        if section_column_present:
            section_filter = "WHERE section IS NOT NULL"
            if "is_active" in question_columns:
                section_filter += " AND is_active"
            for chapter_id, section, total in connection.execute(text(
                "SELECT chapter_id, section, count(*) FROM questions "
                f"{section_filter} GROUP BY chapter_id, section ORDER BY chapter_id, section"
            )).all():
                section_counts.setdefault(_canonical_uuid(chapter_id), {})[str(section)] = int(total)

    subjects = [
        {
            "id": _canonical_uuid(row["id"]),
            "name": row["name"],
            "slug": row["slug"],
            "exam_id": _canonical_uuid(row["exam_id"]) or None,
            "exam_name": row["exam_name"],
            "exam_slug": row["exam_slug"],
        }
        for row in connection.execute(text(subject_sql)).mappings().all()
    ]

    chapters = []
    for row in connection.execute(text(chapter_sql)).mappings().all():
        chapter_id = _canonical_uuid(row["id"])
        name = row["name"] or ""
        slug = row["slug"] or ""
        chapters.append(
            {
                "id": chapter_id,
                "name": name,
                "slug": slug,
                "subject_id": _canonical_uuid(row["subject_id"]) or None,
                "subject_name": row["subject_name"],
                "subject_slug": row["subject_slug"],
                "exam_name": row["exam_name"],
                "active_question_count": active_counts.get(chapter_id, 0),
                "section_assignments": section_counts.get(chapter_id, {}),
                "catalog_related": chapter_is_catalog_related(name, slug),
            }
        )

    expected_chapter = next(
        (chapter for chapter in chapters if chapter["id"] == CURRENT_AFFAIRS_CHAPTER_ID),
        None,
    )
    return {
        "schema": {
            "catalog_tables": sorted(
                table for table in ("exams", "subjects", "chapters", "questions") if table in tables
            ),
            "questions_section_column": section_column_present,
        },
        "subjects": subjects,
        "chapters": chapters,
        "catalog_related_chapter_ids": [
            chapter["id"] for chapter in chapters if chapter["catalog_related"]
        ],
        "expected_current_affairs_chapter": {
            "id": CURRENT_AFFAIRS_CHAPTER_ID,
            "exists": expected_chapter is not None,
            "chapter": expected_chapter,
        },
        "totals": {
            "subjects": len(subjects),
            "chapters": len(chapters),
            "catalog_related_chapters": sum(
                1 for chapter in chapters if chapter["catalog_related"]
            ),
            "active_questions": sum(
                chapter["active_question_count"] for chapter in chapters
            ),
        },
    }


def format_catalog_report(report: Mapping) -> list[str]:
    """Render a catalog report as PII-safe lines (no credentials or question text)."""
    lines: list[str] = []
    identity = report.get("database_identity")
    if identity:
        lines.append(
            f"Database identity: {identity['database']}/{identity['role']}; "
            f"transaction_read_only={identity['read_only']}"
        )

    schema = report["schema"]
    lines.append("Catalog tables present: " + ", ".join(schema["catalog_tables"]))
    lines.append(
        "questions.section column: "
        + ("present" if schema["questions_section_column"] else "ABSENT (migration 0011 not applied)")
    )

    lines.append(f"Subjects ({len(report['subjects'])}):")
    for subject in report["subjects"]:
        exam = subject.get("exam_name") or subject.get("exam_slug") or "NO EXAM"
        lines.append(
            f"  - {subject['name']} (slug={subject['slug']}, id={subject['id']}, exam={exam})"
        )

    lines.append(
        f"Chapters with active-question and section counts ({len(report['chapters'])}):"
    )
    for chapter in report["chapters"]:
        marker = " [catalog-related]" if chapter["catalog_related"] else ""
        sections = (
            ", ".join(
                f"{name}={count}"
                for name, count in sorted(chapter["section_assignments"].items())
            )
            or "none"
        )
        subject = chapter.get("subject_name") or "NO SUBJECT"
        exam = chapter.get("exam_name") or "UNKNOWN EXAM"
        lines.append(
            f"  - {chapter['name']} (slug={chapter['slug']}, id={chapter['id']}, "
            f"subject={subject}, exam={exam}) active_questions={chapter['active_question_count']} "
            f"sections: {sections}{marker}"
        )

    expected = report["expected_current_affairs_chapter"]
    if expected["exists"]:
        chapter = expected["chapter"]
        lines.append(
            f"Expected Current Affairs chapter {expected['id']}: FOUND "
            f"(name={chapter['name']}, slug={chapter['slug']}, "
            f"active_questions={chapter['active_question_count']})"
        )
    else:
        lines.append(
            f"Expected Current Affairs chapter {expected['id']}: NOT FOUND; "
            "no replacement UUID was guessed."
        )

    totals = report["totals"]
    lines.append(
        f"Totals: subjects={totals['subjects']}, chapters={totals['chapters']}, "
        f"catalog_related_chapters={totals['catalog_related_chapters']}, "
        f"active_questions={totals['active_questions']}"
    )
    return lines


def inspect_production_catalog(url: URL) -> None:
    """Print the production catalog mapping and aggregate counts read-only."""
    try:
        engine = create_engine(
            url,
            poolclass=NullPool,
            pool_pre_ping=True,
            connect_args={"connect_timeout": 10},
        )
    except (ValueError, TypeError, ImportError) as exc:
        raise BetaDatabaseError(
            "SQLAlchemy driver setup", "SQLALCHEMY_DRIVER_SETUP_FAILED",
            "SQLAlchemy could not configure the psycopg 3 driver; verify the backend dependencies.",
        ) from exc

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
                report = collect_catalog_metadata(connection)
                report["database_identity"] = {
                    "database": database,
                    "role": role,
                    "read_only": read_only,
                }
    except BetaDatabaseError:
        raise
    except SQLAlchemyError as exc:
        raise BetaDatabaseError(
            "read-only catalog inspection", "READ_ONLY_CATALOG_INSPECTION_FAILED",
            "A read-only catalog query failed; the database was not modified.",
        ) from exc
    finally:
        engine.dispose()

    for line in format_catalog_report(report):
        print(line)
    print("Catalog inspection completed in a read-only transaction; no data was changed.")


def upgrade_beta_database(url: URL) -> None:
    verify_read_only_connection(url)

    from alembic import command
    from alembic.config import Config
    from alembic.script import ScriptDirectory

    backend_dir = Path(__file__).resolve().parents[2]
    config = Config(str(backend_dir / "alembic.ini"))
    head = ScriptDirectory.from_config(config).get_current_head()
    if head != EXPECTED_HEAD:
        raise RuntimeError(f"Unexpected Alembic head: {head!r}")

    print(
        f"Target: {EXPECTED_DATABASE}@{url.host}; "
        f"Alembic will upgrade to {EXPECTED_HEAD}."
    )
    if input(f'Type exactly "{CONFIRMATION}" to continue: ').strip() != CONFIRMATION:
        print("Cancelled; no migrations run.")
        return

    # app.config reads DATABASE_URL from the process environment, which takes
    # precedence over its .env file. This script never sets or edits .env.
    command.upgrade(config, "head")
    print(f"Alembic upgrade complete at {EXPECTED_HEAD}.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("verify", "inspect", "catalog", "upgrade"))
    args = parser.parse_args()

    try:
        url = beta_url_from_environment()
        if args.action == "verify":
            verify_read_only_connection(url)
        elif args.action == "inspect":
            inspect_beta_database(url)
        elif args.action == "catalog":
            inspect_production_catalog(url)
        else:
            upgrade_beta_database(url)
    except BetaDatabaseError as exc:
        print(
            f"Beta database operation failed at {exc.stage} [{exc.code}]: {exc}",
            file=sys.stderr,
        )
        return 1
    except Exception as exc:
        # Do not print raw driver/config exception text: it may echo connection data.
        stage = (
            "Alembic upgrade" if args.action == "upgrade"
            else "read-only catalog inspection" if args.action == "catalog"
            else "read-only inspection" if args.action == "inspect"
            else "read-only verification"
        )
        message = (
            f"Beta database operation failed at {stage} [{type(exc).__name__}]; "
            "sensitive connection details were suppressed."
        )
        diagnostic = _safe_postgres_diagnostic(exc)
        if diagnostic:
            message += f" Safe PostgreSQL diagnostic: {diagnostic}."
        print(message, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
