# -*- coding: utf-8 -*-
"""Idempotent transactional importer for Banking Reasoning chapters 28-31.

Local database only: 127.0.0.1:5432/ssc_prep. Never reads .env or a remote host.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import uuid
from collections import Counter

import psycopg2
from psycopg2.extensions import parse_dsn

BASE = pathlib.Path(__file__).resolve().parents[2] / "data" / "imports" / "reasoning" / "batch6"
DATASET = BASE / "final_dataset.json"
EXPECTED_CHAPTER_ROWS = 8
EXPECTED_SECTIONS = 32
MIN_PER_CHAPTER = 100


def fail(message: str) -> None:
    raise SystemExit("ERROR: " + message)


def connect():
    url = os.environ.get("DATABASE_URL")
    if not url:
        fail("DATABASE_URL must be set by the process-only local override")
    dsn = parse_dsn(url)
    host = (dsn.get("host") or "").lower()
    dbname = dsn.get("dbname")
    if host not in {"127.0.0.1", "localhost", "::1"}:
        fail(f"refusing non-local host {host!r}")
    if dbname != "ssc_prep":
        fail(f"refusing database {dbname!r}; expected ssc_prep")
    conn = psycopg2.connect(url)
    conn.autocommit = False
    return conn


def option_id(question_id: str, key: str) -> str:
    return str(
        uuid.uuid5(
            uuid.NAMESPACE_URL,
            f"https://ssc-prep.local/banking-reasoning/option/{question_id}/{key}",
        )
    )


def load_dataset(path: pathlib.Path | None = None) -> dict:
    target = path or DATASET
    if not target.exists():
        fail(f"missing assembled dataset {target}")
    return json.loads(target.read_text(encoding="utf-8"))


def preflight(cur, dataset: dict) -> None:
    chapters = dataset["chapters"]
    expected_rows = len(dataset.get("chapter_keys", {})) * len(("banking-clerk", "banking-po"))
    if len(chapters) != expected_rows:
        fail(f"expected {expected_rows} exam/chapter rows, found {len(chapters)}")
    sections = {
        f"{chapter['section_prefix']}_part_{part}"
        for chapter in chapters
        for part in (1, 2, 3, 4)
    }
    expected_sections = {
        f"{exam.replace('-', '_')}_reasoning_{key}_part_{part}"
        for exam in ("banking-clerk", "banking-po")
        for key in dataset["chapter_keys"].values()
        for part in (1, 2, 3, 4)
    }
    if sections != expected_sections:
        fail(f"planned section names do not match the expected {len(expected_sections)} unique sections")
    if len(sections) != len(expected_sections):
        fail(f"expected {len(expected_sections)} unique sections, found {len(sections)}")

    planned_ids = [row["id"] for chapter in chapters for row in chapter["questions"]]
    if len(planned_ids) != len(set(planned_ids)):
        fail("planned question IDs are not unique")
    for chapter in chapters:
        cur.execute("SELECT name, slug FROM chapters WHERE id = %s", (chapter["chapter_id"],))
        row = cur.fetchone()
        if not row or row[1] != chapter["slug"]:
            fail(f"chapter {chapter['chapter_id']} does not match slug {chapter['slug']}")
        sizes = [sum(1 for q in chapter["questions"] if q["part"] == part) for part in (1, 2, 3, 4)]
        if sizes != chapter["part_sizes"]:
            fail(f"{chapter['exam_slug']}/{chapter['slug']}: section sizes {sizes} != {chapter['part_sizes']}")
        if chapter["total"] < MIN_PER_CHAPTER:
            fail(f"{chapter['exam_slug']}/{chapter['slug']}: only {chapter['total']} questions")

        # Every active question in each target chapter must be part of this batch.
        cur.execute(
            "SELECT id FROM questions WHERE chapter_id = %s AND is_active = true",
            (chapter["chapter_id"],),
        )
        existing_ids = {str(r[0]) for r in cur.fetchall()}
        planned = {q["id"] for q in chapter["questions"]}
        if not existing_ids.issubset(planned):
            fail(
                f"{chapter['exam_slug']}/{chapter['slug']}: {len(existing_ids - planned)} "
                "active question(s) are not in the assembled dataset"
            )

    # A section name must not already be used by another chapter.
    for section in sorted(sections):
        cur.execute(
            "SELECT DISTINCT chapter_id FROM questions WHERE section = %s AND is_active = true",
            (section,),
        )
        owners = {str(r[0]) for r in cur.fetchall()}
        if len(owners) > 1:
            fail(f"section {section} is already shared across chapters")
        if owners and not any(str(c["chapter_id"]) in owners for c in chapters):
            fail(f"section {section} is already used outside the target chapters")

    # PO copies of existing Clerk questions need their source options.
    for chapter in chapters:
        for row in chapter["questions"]:
            if row["origin"] != "existing-clerk-copy":
                continue
            cur.execute("SELECT COUNT(*) FROM question_options WHERE question_id = %s", (row["source_id"],))
            if cur.fetchone()[0] not in (4, 5):
                fail(f"source question {row['source_id']} has invalid options")


def upsert_question(cur, chapter: dict, row: dict) -> str:
    qid = row["id"]
    if row["origin"] == "existing-clerk":
        cur.execute("SELECT chapter_id FROM questions WHERE id = %s", (qid,))
        found = cur.fetchone()
        if found and str(found[0]) != chapter["chapter_id"]:
            fail(f"question {qid} exists in a different chapter; refusing to move it")
        cur.execute(
            """
            UPDATE questions
            SET section = %s, explanation = %s, is_active = true, updated_at = now()
            WHERE id = %s
            """,
            (row["section"], row["explanation"], qid),
        )
        return "updated-existing"

    if row["origin"] == "existing-clerk-copy":
        cur.execute(
            "SELECT option_key, option_text, is_correct FROM question_options WHERE question_id = %s ORDER BY option_key",
            (row["source_id"],),
        )
        source_options = cur.fetchall()
        options = {r[0]: r[1] for r in source_options}
        correct = [r[0] for r in source_options if r[2]]
        if len(correct) != 1:
            fail(f"source question {row['source_id']} does not have exactly one correct option")
        row = {**row, "correct_option": correct[0]}
    else:
        options = row["options"]

    keys = sorted(options)
    if keys not in (["A", "B", "C", "D"], ["A", "B", "C", "D", "E"]):
        fail(f"question {row['id']}: invalid option keys {keys}")
    if row["correct_option"] not in keys:
        fail(f"question {row['id']}: invalid answer key")

    cur.execute("SELECT chapter_id FROM questions WHERE id = %s", (qid,))
    found = cur.fetchone()
    if found is None:
        cur.execute(
            """
            INSERT INTO questions
                (id, chapter_id, question_text, explanation, difficulty,
                 is_pyq, pyq_year, pyq_exam_name, source, is_active, section)
            VALUES (%s, %s, %s, %s, %s, false, NULL, NULL, %s, true, %s)
            """,
            (
                qid, chapter["chapter_id"], row["question_text"], row["explanation"],
                row["difficulty"], row["source"][:255], row["section"],
            ),
        )
        result = "inserted"
    else:
        if str(found[0]) != chapter["chapter_id"]:
            fail(f"question {qid} exists in a different chapter; refusing to move it")
        cur.execute(
            """
            UPDATE questions
            SET question_text = %s, explanation = %s, difficulty = %s,
                is_pyq = false, pyq_year = NULL, pyq_exam_name = NULL,
                source = %s, is_active = true, section = %s, updated_at = now()
            WHERE id = %s
            """,
            (
                row["question_text"], row["explanation"], row["difficulty"],
                row["source"][:255], row["section"], qid,
            ),
        )
        result = "updated"

    for index, key in enumerate(keys, 1):
        cur.execute(
            """
            INSERT INTO question_options
                (id, question_id, option_key, option_text, display_order, is_correct)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (question_id, option_key)
            DO UPDATE SET option_text = EXCLUDED.option_text,
                          display_order = EXCLUDED.display_order,
                          is_correct = EXCLUDED.is_correct
            """,
            (
                option_id(qid, key), qid, key, options[key], index,
                key == row["correct_option"],
            ),
        )
    cur.execute(
        "DELETE FROM question_options WHERE question_id = %s AND option_key <> ALL(%s::text[])",
        (qid, keys),
    )
    return result


def post_check(cur, dataset: dict) -> list[str]:
    problems: list[str] = []
    for chapter in dataset["chapters"]:
        section = chapter["section_prefix"]
        for part, expected in zip((1, 2, 3, 4), chapter["part_sizes"]):
            cur.execute(
                "SELECT COUNT(*) FROM questions WHERE chapter_id = %s AND section = %s AND is_active = true",
                (chapter["chapter_id"], f"{section}_part_{part}"),
            )
            actual = cur.fetchone()[0]
            if actual != expected:
                problems.append(f"{chapter['exam_slug']}/{chapter['slug']} part {part}: {actual} != {expected}")
        cur.execute(
            """
            SELECT COUNT(*) FROM questions
            WHERE chapter_id = %s AND is_active = true AND section IS NULL
            """,
            (chapter["chapter_id"],),
        )
        if cur.fetchone()[0]:
            problems.append(f"{chapter['exam_slug']}/{chapter['slug']}: unsectioned active questions")
        cur.execute(
            """
            SELECT COUNT(*) FROM (
              SELECT lower(btrim(question_text)) FROM questions
              WHERE chapter_id = %s AND is_active = true
              GROUP BY 1 HAVING COUNT(*) > 1
            ) d
            """,
            (chapter["chapter_id"],),
        )
        if cur.fetchone()[0]:
            problems.append(f"{chapter['exam_slug']}/{chapter['slug']}: duplicate question text")
        cur.execute(
            """
            SELECT COUNT(*) FROM questions q
            WHERE q.chapter_id = %s AND q.is_active = true
              AND (q.explanation IS NULL OR btrim(q.explanation) = '')
            """,
            (chapter["chapter_id"],),
        )
        if cur.fetchone()[0]:
            problems.append(f"{chapter['exam_slug']}/{chapter['slug']}: blank explanations")
        cur.execute(
            """
            SELECT COUNT(*) FROM questions q
            WHERE q.chapter_id = %s AND q.is_active = true
              AND (
                SELECT COUNT(*) FROM question_options o WHERE o.question_id = q.id
              ) NOT IN (4, 5)
            """,
            (chapter["chapter_id"],),
        )
        if cur.fetchone()[0]:
            problems.append(f"{chapter['exam_slug']}/{chapter['slug']}: invalid option count")
        cur.execute(
            """
            SELECT COUNT(*) FROM questions q
            WHERE q.chapter_id = %s AND q.is_active = true
              AND (
                SELECT COUNT(*) FROM question_options o
                WHERE o.question_id = q.id AND o.is_correct = true
              ) <> 1
            """,
            (chapter["chapter_id"],),
        )
        if cur.fetchone()[0]:
            problems.append(f"{chapter['exam_slug']}/{chapter['slug']}: invalid answer key count")
        cur.execute(
            """
            SELECT COUNT(*) FROM questions q
            WHERE q.chapter_id = %s AND q.is_active = true AND q.difficulty::text NOT IN ('EASY','MEDIUM','HARD')
            """,
            (chapter["chapter_id"],),
        )
        if cur.fetchone()[0]:
            problems.append(f"{chapter['exam_slug']}/{chapter['slug']}: invalid difficulty")
    return problems


def main() -> int:
    dry_run = "--dry-run" in sys.argv
    dataset_path = DATASET
    if "--dataset" in sys.argv:
        dataset_path = pathlib.Path(sys.argv[sys.argv.index("--dataset") + 1])
    dataset = load_dataset(dataset_path)
    conn = connect()
    try:
        cur = conn.cursor()
        preflight(cur, dataset)
        expected_sections_count = len(dataset.get("chapter_keys", {})) * len(("banking-clerk", "banking-po")) * 4
        print(f"preflight OK: {len(dataset['chapters'])} chapter rows, {expected_sections_count} unique sections")
        if dry_run:
            conn.rollback()
            print("dry run: no database changes written")
            return 0
        stats: Counter = Counter()
        for chapter in dataset["chapters"]:
            for row in chapter["questions"]:
                stats[upsert_question(cur, chapter, row)] += 1
        problems = post_check(cur, dataset)
        if problems:
            conn.rollback()
            for problem in problems:
                print("POST-CHECK FAIL:", problem)
            fail("post-import checks failed; transaction rolled back")
        conn.commit()
        print(
            f"import committed: {stats['inserted']} inserted, "
            f"{stats['updated']} updated, {stats['updated-existing']} existing rows re-sectioned"
        )
        return 0
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
