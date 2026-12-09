"""READ-ONLY critical audit of SSC English questions in local DB.

No writes to any database. Matches DB rows 1:1 to generated_eng.json,
re-runs independent recomputation (eng_audit.expected_for) on the matched
items, checks API availability via test_service, provenance from DB source
fields, duplicates, and unit/section mapping.
"""
from __future__ import annotations

import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")
sys.path.insert(0, str(BACKEND))
sys.path.insert(0, str(BACKEND / "scripts"))
os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")
os.environ.setdefault("SECRET_KEY", "local-dev-secret-key-not-for-production-123456")

from sqlalchemy import create_engine, func, select, text  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

SID = "ec77c1b9-6470-4b18-bcfe-8f1bb0d34631"
EXAM_SSC = None


def norm(s):
    return " ".join(unicodedata.normalize("NFKC", str(s)).casefold().split())


def toks(s):
    return set(re.findall(r"[a-z0-9']+", s.lower()))


def main():
    engine = create_engine("postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")
    Session = sessionmaker(bind=engine)
    db = Session()
    from app.models import Chapter, Exam, Question, QuestionOption, Subject
    from app.services.test_service import get_test_availability

    exam_id = db.scalar(select(Exam.id).where(Exam.slug == "ssc"))
    subject_id = db.scalar(select(Subject.id).where(Subject.exam_id == exam_id, Subject.slug == "english"))

    chapters = db.execute(
        select(Chapter).where(Chapter.subject_id == subject_id).order_by(Chapter.display_order)
    ).scalars().all()

    # --- DB stored counts per chapter/section ---
    rows = db.execute(text(
        "select ch.id, ch.name, ch.slug, ch.is_active, ch.display_order, ch.subcategory_id, "
        "count(q.id) filter (where q.is_active) as active_q, count(q.id) as all_q, "
        "count(*) filter (where q.section like '%_part_1') as s1, "
        "count(*) filter (where q.section like '%_part_2') as s2, "
        "count(*) filter (where q.section like '%_part_3') as s3, "
        "count(*) filter (where q.is_pyq) as pyq "
        "from chapters ch left join questions q on q.chapter_id=ch.id "
        "where ch.subject_id=:s group by ch.id order by ch.display_order"), {"s": str(subject_id)}).fetchall()
    stored = {r.slug: r for r in rows}

    # --- structural integrity of stored English questions ---
    eng_qids = db.execute(text(
        "select q.id from questions q join chapters ch on ch.id=q.chapter_id where ch.subject_id=:s"), {"s": str(subject_id)}).fetchall()
    opt_stats = db.execute(text(
        "select q.id, count(o.id) as n, count(*) filter (where o.is_correct) as ncorr, "
        "count(distinct lower(o.option_text)) as ndistinct "
        "from questions q join chapters ch on ch.id=q.chapter_id "
        "left join question_options o on o.question_id=q.id "
        "where ch.subject_id=:s group by q.id"), {"s": str(subject_id)}).fetchall()
    bad_struct = [r for r in opt_stats if r.n != 4 or r.ncorr != 1 or r.ndistinct != 4]
    expl_missing = db.execute(text(
        "select count(*) from questions q join chapters ch on ch.id=q.chapter_id "
        "join question_options o on o.question_id=q.id and o.is_correct "
        "where ch.subject_id=:s and (q.explanation is null or position(o.option_text in q.explanation)=0)"), {"s": str(subject_id)}).scalar()
    pyq_total = db.execute(text(
        "select count(*) from questions q join chapters ch on ch.id=q.chapter_id where ch.subject_id=:s and q.is_pyq"), {"s": str(subject_id)}).scalar()
    sources = db.execute(text(
        "select q.source, q.difficulty, count(*) from questions q join chapters ch on ch.id=q.chapter_id "
        "where ch.subject_id=:s group by q.source, q.difficulty order by 3 desc"), {"s": str(subject_id)}).fetchall()

    # --- API availability per section (read-only, no attempt creation) ---
    api_avail = {}
    for ch in chapters:
        for part, cnt in ((1, 20), (2, 30), (3, 40)):
            section = f"ssc_english_{ch.slug.replace('-', '_')}_part_{part}"
            try:
                av = get_test_availability(db, exam_id, subject_id, "CHAPTER_WISE", ch.id, None, None, cnt, None, section)
                api_avail[(ch.slug, part)] = av["available_question_count"]
            except Exception as exc:
                api_avail[(ch.slug, part)] = f"ERR:{getattr(exc, 'status_code', type(exc).__name__)}"
            db.rollback()

    # --- match DB rows to generated items and recompute independently ---
    gen = json.loads((BACKEND / "data" / "english_completion" / "generated_eng.json").read_text(encoding="utf-8"))
    _vocab_path = BACKEND / "data" / "english_completion" / "generated_vocab.json"
    if _vocab_path.exists():
        gen = gen + json.loads(_vocab_path.read_text(encoding="utf-8"))
    gen_by_text = {norm(g["question_text"]): g for g in gen}
    import eng_audit as A

    db_rows = db.execute(text(
        "select q.id, q.chapter_id, q.question_text, q.explanation, q.difficulty, q.section, q.source "
        "from questions q join chapters ch on ch.id=q.chapter_id where ch.subject_id=:s"), {"s": str(subject_id)}).fetchall()
    db_opts = defaultdict(dict)
    for r in db.execute(text(
        "select o.question_id, o.option_key, o.option_text, o.is_correct from question_options o "
        "join questions q on q.id=o.question_id join chapters ch on ch.id=q.chapter_id where ch.subject_id=:s"), {"s": str(subject_id)}).fetchall():
        db_opts[str(r.question_id)][r.option_key] = (r.option_text, bool(r.is_correct))

    per_slug = defaultdict(lambda: {"matched": 0, "unmatched": 0, "recompute_pass": 0, "recompute_fail": 0,
                                    "ambiguous_distractor": 0, "mismatch_fields": 0})
    fails = []
    ambig = []
    slug_by_chid = {str(c.id): c.slug for c in chapters}
    for r in db_rows:
        slug = slug_by_chid.get(str(r.chapter_id), "?")
        g = gen_by_text.get(norm(r.question_text))
        if g is None:
            per_slug[slug]["unmatched"] += 1
            continue
        per_slug[slug]["matched"] += 1
        opts = db_opts.get(str(r.id), {})
        db_correct_text = next((t for t, okk in opts.values() if okk), None)
        # field-level match DB vs generated artifact
        if (db_correct_text != g["options"][g["correct_option"]]
                or r.section != g["section"] or str(r.difficulty) != g["difficulty"]
                or norm(r.explanation or "") != norm(g["explanation"])):
            per_slug[slug]["mismatch_fields"] += 1
            fails.append((str(r.id), slug, "field mismatch DB vs generated artifact"))
        # independent recomputation
        try:
            exp = A.expected_for(g)
        except Exception as exc:
            exp = f"EXC:{exc!r}"
        correct_text = g["options"][g["correct_option"]]
        ok = False
        if isinstance(exp, set):
            ok = correct_text in exp or correct_text.lower() in {e.lower() for e in exp}
            if ok:
                distractors = [v for k, v in g["options"].items() if k != g["correct_option"]]
                bad = [d for d in distractors if d in exp or d.lower() in {e.lower() for e in exp}]
                if bad:
                    per_slug[slug]["ambiguous_distractor"] += 1
                    ambig.append((str(r.id), slug, g["_params"].get("kind"), correct_text, bad))
        elif isinstance(exp, str) and not exp.startswith("__"):
            ok = A.norm(exp) == A.norm(correct_text) or (g["_params"].get("kind") == "noun_kind" and A.norm(correct_text).lower().startswith(A.norm(exp).lower()))
        if ok:
            per_slug[slug]["recompute_pass"] += 1
        else:
            per_slug[slug]["recompute_fail"] += 1
            fails.append((str(r.id), slug, f"recompute exp={exp!r} got={correct_text!r} kind={g['_params'].get('kind')}"))

    # --- duplicates ---
    texts = [norm(r.question_text) for r in db_rows]
    exact_dup = len(texts) - len(set(texts))
    by_slug_texts = defaultdict(list)
    for r in db_rows:
        by_slug_texts[slug_by_chid.get(str(r.chapter_id), "?")].append(r.question_text)
    near = Counter()
    for slug, ts in by_slug_texts.items():
        sets = [toks(t) for t in ts]
        for i in range(len(sets)):
            for j in range(i + 1, len(sets)):
                if not sets[i] or not sets[j]:
                    continue
                jac = len(sets[i] & sets[j]) / len(sets[i] | sets[j])
                if jac >= 0.99:
                    near[(slug, ">=0.99")] += 1
                elif jac >= 0.95:
                    near[(slug, ">=0.95")] += 1
                elif jac >= 0.90:
                    near[(slug, ">=0.90")] += 1

    # --- cross-unit near duplicates (>=0.90, different slugs) ---
    all_rows = [(slug_by_chid.get(str(r.chapter_id), "?"), toks(r.question_text)) for r in db_rows]
    cross_pairs = []
    for i in range(len(all_rows)):
        si, ti = all_rows[i]
        if not ti:
            continue
        for j in range(i + 1, len(all_rows)):
            sj, tj = all_rows[j]
            if si == sj or not tj:
                continue
            jac = len(ti & tj) / len(ti | tj)
            if jac >= 0.90:
                cross_pairs.append((round(jac, 2), si, sj))
    cross_counter = Counter((a, b) for _, a, b in cross_pairs)

    # --- vocabulary elsewhere / introduction deps ---
    vocab_elsewhere = db.execute(text(
        "select ex.slug, s.slug, ch.slug, ch.is_active, count(q.id) "
        "from chapters ch join subjects s on s.id=ch.subject_id join exams ex on ex.id=s.exam_id "
        "left join questions q on q.chapter_id=ch.id "
        "where lower(ch.name) like '%vocab%' group by ex.slug, s.slug, ch.slug, ch.is_active order by 1,2")).fetchall()
    intro = stored.get("introduction")
    intro_deps = {}
    if intro:
        cid = str(intro.id)
        intro_deps = {
            "questions": db.execute(text("select count(*) from questions where chapter_id=:i"), {"i": cid}).scalar(),
            "attempts": db.execute(text("select count(*) from test_attempts where chapter_id=:i"), {"i": cid}).scalar(),
            "rotations": db.execute(text("select count(*) from user_chapter_rotations where chapter_id=:i"), {"i": cid}).scalar(),
            "history": db.execute(text("select count(*) from user_question_history where chapter_id=:i"), {"i": cid}).scalar(),
        }

    out = {
        "units": [
            {"slug": r.slug, "name": r.name, "id": str(r.id), "is_active": bool(r.is_active),
             "display_order": r.display_order, "subcategory_id": str(r.subcategory_id) if r.subcategory_id else None,
             "stored_active": int(r.active_q), "stored_all": int(r.all_q), "s1": int(r.s1), "s2": int(r.s2), "s3": int(r.s3),
             "pyq": int(r.pyq),
             "api_s1": api_avail.get((r.slug, 1)), "api_s2": api_avail.get((r.slug, 2)), "api_s3": api_avail.get((r.slug, 3)),
             "matched": per_slug[r.slug]["matched"], "unmatched": per_slug[r.slug]["unmatched"],
             "recompute_pass": per_slug[r.slug]["recompute_pass"], "recompute_fail": per_slug[r.slug]["recompute_fail"],
             "ambiguous_distractor": per_slug[r.slug]["ambiguous_distractor"], "mismatch_fields": per_slug[r.slug]["mismatch_fields"]}
            for r in rows
        ],
        "totals": {
            "db_questions": len(db_rows), "bad_structure_rows": len(bad_struct),
            "explanation_missing_answer": int(expl_missing), "pyq_total": int(pyq_total),
            "exact_duplicate_texts": exact_dup, "near_pairs": {f"{k[0]} {k[1]}": v for k, v in sorted(near.items())},
            "recompute_pass": sum(v["recompute_pass"] for v in per_slug.values()),
            "recompute_fail": sum(v["recompute_fail"] for v in per_slug.values()),
            "ambiguous_distractor_items": sum(v["ambiguous_distractor"] for v in per_slug.values()),
            "unmatched_to_dataset": sum(v["unmatched"] for v in per_slug.values()),
            "cross_unit_pairs_ge_090": len(cross_pairs),
            "cross_unit_pairs_sample": cross_pairs[:20],
        },
        "sources": [(s[0], s[1], int(s[2])) for s in sources],
        "vocab_elsewhere": [tuple(v) for v in vocab_elsewhere],
        "intro_deps": intro_deps,
        "fails_sample": fails[:200],
        "ambig_sample": ambig[:200],
        "bad_structure": [(str(r[0]), int(r[1]), int(r[2]), int(r[3])) for r in bad_struct],
    }
    db.close()
    engine.dispose()
    dest = Path(r"C:\Users\shikh\AppData\Local\Temp\opencode\eng_critical_audit.json")
    dest.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print(json.dumps(out["totals"], indent=1, default=str))
    for u in out["units"]:
        print(u["display_order"], u["slug"], "active=", u["is_active"], "stored=", u["stored_active"],
              (u["s1"], u["s2"], u["s3"]), "api=", (u["api_s1"], u["api_s2"], u["api_s3"]),
              "matched=", u["matched"], "pass=", u["recompute_pass"], "fail=", u["recompute_fail"], "ambig=", u["ambiguous_distractor"])
    print("SOURCES:")
    for s in out["sources"]:
        print(" ", s)
    print("VOCAB ELSEWHERE:", out["vocab_elsewhere"])
    print("INTRO DEPS:", intro_deps)
    if fails:
        print("FAILS:")
        for f in fails[:15]:
            print(" ", f)
    if ambig:
        print("AMBIG:")
        for a in ambig[:15]:
            print(" ", a)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
