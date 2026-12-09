"""READ-ONLY Banking cross-bank originality audit for SSC English.

Compares every SSC English question against all Banking questions:
exact normalized stem, stem+options, and token-Jaccard near matches
(same underlying question with changed names/wording, reused passages).
Legitimate shared grammar rules/vocabulary knowledge are not duplicates;
only high-similarity stem pairs are reported for manual classification.
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from sqlalchemy import create_engine, text

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")


def norm(s):
    return " ".join(unicodedata.normalize("NFKC", str(s)).casefold().split())


def toks(s):
    return set(re.findall(r"[a-z0-9']+", s.lower()))


def main():
    e = create_engine("postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")
    with e.connect() as c:
        ssc = c.execute(text(
            "select q.id, ch.slug, q.question_text, o_correct.option_text from questions q "
            "join chapters ch on ch.id=q.chapter_id join subjects s on s.id=ch.subject_id "
            "join exams ex on ex.id=s.exam_id left join question_options o_correct on o_correct.question_id=q.id and o_correct.is_correct "
            "where ex.slug='ssc' and s.slug='english' order by q.id")).fetchall()
        bank = c.execute(text(
            "select q.id, ex.slug, s.slug, ch.slug, q.question_text, o_correct.option_text from questions q "
            "join chapters ch on ch.id=q.chapter_id join subjects s on s.id=ch.subject_id "
            "join exams ex on ex.id=s.exam_id left join question_options o_correct on o_correct.question_id=q.id and o_correct.is_correct "
            "where ex.slug like 'banking%%' order by q.id")).fetchall()
        # all banking options for stem+options exact check (hash of sorted option texts per question)
        bank_opts = defaultdict(list)
        for r in c.execute(text(
            "select q.id, o.option_text from question_options o join questions q on q.id=o.question_id "
            "join chapters ch on ch.id=q.chapter_id join subjects s on s.id=ch.subject_id join exams ex on ex.id=s.exam_id "
            "where ex.slug like 'banking%%'")).fetchall():
            bank_opts[str(r[0])].append(norm(r[1]))
        ssc_opts = defaultdict(list)
        for r in c.execute(text(
            "select q.id, o.option_text from question_options o join questions q on q.id=o.question_id "
            "join chapters ch on ch.id=q.chapter_id where ch.subject_id='ec77c1b9-6470-4b18-bcfe-8f1bb0d34631'")).fetchall():
            ssc_opts[str(r[0])].append(norm(r[1]))
    print(f"ssc={len(ssc)} banking={len(bank)}")
    bank_by_norm = {}
    bank_by_stemopts = {}
    bank_toks = []
    index = defaultdict(list)
    for idx, r in enumerate(bank):
        n = norm(r.question_text)
        bank_by_norm.setdefault(n, []).append(r)
        bank_by_stemopts.setdefault((n, tuple(sorted(bank_opts[str(r[0])]))), []).append(r)
        t = toks(r.question_text)
        bank_toks.append(t)
        for tk in t:
            index[tk].append(idx)
    exact, exact_so, near = [], [], []
    for r in ssc:
        n = norm(r.question_text)
        if n in bank_by_norm:
            for b in bank_by_norm[n]:
                exact.append({"ssc_id": str(r[0]), "ssc_slug": r[1], "bank_id": str(b[0]), "bank_exam": b[1], "bank_subject": b[2], "bank_chapter": b[3]})
        key = (n, tuple(sorted(ssc_opts[str(r[0])])))
        if key in bank_by_stemopts:
            for b in bank_by_stemopts[key]:
                exact_so.append({"ssc_id": str(r[0]), "ssc_slug": r[1], "bank_id": str(b[0]), "bank_exam": b[1]})
        t = toks(r.question_text)
        if not t:
            continue
        cand_counts = Counter()
        for tk in t:
            for bi in index.get(tk, []):
                cand_counts[bi] += 1
        for bi, overlap_lb in cand_counts.items():
            bt = bank_toks[bi]
            if not bt:
                continue
            inter = len(t & bt)
            if inter < 0.5 * min(len(t), len(bt)):
                continue
            jac = inter / len(t | bt)
            if jac >= 0.75:
                b = bank[bi]
                near.append({"ssc_id": str(r[0]), "ssc_slug": r[1], "bank_id": str(b[0]), "bank_exam": b[1],
                             "bank_subject": b[2], "bank_chapter": b[3], "jaccard": round(jac, 3),
                             "same_answer_text": (norm(r[3] or "") == norm(b[5] or "")),
                             "ssc_text": r.question_text[:180], "bank_text": b[4][:180],
                             "ssc_answer": r[3], "bank_answer": b[5]})
    near.sort(key=lambda x: -x["jaccard"])
    out = {"ssc_count": len(ssc), "banking_count": len(bank), "exact_stem": exact, "exact_stem_options": exact_so,
           "near_ge_075_count": len(near), "near_ge_090_count": sum(1 for x in near if x["jaccard"] >= 0.90), "near": near[:200]}
    dest = Path(r"C:\Users\shikh\AppData\Local\Temp\opencode\eng_banking_audit.json")
    dest.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print("exact stem:", len(exact), "exact stem+options:", len(exact_so))
    print("near >=0.75:", len(near), ">=0.90:", out["near_ge_090_count"])
    for x in near[:40]:
        print(f"{x['jaccard']} sameAns={x['same_answer_text']} SSC[{x['ssc_slug']}] {x['ssc_id'][:8]} vs BANK[{x['bank_exam']}/{x['bank_subject']}/{x['bank_chapter']}] {x['bank_id'][:8]}")
        print("  SSC:", x["ssc_text"][:150].replace("\n", " "))
        print("  BNK:", x["bank_text"][:150].replace("\n", " "))
        print("  ANS:", x["ssc_answer"], "|", x["bank_answer"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
