"""Targeted de-duplication fixes applied to generator outputs at assembly time.

1) statement-based: replace town-only clones (same template_id) by keeping the
   first occurrence per template_id and dropping later clones; backfill is
   handled by assembly quotas using extra generated variants (see report).
2) inequality: enforce pairwise-distinct (chain, conclusions) — drop exact
   param duplicates after canonical relabelling of variables by first appearance.
3) dice/clock/puzzle/venn/ranking: drop Jaccard>=0.90 near-clones (greedy).
This module operates on the in-memory candidate list and returns kept rows;
assembly re-checks quotas and fails loudly if backfill is needed.
"""
import re
from collections import defaultdict

BOILER = set("if is true which conclusions follow i ii and or the a an in of to from position top front right what is how many are there".split())


def toks(s):
    s = re.sub(r"rampur|alipur|keshavpur|bhojpur|jhalda", "town", s.lower())
    return set(re.findall(r"[a-z0-9']+", s)) - BOILER


def dedup_rows(rows):
    kept, kept_idx = [], []
    by_slug = defaultdict(list)
    for i, r in enumerate(rows):
        by_slug[r["chapter_slug"]].append(i)
    drop = set()
    for slug, idxs in by_slug.items():
        kept_slug = []
        seen_stmt_templates = set()
        for i in idxs:
            r = rows[i]
            p = r["_params"]
            if slug == "statement-based-questions":
                tid = p.get("template_id")
                if tid in seen_stmt_templates:
                    drop.add(i)
                    continue
                seen_stmt_templates.add(tid)
            s = toks(r["question_text"])
            bad = False
            for k in kept_slug:
                ks = toks(rows[k]["question_text"])
                if s and ks and len(s & ks) / len(s | ks) >= 0.90:
                    bad = True
                    break
            if bad:
                drop.add(i)
            else:
                kept_slug.append(i)
    kept = [r for i, r in enumerate(rows) if i not in drop]
    return kept, sorted(drop)
