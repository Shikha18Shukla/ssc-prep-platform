"""Generate the Batch 2 Arithmetic Maths completion batch (Simple Interest, Compound Interest,
Ratio & Proportion, Partnership, Average) from pattern-derived originals and adapted sources."""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from arithmetic_completion_batch2_adapted import adapted_questions  # noqa: E402
from arithmetic_completion_validate import Registry, validate_question  # noqa: E402
from arithmetic_completion_simple_interest import families as si_families  # noqa: E402
from arithmetic_completion_compound_interest import families as ci_families  # noqa: E402
from arithmetic_completion_ratio_proportion import families as ratio_families  # noqa: E402
from arithmetic_completion_partnership import families as part_families  # noqa: E402
from arithmetic_completion_average import families as avg_families  # noqa: E402

BASE = SCRIPTS.parent
OUT = BASE / "data" / "pdf_completion"

CHAPTERS = [
    "simple-interest",
    "compound-interest",
    "ratio-and-proportion",
    "partnership",
    "average",
]

FAMILIES = {
    "simple-interest": si_families,
    "compound-interest": ci_families,
    "ratio-and-proportion": ratio_families,
    "partnership": part_families,
    "average": avg_families,
}

SOURCE = {
    "simple-interest": (
        "Original: simple interest patterns from SI and CI CGL 2023, Best QNS 2025 and "
        "Compound & Simple Interest 2025; answer recomputed independently."
    ),
    "compound-interest": (
        "Original: compound interest patterns from CI learning point, CI Qns till 2023 and "
        "Compound & Simple Interest 2025; answer recomputed independently."
    ),
    "ratio-and-proportion": (
        "Original: ratio and proportion patterns from Top 20 PYQ 2025, Qns till 2023 and CGL 2023; "
        "answer recomputed independently."
    ),
    "partnership": (
        "Original: partnership patterns from Best Qns, Shbuham Jain type-wise Qns and PYQ solutions; "
        "answer recomputed independently."
    ),
    "average": (
        "Original: average patterns from Best Qns 2024 and Top 25 PYQ 2025; answer recomputed independently."
    ),
}


def load_existing() -> list[dict]:
    return json.loads((OUT / "existing_arithmetic_texts.json").read_text(encoding="utf-8"))


