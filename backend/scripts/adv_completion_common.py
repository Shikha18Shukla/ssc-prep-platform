"""Shared helpers for Advanced Maths completion generators (Chapters 1-5)."""
from __future__ import annotations

import math
import re
import random
from fractions import Fraction

NAMES = ["Aarav","Aditi","Akash","Ananya","Arjun","Asha","Bala","Bina","Chirag","Divya","Farhan","Gauri","Gopal","Hari","Heena","Imran","Ira","Jaya","Karan","Kavita","Kunal","Lakshmi","Madan","Meera","Naina","Nikhil","Nisha","Pari","Pooja","Priya","Rahul","Rani","Ravi","Rekha","Ritu","Rohan","Sahil","Sanvi","Seema","Shiv","Simran","Sneha","Sohan","Sunita","Tarun","Uma","Varun","Veena","Vikas","Yash","Zara","Kabir","Tara","Dev","Mala","Rhea","Yuvraj","Indu","Om","Tina"]
SRC = {
    "geometry": "Original: Advanced Batch Geometry pattern (PDF: GEOMETRY BEST QNS 2025 SINGH SIR) with recomputed answer.",
    "coordinate-geometry": "Original: Advanced Batch Coordinate pattern (PDF: COORDINATE GEOMETRY BEST QNS SSC 2024 SINGH SIR) with recomputed answer.",
    "mensuration": "Original: Advanced Batch Mensuration pattern (PDF: MENSURATION BEST QNS 2025 SINGH SIR) with recomputed answer.",
    "statistics": "Original: Advanced Batch Statistics pattern (YouTube: RBE Statistics RrXqnP9x1bo title/coverage) with recomputed answer.",
    "probability": "Original: Advanced Batch Probability pattern (PDF: RBE Probability BILINGUAL; SINGH Probability) with recomputed answer.",
    "number-system": "Original: Advanced Batch Number System pattern (PDF: Number System Class Questions Shubham Sir RBE) with recomputed answer.",
    "simplification": "Original: Advanced Batch Simplification pattern (YouTube: RBE Number System and Simplification OEafmTJ77vw title/coverage) with recomputed answer.",
    "hcf-and-lcm": "Original: Advanced Batch HCF & LCM pattern (PDF: HCF & LCM SSC Learning Point by Singh Sir) with recomputed answer.",
    "algebra": "Original: Advanced Batch Algebra pattern (PDF: ALGEBRA SSC CGL 2023 T-1 RBE compilation) with recomputed answer.",
    "quadratic-equations": "Original: Advanced Batch Quadratic pattern (YouTube: RBE Quadratic Equations WLHYWxa7zlM title/coverage) with recomputed answer.",
    "trigonometry": "Original: Advanced Batch Trigonometry pattern (PDF: Trigonometric Identities RBE; UPSC CDS 2025 Trig RBE) with recomputed answer.",
    "maximum-and-minimum-value": "Original: Advanced Batch Maximum & Minimum pattern (independent SSC-pattern research: AM-GM/completing square/fixed sum-product) with recomputed answer.",
    "height-and-distance": "Original: Advanced Batch Height & Distance pattern (PDF: Height and Distance SSC Learning Point by Singh Sir) with recomputed answer.",
}


def F(v):
    return Fraction(v)


def clean(fr, places=4) -> bool:
    fr = Fraction(fr)
    return (fr * (10 ** places)).denominator == 1


def fmt(fr) -> str:
    fr = Fraction(fr)
    if fr.denominator == 1:
        return str(fr.numerator)
    # exact decimal if terminating within 4 places
    scaled = fr * 10000
    if scaled.denominator == 1:
        s = f"{float(fr):.4f}".rstrip("0").rstrip(".")
        return s
    return f"{float(fr):.4f}".rstrip("0").rstrip(".")


def frac_str(fr) -> str:
    fr = Fraction(fr)
    if fr.denominator == 1:
        return str(fr.numerator)
    return f"{fr.numerator}/{fr.denominator}"


def simplify_sqrt(n: int):
    k, m = 1, n
    i = 2
    while i * i <= m:
        while m % (i * i) == 0:
            m //= i * i
            k *= i
        i += 1
    return k, m


def surd(coeff, radicand, unit="") -> str:
    coeff = Fraction(coeff)
    k, m = simplify_sqrt(int(radicand))
    coeff = coeff * k
    if m == 1:
        s = fmt(coeff)
    elif coeff == 1:
        s = f"√{m}"
    elif coeff.denominator == 1:
        s = f"{coeff.numerator}√{m}" if coeff.numerator != 1 else f"√{m}"
    elif coeff.numerator == 1:
        s = f"√{m}/{coeff.denominator}"
    else:
        s = f"{coeff.numerator}√{m}/{coeff.denominator}"
    return f"{s} {unit}".strip()


