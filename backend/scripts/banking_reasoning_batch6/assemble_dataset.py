# -*- coding: utf-8 -*-
"""Assemble Batch 6 final dataset from preserved Clerk rows + verified generated rows."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import sys
import unicodedata
from collections import defaultdict

BASE = pathlib.Path(__file__).resolve().parents[2] / "data" / "imports" / "reasoning" / "batch6"
BEFORE = BASE / "before_snapshot.json"
OUT = BASE / "final_dataset.json"

CHAPTERS = [
    (28, "order-and-ranking-mains", "Order and Ranking (Mains)"),
    (29, "alphabets-mains", "Alphabets (Mains)"),
    (30, "blood-relations-mains", "Blood Relations (Mains)"),
    (31, "analytical-reasoning-mains", "Analytical Reasoning (Mains)"),
]
EXAMS = ("banking-clerk", "banking-po")
EXPECTED_NEW = {"banking-clerk": 60, "banking-po": 100}
TARGET = 100
GENERATED_FILES = {number: BASE / f"generated_ch{number}.json" for number, _, _ in CHAPTERS}


def norm(value: str) -> str:
    value = unicodedata.normalize("NFKC", value or "").casefold()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", value).split())


def masked(value: str) -> str:
    return re.sub(r"\d+", "#", norm(value))


def ask(value: str) -> str:
    lines = [line.strip() for line in (value or "").splitlines() if line.strip()]
    return norm(lines[-1]) if lines else norm(value)


def toks(value: str) -> set[str]:
    return set(norm(value).split())


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a or b else 0.0


def main() -> None:
    selected = None
    if "--chapters" in sys.argv:
        index = sys.argv.index("--chapters")
        selected = {
            int(part)
            for part in sys.argv[index + 1].split(",")
            if part.strip()
        }
        unknown = selected - {number for number, _, _ in CHAPTERS}
        if unknown:
            raise SystemExit(f"unknown chapter numbers: {sorted(unknown)}")
    active_chapters = [
        item for item in CHAPTERS if selected is None or item[0] in selected
    ]

    before = json.loads(BEFORE.read_text(encoding="utf-8"))
    existing_by_key = {
        (c["exam_slug"], c["slug"]): c for c in before["chapters"]
    }

    generated_by_key: dict[tuple[int, str], list[dict]] = {}
    for chapter_no, slug, _ in active_chapters:
        path = GENERATED_FILES[chapter_no]
        if not path.exists():
            raise SystemExit(f"MISSING generated file: {path}")
        data = json.loads(path.read_text(encoding="utf-8"))
        rows = data.get("questions", [])
        if not rows:
            raise SystemExit(f"EMPTY generated file: {path}")
        generated_by_key[(chapter_no, slug)] = rows

    chapters = []
    all_ids: set[str] = set()
    exact_map: dict[str, str] = {}
    mask_map: dict[str, list[dict]] = {}
    preserved_masked_duplicates: list[dict] = []
    for chapter_no, slug, name in active_chapters:
        for exam in EXAMS:
            chapter_id = before["chapter_ids"][f"{exam}/{slug}"]
            existing_chapter = existing_by_key[(exam, slug)]
            preserved = []
            for q in existing_chapter["questions"]:
                if not q["is_active"]:
                    continue
                options = {
                    o["key"]: o["text"]
                    for o in sorted(q["options"], key=lambda item: item["key"])
                }
                correct = [o["key"] for o in q["options"] if o["correct"]]
                if len(correct) != 1 or set(options) not in (
                    {"A", "B", "C", "D"}, {"A", "B", "C", "D", "E"}
                ):
                    raise SystemExit(f"INVALID existing options {q['id']}")
                explanation = q["explanation"] or ""
                if not explanation.strip():
                    raise SystemExit(f"EMPTY explanation remains {q['id']}")
                preserved.append(
                    {
                        "id": q["id"],
                        "source_id": f"existing:{q['id']}",
                        "chapter_slug": slug,
                        "exam_slug": exam,
                        "question_text": q["question_text"],
                        "options": options,
                        "correct_option": correct[0],
                        "explanation": explanation,
                        "difficulty": q["difficulty"],
                        "source": q["source"] or "Existing verified Banking Reasoning question",
                        "source_file": "",
                        "pdf_page": None,
                        "question_number": None,
                        "origin": "existing-clerk",
                        "is_existing_clerk": True,
                        "source_meta": {
                            "preserved": True,
                            "logical_family": "preserved-existing-clerk",
                            "structure_key": f"existing:{q['id']}",
                        },
                        "verification": {
                            "status": "verified",
                            "method": "preserved from verified local database; options and answer key rechecked",
                        },
                    }
                )

            new_rows = [
                row for row in generated_by_key[(chapter_no, slug)]
                if row["exam_slug"] == exam
            ]
            expected_new = EXPECTED_NEW[exam]
            if len(new_rows) != expected_new:
                raise SystemExit(
                    f"GENERATED count mismatch {exam}/{slug}: {len(new_rows)} != {expected_new}"
                )
            if exam == "banking-po" and preserved:
                raise SystemExit(f"unexpected preserved PO rows for {slug}")

            all_rows = preserved + new_rows
            if len(all_rows) != TARGET:
                raise SystemExit(f"TOTAL mismatch {exam}/{slug}: {len(all_rows)} != {TARGET}")
            part_sizes = [15, 25, 25, len(all_rows) - 65]
            sectioned = []
            cursor = 0
            for part, size in enumerate(part_sizes, 1):
                section = (
                    f"{exam.replace('-', '_')}_reasoning_"
                    f"{slug.replace('-', '_')}_part_{part}"
                )
                for row in all_rows[cursor:cursor + size]:
                    row = dict(row)
                    row["section"] = section
                    row["part"] = part
                    row["chapter_slug"] = slug
                    row["exam_slug"] = exam
                    qid = row["id"]
                    if qid in all_ids:
                        raise SystemExit(f"duplicate ID {qid}")
                    all_ids.add(qid)
                    text_key = norm(row["question_text"])
                    if text_key in exact_map:
                        raise SystemExit(
                            f"exact duplicate text {qid} collides with {exact_map[text_key]}"
                        )
                    exact_map[text_key] = qid
                    mask_key = masked(row["question_text"])
                    ask_key = toks(ask(row["question_text"]))
                    for other in mask_map.get(mask_key, []):
                        if (
                            other["origin"] == "existing-clerk"
                            and row.get("origin") == "existing-clerk"
                        ):
                            # Pre-existing valid Clerk rows are preserved verbatim.
                            # Record the pair but do not reject it; generated rows
                            # and cross-source comparisons remain strictly checked.
                            preserved_masked_duplicates.append(
                                {"id": qid, "pre_existing_id": other["id"]}
                            )
                            continue
                        raise SystemExit(
                            f"number-masked duplicate text {qid} collides with {other['id']}"
                        )
                    mask_map.setdefault(mask_key, []).append(
                        {"id": qid, "ask": ask_key, "origin": row.get("origin")}
                    )
                    sectioned.append(row)
                cursor += size

            chapters.append(
                {
                    "exam_slug": exam,
                    "chapter_id": chapter_id,
                    "slug": slug,
                    "chapter_key": slug.replace("-", "_"),
                    "section_prefix": (
                        f"{exam.replace('-', '_')}_reasoning_"
                        f"{slug.replace('-', '_')}"
                    ),
                    "total": len(all_rows),
                    "before_active": len(preserved),
                    "questions": sectioned,
                    "part_sizes": part_sizes,
                    "chapter_no": chapter_no,
                    "name": name,
                }
            )

    dataset = {
        "snapshot": str(BEFORE),
        "chapter_keys": {slug: slug.replace("-", "_") for _, slug, _ in active_chapters},
        "exams": list(EXAMS),
        "chapters": chapters,
    }
    OUT.write_text(json.dumps(dataset, ensure_ascii=False, indent=2), encoding="utf-8")
    exemption_path = BASE / "preserved_duplicate_exemptions.json"
    exemption_path.write_text(
        json.dumps(
            {
                "policy": "Only pre-existing active Clerk rows are exempt from number-masked duplicate rejection so they can be preserved verbatim.",
                "count": len(preserved_masked_duplicates),
                "pairs": preserved_masked_duplicates,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print("PRESERVED EXEMPTIONS", len(preserved_masked_duplicates), exemption_path)
    print("DATASET", OUT, OUT.stat().st_size)
    print("CHAPTERS", len(chapters), "QUESTIONS", len(all_ids))
    print("SHA256", hashlib.sha256(OUT.read_bytes()).hexdigest())
    for chapter in chapters:
        print(
            "CHAPTER", chapter["exam_slug"], chapter["chapter_no"], chapter["slug"],
            "total", chapter["total"], "preserved", chapter["before_active"],
            "parts", chapter["part_sizes"],
        )


if __name__ == "__main__":
    main()
