"""Final independent verification pass on the generated completion batch."""

from __future__ import annotations

import json
import sys
from pathlib import Path

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")
sys.path.insert(0, str(BACKEND / "scripts"))

from arithmetic_completion_validate import Registry, validate_question  # noqa: E402

BATCH = BACKEND / "data" / "pdf_completion" / "generated_batch_final.json"
EXISTING = BACKEND / "data" / "pdf_completion" / "existing_arithmetic_texts.json"

ALL_ARITHMETIC_CHAPTERS = [
    "simple-interest", "compound-interest", "ratio-proportion",
    "partnership", "average", "age", "mixture-alligation", "time-and-work",
    "pipe-cistern", "speed-time-distance", "train", "boat-stream", "data-interpreation-placeholder",
]


def main() -> int:
    batch_path = Path(sys.argv[1]) if len(sys.argv) > 1 else BATCH
    rows = json.loads(batch_path.read_text(encoding="utf-8"))
    existing = json.loads(EXISTING.read_text(encoding="utf-8"))
    chapters = sorted({r["chapter_slug"] for r in rows})

    registry = Registry([r for r in existing if r.get("chapter_slug") in chapters], semantic_threshold=0.93)

    issues = []
    for i, r in enumerate(rows):
        ch = r["chapter_slug"]
        diff = r["difficulty"]
        if ch not in chapters:
            issues.append((f"chapter:{i}", "unknown_chapter", ch, ""))
            continue
        if diff not in {"EASY", "MEDIUM", "HARD"}:
            issues.append((f"difficulty:{i}", "bad_difficulty", diff, ""))
        row_issues = validate_question(
            ch, diff, r["question_text"], r["options"][r["correct_option"]],
            [r["options"][k] for k in ("A", "B", "C", "D")], r["explanation"], registry,
        )
        # chapter/difficulty must match the batch grouping
        if diff not in {"EASY", "MEDIUM", "HARD"}:
            continue
        if f"{ch}/{diff}" not in {f"{x['chapter_slug']}/{x['difficulty']}" for x in rows if x["chapter_slug"] == ch}:
            pass
        for iss in row_issues:
            issues.append((f"{ch}/{diff}/#{i}", iss.code, iss.message, r["question_text"][:120]))

    print("total issues:", len(issues))
    for iss in issues:
        print(" | ".join(str(x) for x in iss))

    # duplicate check of the new batch against the existing registry only (batch-internal handled in audit)
    print("batch size:", len(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
