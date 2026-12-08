"""Build the PDF-evidenced completion batch for Percentage, P&L and Discount."""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from arithmetic_completion_adapted import adapted_questions
from arithmetic_completion_discount import discount_families
from arithmetic_completion_percentage import Builder, OUT, percentage_families
from arithmetic_completion_profit_loss import profit_loss_families
from arithmetic_completion_scenarios import (
    discount_scenarios,
    percentage_scenarios,
    profit_loss_scenarios,
)
from arithmetic_completion_validate import Registry, validate_question

CHAPTERS = ("percentage", "profit-and-loss", "discount")
FAMILIES = {
    "percentage": percentage_families() + percentage_scenarios(),
    "profit-and-loss": profit_loss_families() + profit_loss_scenarios(),
    "discount": discount_families() + discount_scenarios(),
}

SOURCE = {
    "percentage": (
        "Original: percentage patterns from Top 60 QNS 2025 (pp. 2-12) and "
        "Best QNS 2024 (pp. 1-5); answer recomputed independently."
    ),
    "profit-and-loss": (
        "Original: profit/loss patterns from P&L sheets 1-2, Top 60 QNS 2025 "
        "(pp. 2-12) and Best QNS 2024 (pp. 3-9); answer recomputed independently."
    ),
    "discount": (
        "Original: discount patterns from Discount Sheet 1, Top 60 QNS 2025 "
        "(pp. 2-12) and Best QNS 2024 (pp. 7-12); answer recomputed independently."
    ),
}


def load_existing() -> list[dict]:
    path = OUT / "existing_arithmetic_texts.json"
    return json.loads(path.read_text(encoding="utf-8"))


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
    parser.add_argument("--target", type=int, default=70,
                        help="new questions per difficulty per chapter (default 70 for 30 existing + 70 = 100)")
    parser.add_argument("--contexts", type=int, default=24)
    parser.add_argument("--seeds", type=int, default=12)
    parser.add_argument("--threshold", type=float, default=0.93)
    parser.add_argument("--output", default=str(OUT / "generated_batch.json"))
    args = parser.parse_args()

    existing = load_existing()
    registry = Registry(existing, semantic_threshold=args.threshold)
    adapted = adapted_questions()

    accepted: list[dict] = []
    rejected_adapted: list[dict] = []
    counts = Counter()
    for record in adapted:
        chapter = record["chapter_slug"]
        difficulty = record["difficulty"]
        options = [record["options"][key] for key in "ABCD"]
        issues = validate_question(chapter, difficulty, record["question_text"],
                                   options[ord(record["correct_option"]) - 65],
                                   options, record["explanation"], registry)
        if issues:
            rejected_adapted.append({
                "chapter": chapter,
                "difficulty": difficulty,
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
        builder = Builder(chapter)
        builder.seen = shared_seen
        families = FAMILIES[chapter]
        for difficulty in ("EASY", "MEDIUM", "HARD"):
            start = counts[(chapter, difficulty)]
            need = args.target - start
            if need <= 0:
                continue
            used_signatures: set[str] = set()
            for context in range(args.contexts):
                if counts[(chapter, difficulty)] >= args.target:
                    break
                for mode in range(3):
                    if counts[(chapter, difficulty)] >= args.target:
                        break
                    for fi, family in enumerate(families):
                        if counts[(chapter, difficulty)] >= args.target:
                            break
                        signature = f"{chapter}|{fi}|{mode}|{context}"
                        if signature in used_signatures:
                            continue
                        for seed in range(args.seeds):
                            rng = random.Random(f"{signature}|{seed}")
                            try:
                                built = family(builder, difficulty, mode, context, rng)
                            except Exception as exc:  # recipe bug: record and move on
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
            if counts[(chapter, difficulty)] < args.target:
                shortfalls[f"{chapter}/{difficulty}"] = args.target - counts[(chapter, difficulty)]

    # Deterministic order and final global reconciliation.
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
    (OUT / "generation_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2),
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
