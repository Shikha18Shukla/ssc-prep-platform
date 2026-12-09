"""Assign SSC CGL difficulty metadata (20 Easy / 35 Moderate(MEDIUM) / 25 Hard / 10 Advanced per unit).

Ranking per unit by rubric score (see eng_difficulty_audit.score_item) with
tie-breaks: score desc, part desc, stem length desc (passage/context load),
then text for determinism. Bottom 20 -> EASY, next 35 -> MEDIUM, next 25 ->
HARD, top 10 -> ADVANCED. Dry-run by default; --apply updates DB difficulty
(matched by question_text within SSC English) and both generated JSONs.
Section assignments (20/30/40) are untouched.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")
sys.path.insert(0, str(BACKEND / "scripts"))
sys.path.insert(0, str(BACKEND))
from eng_difficulty_audit import score_item  # noqa: E402
from sqlalchemy import create_engine, text  # noqa: E402

BANDS = ["EASY"] * 20 + ["MEDIUM"] * 35 + ["HARD"] * 25 + ["ADVANCED"] * 10


def ranked(rows):
    by_unit = defaultdict(list)
    for r in rows:
        s, _label, _below, _ctx = score_item(r)
        by_unit[r["chapter_slug"]].append((s, r))
    assignment = {}
    for slug, items in by_unit.items():
        ordered = sorted(items, key=lambda x: (x[0], x[1]["_part"], len(x[1]["question_text"]), x[1]["question_text"]))
        # ordered ascending by difficulty score; bands slice ascending
        for (_s, r), band in zip(ordered, BANDS):
            assignment[r["question_text"]] = band
    return assignment, by_unit


def main() -> int:
    apply_now = "--apply" in sys.argv
    files = [BACKEND / "data" / "english_completion" / "generated_eng.json",
             BACKEND / "data" / "english_completion" / "generated_vocab.json"]
    all_rows = []
    for f in files:
        all_rows += json.loads(f.read_text(encoding="utf-8"))
    assignment, by_unit = ranked(all_rows)
    dist = Counter(assignment.values())
    print("units:", len(by_unit), "distribution:", dict(dist))
    changed = sum(1 for r in all_rows if assignment[r["question_text"]] != r["difficulty"])
    print(f"items needing difficulty change: {changed} (dry_run={not apply_now})")
    for slug in sorted(by_unit):
        c = Counter(assignment[r["question_text"]] for _s, r in by_unit[slug])
        assert c == Counter({"EASY": 20, "MEDIUM": 35, "HARD": 25, "ADVANCED": 10}), (slug, c)
    if not apply_now:
        return 0
    engine = create_engine("postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")
    with engine.begin() as conn:
        n = 0
        for r in all_rows:
            band = assignment[r["question_text"]]
            if band == r["difficulty"]:
                continue
            res = conn.execute(text(
                "update questions set difficulty=:d where question_text=:t and chapter_id in "
                "(select id from chapters where subject_id='ec77c1b9-6470-4b18-bcfe-8f1bb0d34631' and slug=:s)"),
                {"d": band, "t": r["question_text"], "s": r["chapter_slug"]})
            assert res.rowcount == 1, (r["chapter_slug"], r["question_text"][:60], res.rowcount)
            n += 1
        print("db difficulty updates:", n)
    for f in files:
        rows = json.loads(f.read_text(encoding="utf-8"))
        for r in rows:
            r["difficulty"] = assignment[r["question_text"]]
        f.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print("patched", f.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
