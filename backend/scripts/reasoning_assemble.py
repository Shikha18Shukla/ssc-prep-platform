"""Assemble final Reasoning datasets.

- Existing valid rows (active, minus 13 misplaced Banking-style rows in
  mathematical-operations with 5 options/blank source) keep IDs; sections are
  assigned by difficulty-rank slices 10/20/30/40.
- New candidates from reasoning_gen_a..f get sections by the same combined rank.
- Verifies final per-unit difficulty = 20/40/30/10; relabels new items only if
  the assumed existing quotas mismatch actual DB counts.
- Dedup: exact normalized stem vs ENTIRE bank (all subjects) + within new set.
Dry-run by default (writes datasets only with --write). --apply additionally:
deactivates the 13 contaminated rows and updates existing sections in DB.
Import of new rows is done via eng import service script reasoning_import.py.
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")
sys.path.insert(0, str(BACKEND))
sys.path.insert(0, str(BACKEND / "scripts"))
from sqlalchemy import create_engine, text  # noqa: E402

SID = "5d099211-9ad7-419c-a396-5b5d7a6677ed"
OUT = BACKEND / "data" / "reasoning_completion"
DIFF_RANK = {"EASY": 0, "MEDIUM": 1, "HARD": 2, "ADVANCED": 3}
TARGET = {"EASY": 20, "MEDIUM": 40, "HARD": 30, "ADVANCED": 10}
SLICES = [(1, 10), (2, 20), (3, 30), (4, 40)]


def norm(s):
    return " ".join(unicodedata.normalize("NFKC", str(s)).casefold().split())


def toks(s):
    return set(re.findall(r"[a-z0-9']+", s.lower()))


def _canon_key(r):
    """Parameter-level identity of a candidate (independent of surface wording)."""
    import copy as _copy

    p = r.get("_params") or {}
    slug = r.get("chapter_slug")
    kind = p.get("kind")
    if slug == "statement-based-questions":
        return ("statement", p.get("template_id"))
    if kind in ("inequality", "inequality_coded"):
        decoded = list(p.get("decoded_chain_tokens") or p.get("chain_tokens") or [])
        concl = [c.get("tokens", []) for c in p.get("conclusions", [])]
        mapping = {}
        def canon_tok(t):
            if t in ("<", ">", "<=", ">=", "=") or (len(str(t)) == 1 and str(t).isalpha()):
                if str(t).isalpha() and len(str(t)) == 1:
                    if t not in mapping:
                        mapping[t] = chr(65 + len(mapping))
                    return mapping[t]
                return t
            return t
        return ("ineq", tuple(canon_tok(t) for t in decoded),
                tuple(tuple(canon_tok(t) for t in c) for c in concl))
    if kind == "dice":
        views = tuple(sorted((v.get("top"), v.get("front"), v.get("right")) for v in p.get("views", [])))
        q = p.get("query") or {}
        return ("dice", views, q.get("type"), q.get("face"))
    if slug == "clock-recorded":
        core = {k: v for k, v in p.items() if k != "answer"}
        return ("clock", kind, json.dumps(core, sort_keys=True, default=str))
    if slug == "non-verbal-reasoning":
        state = _copy.deepcopy(p.get("state") or {})
        for f in ("options", "positions", "option_counts"):
            if isinstance(state.get(f), list):
                state[f] = sorted(state[f], key=lambda x: json.dumps(x, sort_keys=True, default=str))
        return ("nvr", kind, json.dumps(state, sort_keys=True, default=str))
    if kind in ("series_number", "series_letter", "series_alnum"):
        terms = p.get("full_terms") or p.get("terms") or []
        return ("series", kind, tuple(str(x) for x in terms), p.get("query"))
    if kind == "syllogism":
        return ("syll", tuple(tuple(s) for s in p.get("statements", [])),
                tuple(tuple(c) for c in p.get("conclusions", [])))
    if kind == "mathops_subst":
        return ("subst", tuple(p.get("numbers", [])), tuple(p.get("operators", [])),
                tuple(p.get("bracket") or ()), tuple(sorted((p.get("substitution") or {}).items())))
    if kind == "mathops_coded":
        return ("coded", p.get("symbol"), p.get("rule_python"),
                tuple(sorted((p.get("values") or {}).items())))
    if kind == "mathops_interchange":
        return ("interchange", tuple(p.get("numbers", [])), tuple(p.get("operators", [])),
                p.get("target"), json.dumps(p.get("swap") or {}, sort_keys=True, default=str))
    if kind in ("alpha_count", "alpha_position", "alpha_transform"):
        return ("alpha", kind, p.get("sequence"),
                json.dumps(p.get("query") or {}, sort_keys=True, default=str),
                json.dumps(p.get("operations") or [], sort_keys=True, default=str))
    return ("exact", norm(r.get("question_text", "")))


def dedup_new(rows):
    """Parameter-level dedup (keep first): exact stem, statement template_id,
    and canonical parameter signatures. Textually similar but parameter-distinct
    variants (different inequality chains, dice views, clock times, NVR states)
    are retained, as they are genuinely different questions."""
    kept, seen, deferred = [], set(), []
    stmt_variant_counts = {}
    for r in rows:
        slug = r["chapter_slug"]
        stem_key = (slug, norm(r["question_text"]))
        key = (slug, _canon_key(r))
        is_stmt = slug == "statement-based-questions"
        if is_stmt:
            tid = (r.get("_params") or {}).get("template_id")
            c = stmt_variant_counts.get(tid, 0)
            stmt_variant_counts[tid] = c + 1
            if c >= 2:
                continue
            if c == 1 and stem_key not in seen:
                # reserve key so a third variant is dropped, but defer this
                # second slot-variant behind all first occurrences
                seen.add(stem_key)
                seen.add(key)
                deferred.append(r)
                continue
            if stem_key in seen:
                continue
            seen.add(stem_key)
            seen.add(key)
            kept.append(r)
            continue
        if stem_key in seen or key in seen:
            continue
        seen.add(stem_key)
        seen.add(key)
        kept.append(r)
    return kept + deferred


def select_quota(rows):
    """After parameter-level dedup, clip each chapter/difficulty to the exact
    new-quota (keeps the first N per band; statement extras may exceed quotas
    in individual bands and are trimmed deterministically)."""
    from collections import Counter as _Counter
    from reasoning_completion_common import NEW_QUOTAS as _NQ
    counts = _Counter()
    kept = []
    for r in rows:
        key = (r["chapter_slug"], r["difficulty"])
        if counts[key] >= _NQ.get(key[0], {}).get(key[1], 0):
            continue
        counts[key] += 1
        kept.append(r)
    return kept


def load_new():
    import reasoning_gen_a as GA, reasoning_gen_b as GB, reasoning_gen_c as GC, reasoning_gen_d as GD, reasoning_gen_e as GE, reasoning_gen_f as GF, reasoning_gen_g as GG
    rows = GA.all_candidates() + GB.build() + GC.all_candidates() + GD.build() + GE.all_candidates() + GF.build() + GG.statement_candidates_extra()
    kept = dedup_new(rows)
    dropped = len(rows) - len(kept)
    if dropped:
        print(f"dedup dropped {dropped} parameter-clone candidates before quota assignment")
    kept = select_quota(kept)
    return kept


def main():
    apply_now = "--apply" in sys.argv
    write_now = apply_now or "--write" in sys.argv
    engine = create_engine("postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")
    with engine.begin() as c:
        # contaminated rows inside mathematical-operations
        math_ch = c.execute(text("select id from chapters where subject_id=:s and slug='mathematical-operations'"), {"s": SID}).scalar()
        contaminated = [str(r[0]) for r in c.execute(text(
            "select q.id from questions q where q.chapter_id=:ch and q.is_active and "
            "(select count(*) from question_options o where o.question_id=q.id) <> 4"), {"ch": str(math_ch)}).fetchall()]
        print("contaminated rows:", len(contaminated), contaminated[:3])
        existing = c.execute(text(
            "select q.id::text, ch.slug, q.question_text, q.difficulty::text, q.created_at::text from questions q "
            "join chapters ch on ch.id=q.chapter_id where ch.subject_id=:s and q.is_active"), {"s": SID}).fetchall()
        existing = [r for r in existing if r[0] not in contaminated]
        all_stems = {norm(r[0]) for r in c.execute(text("select question_text from questions")).fetchall()}
    new_rows = load_new()
    # dedup new vs entire bank + within set
    exact_hits = [r["question_text"][:100] for r in new_rows if norm(r["question_text"]) in all_stems]
    print("new exact-vs-bank:", len(exact_hits))
    if len({norm(r["question_text"]) for r in new_rows}) != len(new_rows):
        print("FATAL within-new duplicates")
        return 1
    # near-dup within new (Jaccard >=0.9, same chapter)
    by_slug = defaultdict(list)
    for i, r in enumerate(new_rows):
        by_slug[r["chapter_slug"]].append(i)
    near = 0
    for slug, idxs in by_slug.items():
        sets = {i: toks(new_rows[i]["question_text"]) for i in idxs}
        for a in range(len(idxs)):
            for b in range(a + 1, len(idxs)):
                sa, sb = sets[idxs[a]], sets[idxs[b]]
                if sa and sb and len(sa & sb) / len(sa | sb) >= 0.90:
                    near += 1
    print("within-new near pairs >=0.90:", near)

    # combine per chapter
    ex_by_slug = defaultdict(list)
    for qid, slug, txt, diff, created in existing:
        ex_by_slug[slug].append({"id": qid, "chapter_slug": slug, "question_text": txt, "difficulty": diff, "created_at": created, "is_new": False, "_score": DIFF_RANK[diff]})
    new_by_slug = defaultdict(list)
    for r in new_rows:
        new_by_slug[r["chapter_slug"]].append(r)

    final_rows = []
    updates = []  # (qid, section, difficulty)
    report = {}
    for slug in sorted(set(list(ex_by_slug) + list(new_by_slug))):
        ex = ex_by_slug[slug]
        nw = new_by_slug[slug]
        # reconcile difficulty: actual existing counts vs target; relabel NEW items if needed
        ex_counts = Counter(e["difficulty"] for e in ex)
        need = {d: TARGET[d] - ex_counts.get(d, 0) for d in TARGET}
        have = Counter(r["difficulty"] for r in nw)
        if have != Counter({k: v for k, v in need.items() if v > 0}):
            print(f"RELABEL {slug}: existing={dict(ex_counts)} need={need} have={dict(have)}")
            # adjust: sort new by (_score, difficulty rank); assign needed bands in order
            ordered_new = sorted(nw, key=lambda r: (DIFF_RANK[r["difficulty"]], r.get("_score", 0)))
            bands = []
            for d in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
                bands += [d] * max(0, need[d])
            assert len(bands) == len(ordered_new), (slug, len(bands), len(ordered_new))
            for r, band in zip(ordered_new, bands):
                r["difficulty"] = band
                lo, hi = {"EASY": (0, 1), "MEDIUM": (2, 3), "HARD": (4, 5), "ADVANCED": (6, 99)}[band]
                r["_score"] = min(max(int(r.get("_score", lo) or lo), lo), hi)
        combined = []
        for e in ex:
            combined.append({"kind": "existing", "ref": e, "difficulty": e["difficulty"], "score": DIFF_RANK[e["difficulty"]], "order": e["created_at"]})
        for r in nw:
            combined.append({"kind": "new", "ref": r, "difficulty": r["difficulty"], "score": r.get("_score", 0), "order": ""})
        combined.sort(key=lambda x: (DIFF_RANK[x["difficulty"]], x["score"], x["order"], str(x["ref"].get("id", x["ref"].get("question_text", ""))[:40])))
        assert len(combined) == 100, (slug, len(combined))
        pos = 0
        for part, size in SLICES:
            for item in combined[pos:pos + size]:
                sec = f"ssc_reasoning_{slug.replace('-', '_')}_part_{part}"
                ref = item["ref"]
                if item["kind"] == "existing":
                    updates.append((ref["id"], sec, ref["difficulty"]))
                    final_rows.append({"existing_id": ref["id"], "chapter_slug": slug, "question_text": ref["question_text"], "difficulty": ref["difficulty"], "section": sec})
                else:
                    ref["section"] = sec
                    final_rows.append({"existing_id": None, "chapter_slug": slug, "question_text": ref["question_text"], "difficulty": ref["difficulty"], "section": sec})
            pos += size
        report[slug] = {"existing_valid": len(ex), "new": len(nw), "existing_difficulty": dict(ex_counts),
                        "final_difficulty": dict(Counter(x["difficulty"] for x in combined))}
    print("final per-unit difficulty all 20/40/30/10:", all(v["final_difficulty"] == TARGET for v in report.values()))
    # payload for new rows only
    payload = []
    for r in new_rows:
        o = r["options"]
        rec = {"exam_slug": "ssc", "subject_slug": "reasoning", "subcategory_slug": "",
               "chapter_slug": r["chapter_slug"], "question_text": r["question_text"],
               "option_a": o["A"], "option_b": o["B"], "option_c": o["C"], "option_d": o["D"],
               "correct_option": r["correct_option"], "explanation": r["explanation"],
               "difficulty": r["difficulty"], "is_pyq": False, "source": r.get("source"),
               "section": r["section"]}
        if r.get("image_url"):
            rec["image_url"] = r["image_url"]
        payload.append(rec)
    if write_now:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "generated_reasoning_new.json").write_text(json.dumps(new_rows, ensure_ascii=False, indent=1), encoding="utf-8")
        (OUT / "import_payload_reasoning.json").write_text(json.dumps({"questions": payload}, ensure_ascii=False, indent=1), encoding="utf-8")
        (OUT / "final_bank_manifest.json").write_text(json.dumps({"contaminated_ids": contaminated, "units": report, "existing_updates": updates}, indent=1), encoding="utf-8")
        print("wrote datasets to", OUT)
    if apply_now:
        with engine.begin() as c:
            for cid in contaminated:
                c.execute(text("update questions set is_active=false where id=:i"), {"i": cid})
            n = 0
            for qid, sec, _diff in updates:
                r = c.execute(text("update questions set section=:s where id=:i"), {"s": sec, "i": qid})
                n += r.rowcount
            print(f"deactivated contaminated={len(contaminated)} existing section updates={n}")
    print("existing_updates planned:", len(updates), "new payload:", len(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