def sqrt_frac(fr):
    """Return (coeff, radicand) with sqrt(fr)=coeff*sqrt(radicand)."""
    fr = Fraction(fr)
    if fr < 0:
        raise ValueError("negative sqrt")
    num, den = fr.numerator, fr.denominator
    coeff = Fraction(1, den)
    radicand = num * den
    k, m = simplify_sqrt(radicand)
    return coeff * k, m


def ang(v, deg=True):
    return f"{fmt(Fraction(v))}°" if deg else fmt(Fraction(v))


def with_unit(v, unit=""):
    s = fmt(v) if isinstance(v, Fraction) else str(v)
    return f"{s} {unit}".strip() if unit else s


def _fallback_distractors(answer: str, rng: random.Random):
    m = re.search(r"-?\d[\d,]*(?:\.\d+)?", str(answer))
    out = []
    if m:
        val = float(m.group(0).replace(",", ""))
        for j, mult in enumerate((1.2, 0.8, 1.5, 0.5, 1.1, 0.9), start=1):
            cand_val = val * mult if val else j
            cand = str(answer)[: m.start()] + fmt(Fraction(cand_val).limit_denominator(1000)) + str(answer)[m.end():]
            if cand not in out and cand != answer:
                out.append(cand)
    return out


def add(cands, chapter, diff, text, answer, distractors, expl, family, params=None,
        expr=None, vars_=None, point_expr=None, audit_kind="expr", rng=None):
    rng = rng or random.Random(7)
    answer = str(answer)
    opts = []
    for o in [answer] + [str(d) for d in distractors]:
        if o and o not in opts:
            opts.append(o)
    j = 0
    fallbacks = _fallback_distractors(answer, rng)
    while len(opts) < 4 and j < len(fallbacks):
        if fallbacks[j] not in opts:
            opts.append(fallbacks[j])
        j += 1
    if len(opts) < 4 or answer not in opts:
        return None
    opts = opts[:4]
    shuffled = opts[:]
    rng.shuffle(shuffled)
    text = " ".join(str(text).strip().split())
    while text.endswith(":?"):
        text = text[:-2] + "?"
    while text.endswith(".?"):
        text = text[:-2] + "?"
    if not text.endswith("?"):
        text = text.rstrip(":.") + "?"
    expl = " ".join(str(expl).strip().split())
    if answer not in expl:
        expl = expl.rstrip(".") + f"; this gives {answer}."
    row = {
        "subject_slug": "maths",
        "subcategory_slug": "advanced-maths",
        "chapter_slug": chapter,
        "question_text": text,
        "options": {k: v for k, v in zip("ABCD", shuffled)},
        "correct_option": "ABCD"[shuffled.index(answer)],
        "explanation": expl,
        "difficulty": diff,
        "is_pyq": False,
        "source": SRC[chapter],
        "_family": family,
        "_params": params or {},
        "_expr": expr,
        "_vars": {k: (str(v) if isinstance(v, Fraction) else v) for k, v in (vars_ or {}).items()},
        "_point_expr": point_expr,
        "_audit_kind": audit_kind,
    }
    cands.append(row)
    return row


def num_options(value, unit="", offsets=(2, -2, 4), fmt_fn=None):
    """Distractor strings around numeric value (Fraction/int/float)."""
    out = []
    for off in offsets:
        v = value + off if not isinstance(value, Fraction) else value + Fraction(off)
        if v is None:
            continue
        try:
            if isinstance(v, Fraction):
                if not clean(v, 2):
                    continue
                s = fmt(v)
            else:
                s = fmt(Fraction(v).limit_denominator(1000))
        except Exception:
            continue
        cand = f"{s} {unit}".strip()
        if cand not in out:
            out.append(cand)
    return out


def frac_options(fr: Fraction, deltas=((1, 1), (-1, 1), (1, 2))):
    """Plausible nearby fractions for probability answers."""
    fr = Fraction(fr)
    out = []
    for dn, dd in deltas:
        cand = Fraction(fr.numerator + dn, fr.denominator + dd) if dd else fr + dn
        if 0 < cand < 1 and cand != fr:
            s = frac_str(cand)
            if s not in out:
                out.append(s)
    # generic fallbacks
    for cand in (Fraction(1, 2), Fraction(1, 3), Fraction(2, 3), Fraction(1, 4), Fraction(3, 4), Fraction(1, 6), Fraction(5, 6)):
        s = frac_str(cand)
        if cand != fr and s not in out:
            out.append(s)
        if len(out) >= 3:
            break
    return out[:3]


def _coord_fmt(v):
    fr = Fraction(v)
    if fr.denominator == 1:
        return str(fr.numerator)
    if (fr * 100).denominator == 1:
        return fmt(fr)
    return frac_str(fr)


def pt(x, y):
    return f"({_coord_fmt(x)}, {_coord_fmt(y)})"


def triples(limit=60):
    out = []
    for a in range(3, limit):
        for b in range(a + 1, limit):
            c2 = a * a + b * b
            c = int(math.isqrt(c2))
            if c * c == c2:
                g = math.gcd(math.gcd(a, b), c)
                out.append((a, b, c))
    return out
