"""Dedup: exact vs existing bank registry + near-duplicate Jaccard within generated set."""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")
ROWS = json.loads((BACKEND / "data" / "english_completion" / "generated_eng.json").read_text(encoding="utf-8"))
REG = json.loads((BACKEND / "data" / "advanced_completion" / "existing_all_texts_eng.json").read_text(encoding="utf-8"))


def norm(s: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", s).casefold().split())


def toks(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9']+", s.lower()))


def main() -> int:
    print("registry type:", type(REG), "len:", len(REG))
    reg_texts = REG if isinstance(REG, list) else REG.get("texts", [])
    # entries may be strings or dicts
    reg_norm = set()
    reg_toksets = []
    for e in reg_texts:
        t = e if isinstance(e, str) else (e.get("question_text") or e.get("text") or "")
        if t:
            reg_norm.add(norm(t))
            reg_toksets.append(toks(t))
    print("registry normalized:", len(reg_norm))
    exact_hits = []
    for r in ROWS:
        if norm(r["question_text"]) in reg_norm:
            exact_hits.append(r["question_text"][:120])
    print("exact collisions vs existing bank:", len(exact_hits))
    for h in exact_hits[:10]:
        print("  EXACT:", h)

    # Within-generated near duplicates (per slug pairs + cross-slug same-kind pairs sampled by token overlap)
    by_slug = defaultdict(list)
    for i, r in enumerate(ROWS):
        by_slug[r["chapter_slug"]].append(i)
    flagged = []
    for slug, idxs in by_slug.items():
        sets = {i: toks(ROWS[i]["question_text"]) for i in idxs}
        for a_pos in range(len(idxs)):
            for b_pos in range(a_pos + 1, len(idxs)):
                a, b = idxs[a_pos], idxs[b_pos]
                sa, sb = sets[a], sets[b]
                if not sa or not sb:
                    continue
                j = len(sa & sb) / len(sa | sb)
                if j >= 0.80:
                    flagged.append((j, slug, a, b))
    flagged.sort(reverse=True)
    print(f"within-unit pairs Jaccard>=0.80: {len(flagged)}")
    for j, slug, a, b in flagged[:25]:
        print(f"  {j:.2f} {slug} #{a} vs #{b}")
        print("    A:", ROWS[a]["question_text"][:140])
        print("    B:", ROWS[b]["question_text"][:140])
    # Distribution summary
    buckets = Counter()
    for j, *_ in flagged:
        buckets[round(j, 1)] += 1
    print("buckets(>=0.8):", dict(sorted(buckets.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
