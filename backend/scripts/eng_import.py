"""Dry-run / apply SSC English batch through the real import service (local DB only)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")
sys.path.insert(0, str(BACKEND))

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session, sessionmaker  # noqa: E402

from app.services.question_import_service import import_questions  # noqa: E402

BATCH = BACKEND / "data" / "english_completion" / "import_payload_eng.json"


def main() -> int:
    apply_now = "--apply" in sys.argv
    data = BATCH.read_bytes()
    engine = create_engine("postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")
    session: Session = sessionmaker(bind=engine)()
    try:
        summary = import_questions(session, data, "application/json", BATCH.name, dry_run=not apply_now)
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
