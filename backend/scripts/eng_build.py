"""Combine all SSC English generator modules into generated_eng.json + import payload."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")
sys.path.insert(0, str(BACKEND / "scripts"))

from eng_gen_grammar1 import grammar1_candidates  # noqa: E402
from eng_gen_grammar2 import grammar2_candidates  # noqa: E402
from eng_gen_grammar3 import grammar3_candidates  # noqa: E402
from eng_gen_grammar4 import grammar4_candidates  # noqa: E402

OUT_DIR = BACKEND / "data" / "english_completion"
EXPECTED_SLUGS = [
    "descriptive", "parts-of-speech", "basics-of-grammar", "noun", "pronoun",
    "adjective", "article", "verb-basics", "verb-advance",
    "subject-and-verb-agreement", "tense", "voice", "adverb",
    "conjunction", "narration", "question-tag", "preposition",
    "para-jumble", "cloze-test", "reading-comprehension",
    "spotting-errors", "sentence-improvement",
]


def build() -> list[dict]:
    rows = []
    rows += grammar1_candidates()
    rows += grammar2_candidates()
    rows += grammar3_candidates()
    rows += grammar4_candidates()
    return rows


def import_payload(rows: list[dict]) -> list[dict]:
    payload = []
    for row in rows:
        opts = row["options"]
        payload.append({
            "exam_slug": "ssc",
            "subject_slug": "english",
            "subcategory_slug": "",
            "chapter_slug": row["chapter_slug"],
            "question_text": row["question_text"],
            "option_a": opts["A"], "option_b": opts["B"],
            "option_c": opts["C"], "option_d": opts["D"],
            "correct_option": row["correct_option"],
            "explanation": row["explanation"],
            "difficulty": row["difficulty"],
            "is_pyq": False,
            "source": row.get("source") or None,
            "section": row["section"],
        })
    return payload


def main() -> int:
    rows = build()
    counts = Counter((r["chapter_slug"], r["_part"]) for r in rows)
    ok = True
    for slug in EXPECTED_SLUGS:
        for part, want in ((1, 20), (2, 30), (3, 40)):
            got = counts.get((slug, part), 0)
            if got != want:
                print(f"MISMATCH {slug} part{part}: got {got} want {want}")
                ok = False
    print("total:", len(rows), "expected:", 22 * 90)
    texts = [r["question_text"].strip().lower() for r in rows]
    print("unique texts:", len(set(texts)))
    if len(set(texts)) != len(texts):
        ok = False
        seen = {}
        for t in texts:
            if t in seen:
                print("DUP:", t[:120])
            seen[t] = 1
    for r in rows:
        vals = list(r["options"].values())
        assert len(vals) == 4 and len(set(vals)) == 4, r["question_text"][:80]
        assert r["options"][r["correct_option"]]
        assert r["is_pyq"] is False
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "generated_eng.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT_DIR / "import_payload_eng.json").write_text(
        json.dumps({"questions": import_payload(rows)}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote", OUT_DIR / "generated_eng.json")
    print("COUNTS_OK" if ok else "COUNTS_BAD")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
