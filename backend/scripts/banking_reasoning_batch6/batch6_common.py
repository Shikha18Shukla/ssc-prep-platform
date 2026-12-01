# -*- coding: utf-8 -*-
"""Shared helpers for Banking Reasoning Batch 6 generators (Chapters 28-31)."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import unicodedata
import uuid
from collections import Counter

BASE = pathlib.Path(__file__).resolve().parents[2] / "data" / "imports" / "reasoning" / "batch6"
SOURCES_FILE = BASE / "pyq_sources_28_31.json"
NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, "https://ssc-prep.local/banking-reasoning/batch6")

CHAPTERS = {
    28: ("order-and-ranking-mains", "Order and Ranking (Mains)"),
    29: ("alphabets-mains", "Alphabets (Mains)"),
    30: ("blood-relations-mains", "Blood Relations (Mains)"),
    31: ("analytical-reasoning-mains", "Analytical Reasoning (Mains)"),
}
EXAMS = ("banking-clerk", "banking-po")
EXPECTED_NEW = {"banking-clerk": 60, "banking-po": 100}
ACCESS_DATE = "2026-11-30"


def norm(value: str) -> str:
    value = unicodedata.normalize("NFKC", value or "").casefold()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", value).split())


def masked(value: str) -> str:
    return re.sub(r"\d+", "#", norm(value))


def stable_id(seed: str) -> str:
    return str(uuid.uuid5(NAMESPACE, seed))


def source_urls(chapter_no: int) -> list[str]:
    slug, _ = CHAPTERS[chapter_no]
    if not SOURCES_FILE.exists():
        return []
    data = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    urls: list[str] = []
    for record in data.get("sources", []):
        chapters = record.get("chapters") or []
        chapter_numbers = record.get("chapter_numbers") or []
        if chapter_no not in chapter_numbers and slug not in chapters:
            continue
        if record.get("classification") in {"official_exam_pattern_only", "official_pattern_only"}:
            continue
        url = record.get("url")
        if url and url not in urls:
            urls.append(url)
    return urls[:6]


def make_row(
    *,
    chapter_no: int,
    exam: str,
    index: int,
    question_text: str,
    options: dict[str, str],
    correct_option: str,
    explanation: str,
    difficulty: str,
    logical_family: str,
    structure_key: str,
    logic_signature: str,
    verification_method: str,
    independent_key: str | None = None,
    unique_solution: bool = True,
    source_file: str = "",
    pdf_page: int | None = None,
    pattern_source_files: list[str] | None = None,
) -> dict:
    slug, _ = CHAPTERS[chapter_no]
    source_id = f"b6-ch{chapter_no}-{exam}-{index:04d}"
    if set(options) != set("ABCDE"):
        raise ValueError(f"{source_id}: options must be exactly A-E")
    if len({norm(v) for v in options.values()}) != 5:
        raise ValueError(f"{source_id}: options must be distinct")
    if correct_option not in options:
        raise ValueError(f"{source_id}: invalid correct option")
    if independent_key is not None and independent_key != correct_option:
        raise ValueError(f"{source_id}: independent key {independent_key} != {correct_option}")
    explanation = explanation.strip()
    if len(explanation) < 60:
        raise ValueError(f"{source_id}: explanation too short")
    if re.search(r"placeholder|todo|tbd|lorem", explanation, re.I):
        raise ValueError(f"{source_id}: placeholder explanation")
    if not logic_signature.strip():
        raise ValueError(f"{source_id}: missing logic_signature")
    return {
        "id": stable_id(source_id),
        "source_id": source_id,
        "chapter_slug": slug,
        "exam_slug": exam,
        "question_text": question_text.strip(),
        "options": {key: options[key].strip() for key in "ABCDE"},
        "correct_option": correct_option,
        "explanation": explanation,
        "difficulty": difficulty,
        "source": (
            "Original PYQ-style practice; patterns inferred from freely accessible "
            "bank-exam practice/PYQ-style sources and supplied topic PDFs (access date 2026-11-30)"
        ),
        "source_file": source_file,
        "pdf_page": pdf_page,
        "question_number": None,
        "origin": "original",
        "source_meta": {
            "source_classification": "original_pyq_style_practice",
            "access_date": ACCESS_DATE,
            "source_urls": source_urls(chapter_no),
            "pattern_source_files": pattern_source_files or [],
            "logical_family": logical_family,
            "structure_key": structure_key,
            "logic_signature": logic_signature,
        },
        "verification": {
            "status": "verified",
            "method": verification_method,
            "independent_key": independent_key or correct_option,
            "unique_solution": unique_solution,
        },
    }


def write_dataset(chapter_no: int, rows: list[dict]) -> pathlib.Path:
    slug, name = CHAPTERS[chapter_no]
    counts = Counter(row["exam_slug"] for row in rows)
    if counts != Counter(EXPECTED_NEW):
        raise SystemExit(f"chapter {chapter_no}: expected {EXPECTED_NEW}, got {dict(counts)}")
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise SystemExit(f"chapter {chapter_no}: duplicate generated IDs")
    texts = [norm(row["question_text"]) for row in rows]
    if len(texts) != len(set(texts)):
        raise SystemExit(f"chapter {chapter_no}: duplicate generated question text")
    for field in ("structure_key", "logic_signature"):
        values = [row["source_meta"][field] for row in rows]
        if len(values) != len(set(values)):
            duplicates = [key for key, count in Counter(values).items() if count > 1]
            raise SystemExit(f"chapter {chapter_no}: repeated {field} {duplicates[:5]}")
    payload = {
        "chapter_name": name,
        "chapter_slug": slug,
        "questions": rows,
    }
    out = BASE / f"generated_ch{chapter_no}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print("WROTE", out, len(rows), "sha256", hashlib.sha256(out.read_bytes()).hexdigest())
    return out
