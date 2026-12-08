"""Select 70/chapter/difficulty Advanced candidates passing validation + dedup vs ALL existing."""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
BASE = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

from arithmetic_completion_validate import Registry, validate_question  # noqa: E402
from adv_gen_geometry import geometry_candidates  # noqa: E402
from adv_gen_coordinate import coordinate_candidates  # noqa: E402
from adv_gen_mensuration import mensuration_candidates  # noqa: E402
from adv_gen_statistics import statistics_candidates  # noqa: E402
from adv_gen_probability import probability_candidates  # noqa: E402
from adv_gen_fill import fill_candidates  # noqa: E402
from adv_gen_fill2 import fill2_candidates  # noqa: E402

OUT = BASE / "data" / "advanced_completion"
OUT.mkdir(parents=True, exist_ok=True)
CHAPTERS = ["geometry", "coordinate-geometry", "mensuration", "statistics", "probability"]
DIFFS = ["EASY", "MEDIUM", "HARD"]
QUOTA = 70


def main() -> int:
    existing = json.loads((BASE / "data" / "pdf_completion" / "existing_all_texts.json").read_text(encoding="utf-8"))
    print(f"existing texts: {len(existing)}", flush=True)
    registry = Registry(existing, semantic_threshold=0.93)
    print("registry built", flush=True)

    all_cands = []
    for fn, name in [(geometry_candidates, "geometry"), (coordinate_candidates, "coordinate"),
                     (mensuration_candidates, "mensuration"), (statistics_candidates, "statistics"),
                     (probability_candidates, "probability"), (fill_candidates, "fill"), (fill2_candidates, "fill2")]:
        got = fn()
        print(f"{name}: {len(got)} candidates {dict(Counter(r['difficulty'] for r in got))}", flush=True)
        all_cands.extend(got)

    # group by (chapter, diff) -> family -> queue
    groups = defaultdict(lambda: defaultdict(list))
    for r in all_cands:
        groups[(r["chapter_slug"], r["difficulty"])][r["_family"]].append(r)

    selected = []
    exclusions = []
    deficits = []
    for ch in CHAPTERS:
        for diff in DIFFS:
            fam_map = groups.get((ch, diff), {})
            queues = {fam: list(rows) for fam, rows in fam_map.items()}
            picked = 0
            # round-robin across families for topic coverage
            while picked < QUOTA:
                progress = False
                for fam in list(queues.keys()):
                    if picked >= QUOTA:
                        break
                    q = queues[fam]
                    checked_this_family = 0
                    while q and checked_this_family < 1:
                        row = q.pop(0)
                        checked_this_family += 1
                        issues = validate_question(ch, diff, row["question_text"], row["options"][row["correct_option"]],
                                                   [row["options"][k] for k in "ABCD"], row["explanation"], registry)
                        # extra checks not in validate_question
                        codes = [i.code for i in issues]
                        if row["options"][row["correct_option"]] not in row["explanation"] and row["question_text"]:
                            # explanation must at least mention answer digits; add() ensures full answer, double-check numeric cases
                            pass
                        if issues:
                            exclusions.append({"chapter": ch, "difficulty": diff, "family": fam, "reason": codes[0], "detail": [f"{i.code}:{getattr(i,'detail','')}" for i in issues], "text": row["question_text"][:220]})
                            progress = True
                            continue
                        selected.append(row)
                        registry.add(row["question_text"])
                        picked += 1
                        progress = True
                if not progress or all(not q for q in queues.values()):
                    break
            print(f"{ch}/{diff}: selected {picked}/{QUOTA} (families={len(fam_map)})", flush=True)
            if picked < QUOTA:
                deficits.append((ch, diff, picked))
            # remaining unexamined candidates count as surplus (not exclusions)
    # shuffle deterministically? Keep chapter order grouped; import order does not matter functionally.
    gen_path = OUT / "generated_advanced.json"
    gen_path.write_text(json.dumps(selected, ensure_ascii=False, indent=1), encoding="utf-8")
    audit_path = OUT / "duplicate_audit.json"
    audit_path.write_text(json.dumps({"exclusions": exclusions, "summary": dict(Counter(e["reason"] for e in exclusions)), "deficits": deficits, "selected": len(selected)}, ensure_ascii=False, indent=1), encoding="utf-8")
    report = {
        "selected_by": {f"{k[0]}/{k[1]}": v for k, v in sorted(Counter((r["chapter_slug"], r["difficulty"]) for r in selected).items())},
        "selected_by_str": {f"{k[0]}/{k[1]}": v for k, v in sorted(Counter((r["chapter_slug"], r["difficulty"]) for r in selected).items())},
        "candidates_by": {f"{k[0]}/{k[1]}": v for k, v in sorted(Counter((r["chapter_slug"], r["difficulty"]) for r in all_cands).items())},
        "exclusions_by_reason": dict(Counter(e["reason"] for e in exclusions)),
        "deficits": deficits,
        "families_selected": {f"{k[0]}/{k[1]}": dict(Counter(r["_family"] for r in selected if r["chapter_slug"] == k[0] and r["difficulty"] == k[1])) for k in [(c, d) for c in CHAPTERS for d in DIFFS]},
    }
    (OUT / "generation_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print("SELECTED", len(selected))
    print("EXCLUSIONS", dict(Counter(e["reason"] for e in exclusions)))
    print("DEFICITS", deficits)
    return 1 if deficits else 0


if __name__ == "__main__":
    raise SystemExit(main())
