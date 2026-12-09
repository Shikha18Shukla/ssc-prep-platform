"""Shared helpers for SSC English question generators (Chapters 11-13 task, English units)."""
from __future__ import annotations
import random
from adv_completion_common import NAMES

SECTION_DIFF = {1: "EASY", 2: "MEDIUM", 3: "HARD"}
SECTION_COUNT = {1: 20, 2: 30, 3: 40}

def section_name(slug: str, part: int) -> str:
    return f"ssc_english_{slug.replace('-', '_')}_part_{part}"

def add_eng(cands, slug, part, text, answer, distractors, expl, family, params=None, rng=None):
    rng = rng or random.Random(7)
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
        "subject_slug": "english",
        "subcategory_slug": "",
        "chapter_slug": slug,
        "question_text": text,
        "options": {k: v for k, v in zip("ABCD", shuffled)},
        "correct_option": "ABCD"[shuffled.index(answer)],
        "explanation": expl,
        "difficulty": SECTION_DIFF[part],
        "is_pyq": False,
        "source": f"Original: SSC English unit practice ({slug.replace('-', ' ').title()}) with independently audited answer.",
        "section": section_name(slug, part),
        "_family": family,
        "_params": params or {},
        "_audit_kind": "eng",
        "_part": part,
    }
    cands.append(row)
    return row

def pick3(rng, seq, exclude=()):
    seq = [s for s in seq if s not in exclude]
    rng.shuffle(seq)
    return seq[:3]
