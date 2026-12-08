"""Independent structural and duplicate audit of a generated completion batch.

This script deliberately does not import the recipe modules.  It reads the
emitted JSON and re-checks the invariants a student would see:

* exactly four distinct, non-empty A-D options;
* the declared correct option exists and is the only one matching the answer;
* no negative money/count answers and no absurd percentages;
* the explanation mentions the answer;
* exact, numeric-skeleton and content-token duplicates within the batch and
  against every existing Arithmetic question in the live export.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from arithmetic_completion_validate import Registry, content_tokens, jaccard, norm  # noqa: E402

OUT = SCRIPTS.parent / "data" / "pdf_completion"


def numeric(value: str) -> float | None:
    m = re.search(r"-?\d[\d,]*(?:\.\d+)?", value)
    return float(m.group(0).replace(",", "")) if m else None


def main(path: Path) -> int:
    rows = json.loads(path.read_text(encoding="utf-8"))
    existing = json.loads((OUT / "existing_arithmetic_texts.json").read_text(encoding="utf-8"))

    problems: list[tuple[str, str, str]] = []

    for i, row in enumerate(rows):
        chapter = row["chapter_slug"]
        qid = f"{chapter}#{i}"
        options = [row["options"][k] for k in "ABCD"]
        if len(set(options)) != 4:
            problems.append((qid, "duplicate_options", str(options)))
        if any(not opt.strip() for opt in options):
            problems.append((qid, "empty_option", str(options)))
        if row["correct_option"] not in "ABCD":
            problems.append((qid, "bad_correct_option", row["correct_option"]))
        answer = row["options"][row["correct_option"]]
        if sum(1 for opt in options if opt == answer) != 1:
            problems.append((qid, "answer_count", answer))

        ans_num = numeric(answer)
        if ans_num is not None:
            if answer.strip().endswith("%") and not -100 <= ans_num <= 1000:
                problems.append((qid, "percentage_range", answer))
            m = re.search(r"Rs\s*(-?[\d,]+(?:\.\d+)?)", answer)
            if m and float(m.group(1).replace(",", "")) < 0:
                problems.append((qid, "negative_money", answer))
            digits = re.sub(r"[,\s]", "", answer)
            m2 = re.search(r"-?\d+(?:\.\d+)?", digits)
            if m2 and m2.group(0).lstrip("-") not in row["explanation"].replace(",", ""):
                short = m2.group(0).lstrip("-")[:4]
                if short and short not in row["explanation"].replace(",", ""):
                    problems.append((qid, "answer_not_in_explanation", f"{answer} :: {row['explanation'][:120]}"))

        if not re.search(r"[?.]$", row["question_text"]):
            problems.append((qid, "no_question_mark", row["question_text"][-60:]))

        # Stray template artefacts.
        text = row["question_text"]
        for pattern, code in (
            (r"\bNone\b|\bnan\b|\binf\b", "template_artefact"),
            (r"Rs\s*-", "negative_rs"),
            (r"\b0%", "zero_percent"),
            (r"(\d+):\1\b", "equal_ratio"),
            (r"\bx = x\b|\bC\(1 \+", "formula_leak"),
        ):
            if re.search(pattern, text):
                problems.append((qid, code, text[:120]))

    # Duplicate audit against the existing bank and within the batch.
    registry = Registry(existing, semantic_threshold=0.93)
    added = 0
    for i, row in enumerate(rows):
        reason = registry.duplicate_reason(row["question_text"])
        if reason:
            problems.append((f"{row['chapter_slug']}#{i}", f"batch_{reason}", row["question_text"][:120]))
        registry.add(row["question_text"])
        added += 1

    # Cross-chapter near-duplicate pairs inside the batch (exclude same-chapter
    # because the per-chapter registry above already covers them).
    by_chapter: dict[str, list[tuple[int, set[str]]]] = defaultdict(list)
    for i, row in enumerate(rows):
        by_chapter[row["chapter_slug"]].append((i, content_tokens(row["question_text"])))
    chapters = list(by_chapter)
    for a in range(len(chapters)):
        for b in range(a + 1, len(chapters)):
            for ia, ta in by_chapter[chapters[a]]:
                for ib, tb in by_chapter[chapters[b]]:
                    if jaccard(ta, tb) >= 0.85:
                        problems.append((f"{chapters[a]}#{ia}~{chapters[b]}#{ib}", "cross_chapter_similar",
                                         rows[ia]["question_text"][:90]))

    print(f"rows={len(rows)} checked={added} problems={len(problems)}")
    counts = Counter(code for _, code, _ in problems)
    for code, n in counts.most_common():
        print(f"  {code}: {n}")
        for qid, c, detail in problems:
            if c == code:
                print(f"    {qid}: {detail[:200]}")
                break

    # Distribution sanity.
    print("\ncounts by chapter/difficulty")
    for key, n in sorted(Counter((r["chapter_slug"], r["difficulty"]) for r in rows).items()):
        print(f"  {key}: {n}")
    print("\nsource mix")
    for key, n in sorted(Counter(
        ("adapted" if r["source"].startswith("Adapted") else "generated", r["chapter_slug"], r["difficulty"])
        for r in rows
    ).items()):
        print(f"  {key}: {n}")
    return 1 if any(code not in {"cross_chapter_similar"} for _, code, _ in problems) else 0


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "generated_batch_v3.json"
    raise SystemExit(main(target))
