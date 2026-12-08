"""Second-pass semantic sanity checks on the generated batch."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "pdf_completion"


def number(text: str) -> float | None:
    m = re.search(r"-?\d[\d,]*(?:\.\d+)?", text)
    return float(m.group(0).replace(",", "")) if m else None


def main(path: Path) -> int:
    rows = json.loads(path.read_text(encoding="utf-8"))
    issues = []
    for i, r in enumerate(rows):
        q = r["question_text"]
        ans = r["options"][r["correct_option"]]
        v = number(ans)
        qid = f"{r['chapter_slug']}#{i}"
        if v is None:
            continue
        low = q.casefold()
        # "How much more" with a negative answer is a sign/label error.
        if "how much more" in low and v < 0:
            issues.append((qid, "negative_more", q[:110], ans))
        # "Find the profit" / "profit percentage" with a negative answer.
        if "profit" in low and "loss" not in low and ("find the profit" in low or "profit percentage" in low) and v < 0:
            issues.append((qid, "negative_profit", q[:110], ans))
        # A percentage answer above 100 for a discount.
        if "%" in ans and "discount" in low and v > 100:
            issues.append((qid, "discount_gt_100", q[:110], ans))
        # Zero answers in a "find the profit/loss" question.
        if v == 0 and ("profit" in low or "loss" in low):
            issues.append((qid, "zero_profit", q[:110], ans))
        # Impossible loss percentage.
        if "loss" in low and "%" in ans and v > 100:
            issues.append((qid, "loss_gt_100", q[:110], ans))
        # Negative money anywhere in options.
        for key, opt in r["options"].items():
            if re.search(r"Rs\s*-", opt):
                issues.append((qid, "negative_option", q[:110], opt))
        # Options must not contain template artefacts.
        for key, opt in r["options"].items():
            if "None" in opt or "nan" in opt or "inf" in opt:
                issues.append((qid, "option_artefact", q[:110], opt))
    print("issues", len(issues))
    for item in issues:
        print(" | ".join(str(x) for x in item))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1])))
