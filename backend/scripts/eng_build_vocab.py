"""Build Vocabulary dataset + import payload from eng_gen_vocab (deterministic)."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")
sys.path.insert(0, str(BACKEND / "scripts"))
from eng_gen_vocab import vocab_candidates  # noqa: E402

OUT = BACKEND / "data" / "english_completion"


def main() -> int:
    rows = vocab_candidates()
    counts = Counter((r["chapter_slug"], r["_part"]) for r in rows)
    assert counts[("vocabulary", 1)] == 20 and counts[("vocabulary", 2)] == 30 and counts[("vocabulary", 3)] == 40, counts
    assert len({r["question_text"] for r in rows}) == 90
    payload = []
    for r in rows:
        opts = r["options"]
        payload.append({
            "exam_slug": "ssc", "subject_slug": "english", "subcategory_slug": "",
            "chapter_slug": "vocabulary", "question_text": r["question_text"],
            "option_a": opts["A"], "option_b": opts["B"], "option_c": opts["C"], "option_d": opts["D"],
            "correct_option": r["correct_option"], "explanation": r["explanation"],
            "difficulty": r["difficulty"], "is_pyq": False, "source": r["source"], "section": r["section"],
        })
    (OUT / "generated_vocab.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "import_payload_vocab.json").write_text(json.dumps({"questions": payload}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("counts:", dict(sorted(counts.items())))
    print("families:", dict(Counter(r["_params"]["kind"] for r in rows)))
    print("wrote generated_vocab.json + import_payload_vocab.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