def to_record(chapter: str, difficulty: str, built, source: str) -> dict:
    correct = "ABCD"[built.options.index(built.answer)]
    return {
        "subject_slug": "maths",
        "subcategory_slug": "arithmetic-maths",
        "chapter_slug": chapter,
        "question_text": built.text,
        "options": {key: value for key, value in zip("ABCD", built.options)},
        "correct_option": correct,
        "explanation": built.explanation,
        "difficulty": difficulty,
        "is_pyq": False,
        "source": source,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=70, help="new questions per difficulty per chapter")
    parser.add_argument("--contexts", type=int, default=24)
    parser.add_argument("--seeds", type=int, default=12)
    parser.add_argument("--threshold", type=float, default=0.93)
    parser.add_argument("--seed-offset", type=int, default=0)
    parser.add_argument("--output", default=str(OUT / "generated_batch2.json"))
    args = parser.parse_args()

    existing = load_existing()
    registry = Registry(existing, semantic_threshold=args.threshold)
    adapted = adapted_questions()

    accepted: list[dict] = []
    rejected_adapted: list[dict] = []
    counts: Counter = Counter()
    for record in adapted:
        chapter = record["chapter_slug"]
        difficulty = record["difficulty"]
        options = [record["options"][key] for key in "ABCD"]
        issues = validate_question(chapter, difficulty, record["question_text"],
                                   options[ord(record["correct_option"]) - 65],
                                   options, record["explanation"], registry)
        if issues:
            rejected_adapted.append({
                "chapter": chapter, "difficulty": difficulty,
                "question": record["question_text"],
                "issues": [(issue.code, issue.detail) for issue in issues],
            })
            continue
        registry.add(record["question_text"])
        accepted.append(record)
        counts[(chapter, difficulty)] += 1

    shared_seen: set[str] = set()
    rejected_generated: list[dict] = []
    rejection_counts: Counter = Counter()
    rejection_samples: dict[str, list[dict]] = defaultdict(list)
    shortfalls: dict[str, int] = {}

    for chapter in CHAPTERS:
        from arithmetic_completion_percentage import Builder as _Builder
        builder = _Builder(chapter)
        builder.seen = shared_seen
        families = FAMILIES[chapter]()
        for difficulty in ("EASY", "MEDIUM", "HARD"):
            start = counts[(chapter, difficulty)]
            need = 100 - start
            if need <= 0:
                continue
            used_signatures: set[str] = set()
            for context in range(args.contexts):
                if counts[(chapter, difficulty)] >= 100:
                    break
                for mode in range(3):
                    if counts[(chapter, difficulty)] >= 100:
                        break
                    for fi, family in enumerate(families):
                        if counts[(chapter, difficulty)] >= 100:
                            break
                        signature = f"{chapter}|{fi}|{mode}|{context}"
                        if signature in used_signatures:
                            continue
                        for seed in range(args.seeds):
                            rng = random.Random(f"{signature}|{seed}|{args.seed_offset}")
                            try:
                                built = family(builder, difficulty, mode, context, rng)
                            except Exception as exc:
                                item = {
                                    "chapter": chapter, "difficulty": difficulty,
                                    "family": fi, "mode": mode, "context": context,
                                    "seed": seed, "issues": [("exception", f"{type(exc).__name__}: {exc}")],
                                }
                                rejected_generated.append(item)
                                key = f"{chapter}/{difficulty}/exception"
                                rejection_counts[key] += 1
                                if len(rejection_samples[key]) < 3:
                                    rejection_samples[key].append(item)
                                break
                            if built is None:
                                continue
                            issues = validate_question(chapter, difficulty, built.text,
                                                       built.answer, built.options,
                                                       built.explanation, registry)
                            if issues:
                                item = {
                                    "chapter": chapter, "difficulty": difficulty,
                                    "family": fi, "mode": mode, "context": context,
                                    "seed": seed,
                                    "question": built.text,
                                    "issues": [(issue.code, issue.detail) for issue in issues],
                                }
                                rejected_generated.append(item)
                                for issue in issues:
                                    key = f"{chapter}/{difficulty}/{issue.code}"
                                    rejection_counts[key] += 1
                                    if len(rejection_samples[key]) < 3:
                                        rejection_samples[key].append(item)
                                continue
                            registry.add(built.text)
                            accepted.append(to_record(chapter, difficulty, built,
                                                      SOURCE[chapter] + f" Pattern family: {built.family}."))
                            counts[(chapter, difficulty)] += 1
                            used_signatures.add(signature)
                            break
            if counts[(chapter, difficulty)] < 100:
                shortfalls[f"{chapter}/{difficulty}"] = 100 - counts[(chapter, difficulty)]

    accepted.sort(key=lambda r: (CHAPTERS.index(r["chapter_slug"]),
                                 ("EASY", "MEDIUM", "HARD").index(r["difficulty"]),
                                 r["question_text"]))
    output = Path(args.output)
    output.write_text(json.dumps(accepted, ensure_ascii=False, indent=2), encoding="utf-8")
    report = {
        "requested_per_difficulty": args.target,
        "total": len(accepted),
        "counts": {f"{chapter}/{difficulty}": counts[(chapter, difficulty)]
                   for chapter in CHAPTERS for difficulty in ("EASY", "MEDIUM", "HARD")},
        "adapted_accepted": sum(1 for r in accepted if r["source"].startswith("Adapted")),
        "adapted_rejected": rejected_adapted,
        "generated_rejected_count": len(rejected_generated),
        "generated_rejected_sample": rejected_generated[:40],
        "rejection_counts": dict(rejection_counts),
        "rejection_samples": rejection_samples,
        "shortfalls": shortfalls,
    }
    (OUT / "generation_report_batch2.json").write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                                        encoding="utf-8")
    print(json.dumps(report["counts"], indent=2))
    print("total", len(accepted), "adapted", report["adapted_accepted"],
          "rejected-generated", len(rejected_generated), "shortfalls", shortfalls)
    if rejected_adapted:
        print("ADAPTED REJECTIONS")
        for item in rejected_adapted:
            print(item["chapter"], item["difficulty"], item["issues"], item["question"][:100])
    if rejected_generated:
        reasons = Counter(issue[0] for item in rejected_generated for issue in item["issues"])
        print("generated rejection reasons", reasons)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
