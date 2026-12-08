"""Dry-run / apply Advanced Maths completion batch through the real import service."""
from __future__ import annotations

import json
import sys
from pathlib import Path

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")
sys.path.insert(0, str(BACKEND))

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session, sessionmaker  # noqa: E402

from app.services.question_import_service import import_questions  # noqa: E402

BATCH = BACKEND / "data" / "advanced_completion" / (
    sys.argv[2] if len(sys.argv) > 2 else "generated_advanced.json"
)


def build_payload(rows: list[dict]) -> list[dict]:
    payload = []
    for row in rows:
        options = row["options"]
        record = {
            "subject_slug": row.get("subject_slug") or "maths",
            "subcategory_slug": row.get("subcategory_slug") or "advanced-maths",
            "chapter_slug": row["chapter_slug"],
            "question_text": row["question_text"],
            "correct_option": row["correct_option"],
            "explanation": row["explanation"],
            "difficulty": row["difficulty"],
            "is_pyq": bool(row.get("is_pyq") or False),
            "source": row.get("source") or None,
        }
        for key, label in (("A", "option_a"), ("B", "option_b"), ("C", "option_c"), ("D", "option_d")):
            record[label] = options.get(key, "")
        payload.append(record)
    return payload


def main() -> int:
    apply_now = "--apply" in sys.argv
    rows = json.loads(BATCH.read_text(encoding="utf-8"))
    data = json.dumps({"questions": build_payload(rows)}).encode("utf-8")
    engine = create_engine("postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")
    session: Session = sessionmaker(bind=engine)()
    try:
        summary = import_questions(
            session,
            data,
            "application/json",
            BATCH.name,
            dry_run=not apply_now,
        )
    finally:
        session.close()
        engine.dispose()

    print("total_records:", summary.total_records)
    print("would_import:", summary.would_import)
    print("imported:", summary.imported)
    print("duplicates:", summary.duplicates)
    print("aborted:", summary.aborted)
    print("errors:", len(summary.errors))
    for error in summary.errors[:40]:
        print("  ", error)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
