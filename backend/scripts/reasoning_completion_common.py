"""Shared helpers for SSC Reasoning completion generators.

New rows are original SSC-style practice (is_pyq=False). The `section` value is
a deterministic placeholder here; the central assembly step reassigns sections
for existing+new rows by difficulty rank (10/20/30/40) before import.
"""
from __future__ import annotations

import random

# Existing ACTIVE counts by difficulty after audit (13 misplaced Banking-style
# Mathematical Operations rows excluded; Coding-Decoding includes its 4
# PYQ-labelled rows). New quotas bring every chapter to E20/M40/H30/A10 = 100.
EXISTING_DIFF = {
    "coding-decoding": {"EASY": 17, "MEDIUM": 24, "HARD": 17, "ADVANCED": 0},
    "alphanumerical-test": {"EASY": 10, "MEDIUM": 12, "HARD": 8, "ADVANCED": 0},
    "analogy": {"EASY": 10, "MEDIUM": 12, "HARD": 8, "ADVANCED": 0},
    "classification": {"EASY": 10, "MEDIUM": 12, "HARD": 8, "ADVANCED": 0},
    "mathematical-operations": {"EASY": 10, "MEDIUM": 12, "HARD": 8, "ADVANCED": 0},
    "series": {"EASY": 10, "MEDIUM": 12, "HARD": 10, "ADVANCED": 0},
    "syllogism": {"EASY": 10, "MEDIUM": 10, "HARD": 10, "ADVANCED": 0},
    "dice": {"EASY": 10, "MEDIUM": 10, "HARD": 10, "ADVANCED": 0},
    "sitting-arrangement": {"EASY": 10, "MEDIUM": 10, "HARD": 10, "ADVANCED": 0},
    "puzzle": {"EASY": 10, "MEDIUM": 10, "HARD": 10, "ADVANCED": 0},
    "venn-diagram": {"EASY": 10, "MEDIUM": 10, "HARD": 10, "ADVANCED": 0},
    "direction-and-distance": {"EASY": 12, "MEDIUM": 14, "HARD": 11, "ADVANCED": 0},
    "ranking-and-order": {"EASY": 10, "MEDIUM": 10, "HARD": 10, "ADVANCED": 0},
    "blood-relation": {"EASY": 10, "MEDIUM": 12, "HARD": 8, "ADVANCED": 0},
    "word-building": {"EASY": 10, "MEDIUM": 10, "HARD": 10, "ADVANCED": 0},
    "inequality": {"EASY": 10, "MEDIUM": 10, "HARD": 10, "ADVANCED": 0},
    "non-verbal-reasoning": {"EASY": 11, "MEDIUM": 11, "HARD": 11, "ADVANCED": 0},
    "statement-based-questions": {"EASY": 11, "MEDIUM": 11, "HARD": 10, "ADVANCED": 0},
    "insert-the-missing-number": {"EASY": 10, "MEDIUM": 10, "HARD": 10, "ADVANCED": 0},
    "decision-making": {"EASY": 11, "MEDIUM": 12, "HARD": 11, "ADVANCED": 0},
    "calendar-recorded": {"EASY": 10, "MEDIUM": 10, "HARD": 10, "ADVANCED": 0},
    "clock-recorded": {"EASY": 11, "MEDIUM": 11, "HARD": 11, "ADVANCED": 0},
}
TARGET_DIFF = {"EASY": 20, "MEDIUM": 40, "HARD": 30, "ADVANCED": 10}
NEW_QUOTAS = {
    slug: {d: TARGET_DIFF[d] - EXISTING_DIFF[slug][d] for d in TARGET_DIFF}
    for slug in EXISTING_DIFF
}
DIFF_RANK = {"EASY": 0, "MEDIUM": 1, "HARD": 2, "ADVANCED": 3}
SOURCE_ORIGINAL = "Original SSC-style practice question"


def section_name(slug: str, part: int) -> str:
    return f"ssc_reasoning_{slug.replace('-', '_')}_part_{part}"


def add_reason(cands, slug, difficulty, text, answer, distractors, expl, family, params=None, rng=None, score=0):
    rng = rng or random.Random(11)
    answer = str(answer)
    opts = []
    for o in [answer] + [str(d) for d in distractors]:
        o = " ".join(str(o).split())
        if o and o not in opts:
            opts.append(o)
    if len(opts) < 4 or answer not in opts:
        return None
    opts = opts[:4]
    shuffled = opts[:]
    rng.shuffle(shuffled)
    text = " ".join(str(text).strip().split())
    if not text.endswith("?"):
        text = text.rstrip(":.") + "?"
    expl = " ".join(str(expl).strip().split())
    if answer not in expl:
        expl = expl.rstrip(".") + f"; this gives {answer}."
    row = {
        "exam_slug": "ssc",
        "subject_slug": "reasoning",
        "subcategory_slug": "",
        "chapter_slug": slug,
        "question_text": text,
        "options": {k: v for k, v in zip("ABCD", shuffled)},
        "correct_option": "ABCD"[shuffled.index(answer)],
        "explanation": expl,
        "difficulty": difficulty,
        "is_pyq": False,
        "source": SOURCE_ORIGINAL,
        "section": section_name(slug, 1),  # placeholder; assembly reassigns
        "_family": family,
        "_params": params or {},
        "_audit_kind": "reasoning",
        "_score": score,
    }
    cands.append(row)
    return row


def pick3(rng, seq, exclude=()):
    seq = [s for s in seq if s not in exclude]
    rng.shuffle(seq)
    return seq[:3]
