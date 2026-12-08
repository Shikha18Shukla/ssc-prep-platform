"""Batch 3 generator: original Age / Mixture / Alligation / Time&Work / Pipe / Speed questions.

Every candidate carries an exact Fraction-computed answer; non-terminating values are
filtered out in the recipe loops. Candidates are then validated against the full existing
Arithmetic bank (exact + numeric-skeleton + semantic) before acceptance.
"""
from __future__ import annotations
import json, random, sys
from collections import Counter
from fractions import Fraction
from math import gcd
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from arithmetic_completion_validate import Registry, validate_question  # noqa: E402

BASE = SCRIPTS.parent
OUT = BASE / "data" / "pdf_completion"
CHAPTERS = ["age", "mixture", "alligation", "time-and-work", "pipe-and-cistern", "speed-time-and-distance"]
DIFFS = ["EASY", "MEDIUM", "HARD"]
TARGETS = {("age", d): 70 for d in DIFFS}
TARGETS.update({("mixture", d): 20 for d in DIFFS})
TARGETS.update({("alligation", d): 20 for d in DIFFS})
for _ch in ("time-and-work", "pipe-and-cistern", "speed-time-and-distance"):
    TARGETS.update({(_ch, d): 70 for d in DIFFS})
SRC = {
    "age": "Original: Batch 3 Age pattern (PDF/YouTube: Age best questions, Singh Sir) with recomputed answer.",
    "mixture": "Original: Batch 3 Mixture pattern (PDF: Mixture & Alligation sheets, Singh Sir/RBE) with recomputed answer.",
    "alligation": "Original: Batch 3 Alligation pattern (PDF: Mixture & Alligation sheets, Singh Sir/RBE) with recomputed answer.",
    "time-and-work": "Original: Batch 3 Time & Work pattern (PDF: Time & Work sheets, Singh Sir/RBE) with recomputed answer.",
    "pipe-and-cistern": "Original: Batch 3 Pipe & Cistern pattern (PDF/YouTube Pinnacle series) with recomputed answer.",
    "speed-time-and-distance": "Original: Batch 3 Speed/Time/Distance pattern (PDF/YouTube: RBE CGL 2023 TSD) with recomputed answer.",
}

first_m = ["Aarav","Aditi","Akash","Ananya","Arjun","Asha","Bala","Bina","Chirag","Divya","Farhan","Gauri","Gopal","Hari","Heena","Imran","Ira","Jaya","Karan","Kavita","Kunal","Lakshmi","Madan","Meera","Naina","Nikhil","Nisha","Pari","Pooja","Priya","Rahul","Rani","Ravi","Rekha","Ritu","Rohan","Sahil","Sanvi","Seema","Shiv","Simran","Sneha","Sohan","Sunita","Tarun","Uma","Varun","Veena","Vikas","Yash","Zara","Kabir","Tara","Dev","Mala","Nikhil","Rhea","Yuvraj","Indu"]
last = ["Sharma","Verma","Patel","Khan","Reddy","Nair","Gupta","Singh","Iyer","Rao","Kaur","Mehta","Desai","Pillai","Bose","Chandra","Kulkarni","Pandey","Sinha","Tiwari"]
NAMES = [f"{first_m[i % len(first_m)]} {last[(i // len(first_m)) % len(last)]}" for i in range(400)]
CITIES = ["Pune","Jaipur","Indore","Surat","Nagpur","Bhopal","Lucknow","Kanpur","Patna","Vadodara","Ghaziabad","Ludhiana","Agra","Nashik","Faridabad","Meerut","Rajkot","Varanasi","Srinagar","Dhanbad","Amritsar","Allahabad","Ranchi","Howrah","Coimbatore","Jabalpur","Gwalior","Kolhapur","Ujjain","Haldwani"]


def num(v):
    if isinstance(v, Fraction):
        if v.denominator == 1:
            return f"{v.numerator:,}"
        f = float(v)
        return f"{f:,.2f}".rstrip("0").rstrip(".")
    if abs(v - round(v)) < 1e-9:
        return f"{int(round(v)):,}"
    return f"{v:,.2f}".rstrip("0").rstrip(".")


def money(v):
    return "Rs " + num(v)


def clean(fr) -> bool:
    return (Fraction(fr) * 100).denominator == 1


def frac_str(fr) -> str:
    fr = Fraction(fr)
    return f"{fr.numerator}/{fr.denominator}" if fr.denominator != 1 else str(fr.numerator)


def rec(ch, diff, text, answer, distract, expl, rng):
    opts = []
    for o in [answer] + list(distract):
        o = str(o)
        if o not in opts:
            opts.append(o)
    j = 1
    while len(opts) < 4:
        # numeric padding preserving prefix/suffix of the answer
        import re as _re
        m = _re.search(r"-?\d[\d,]*(?:\.\d+)?", str(answer))
        if m:
            val = float(m.group(0).replace(",", ""))
            cand_val = val * (1 + 0.1 * j) if val else j
            cand = str(answer)[: m.start()] + num(cand_val) + str(answer)[m.end():]
        else:
            cand = f"{answer} (variant {j})"
        if cand not in opts:
            opts.append(cand)
        j += 1
        if j > 30:
            break
    opts = opts[:4]
    if len(opts) < 4 or answer not in opts:
        return None
    rng.shuffle(opts)
    if not text.rstrip().endswith("?"):
        text = text.rstrip() + "?"
    return {"subject_slug": "maths", "subcategory_slug": "arithmetic-maths", "chapter_slug": ch,
            "question_text": text, "options": {k: v for k, v in zip("ABCD", opts)},
            "correct_option": "ABCD"[opts.index(answer)], "explanation": expl,
            "difficulty": diff, "is_pyq": False, "source": SRC[ch]}


def u(v, unit):
    return f"{num(v)} {unit}"


# ---------------------------------------------------------------- AGE
def age_candidates():
    out = []
    idx = 0
    rel_pairs = [("mother", "daughter"), ("father", "son"), ("grandmother", "granddaughter"),
                 ("elder sister", "younger brother"), ("aunt", "niece"), ("uncle", "nephew"),
                 ("grandfather", "grandson"), ("elder brother", "younger sister")]
    # EASY ratio+sum / ratio+difference
    phr = [
        "In {city}, the ages of {n1} and {n2} are in the ratio {a}:{b}. Their ages together make {s} years. How old is the {who}?",
        "At present, {n1} and {n2} have ages in the ratio {a}:{b}. Together they are {s} years old. Find the age of the {who}.",
        "The present ages of {n1} and {n2} stand in the ratio {a}:{b} and add up to {s} years. What is the present age of the {who}?",
        "From a {city} register, {n1} and {n2} are aged in the proportion {a}:{b}. Their combined age is {s} years. The {who} is how many years old?",
        "{n1} and {n2}, cousins in {city}, have present ages in ratio {a}:{b}. If their ages sum to {s} years, the {who} is aged?",
    ]
    for a in range(2, 11):
        for b in range(a + 2, a + 8):
            for k in range(2, 11):
                x, y = a * k, b * k
                if y > 92 or x < 3:
                    continue
                idx += 1
                n1, n2 = NAMES[idx % 400], NAMES[(idx + 97) % 400]
                city = CITIES[idx % len(CITIES)]
                kind = idx % 6
                s, d = x + y, y - x
                if kind == 0:
                    ans, expl = u(y, "years"), f"Ages are {a}k and {b}k; {a+b}k = {s} gives k = {k}, so the elder age is {y} years."
                    who = "elder"
                elif kind == 1:
                    ans, expl = u(x, "years"), f"Ages are {a}k and {b}k; {a+b}k = {s} gives k = {k}, so the younger age is {x} years."
                    who = "younger"
                elif kind == 2:
                    ans, expl = u(d, "years"), f"Ages are {a}k and {b}k with k = {k}; difference = {b-a}k = {d} years."
                    who = "elder [difference]"
                    out.append(("age", "EASY", f"In {city}, {n1} and {n2} are aged in the ratio {a}:{b} and their ages total {s} years. By how many years is the elder older than the younger?", ans, [u(x, "years"), u(s, "years"), u(d + 1, "years")], expl)); continue
                elif kind == 3:
                    out.append(("age", "EASY", f"The ages of {n1} and {n2} are in the ratio {a}:{b}. The elder is {d} years older than the younger. How old is {n2.split()[0]}?", u(y, "years"), [u(x, "years"), u(s, "years"), u(d, "years")], f"Difference = {b-a}k = {d} so k = {k}; elder age = {b}k = {y} years.")); continue
                elif kind == 4:
                    out.append(("age", "EASY", f"For {n1} and {n2} in {city} the age ratio is {a}:{b}. Their ages differ by {d} years. Find the younger person's age.", u(x, "years"), [u(y, "years"), u(d, "years"), u(x + 2, "years")], f"{b-a}k = {d} gives k = {k}; younger age = {a}k = {x} years.")); continue
                else:
                    # given one age find other from ratio
                    out.append(("age", "EASY", f"{n1.split()[0]} is {x} years old. In {city} records, the ages of {n1.split()[0]} and {n2.split()[0]} are in the ratio {a}:{b}. How old is {n2.split()[0]}?", u(y, "years"), [u(x, "years"), u(y + 1, "years"), u(x + y, "years")], f"Ratio {a}:{b} with first age {x} gives unit {k}; second age = {b} x {k} = {y} years.")); continue
                txt = phr[idx % len(phr)].format(city=city, n1=n1, n2=n2, a=a, b=b, s=s, who=who)
                out.append(("age", "EASY", txt, ans, [u(y if who == "younger" else x, "years"), u(s, "years"), u((x + y) // 2, "years")], expl))
    # EASY past/future direct
    for A in list(range(6, 71, 2)) + list(range(7, 72, 3)):
        for t in (2, 3, 4, 5, 6, 8, 10, 12, 15):
            idx += 1
            n1 = NAMES[idx % 400]; city = CITIES[idx % len(CITIES)]; kind = idx % 4
            if kind == 0:
                out.append(("age", "EASY", f"{n1} is {A} years old today. How old will {n1.split()[0]} be after {t} years?", u(A + t, "years"), [u(A, "years"), u(A + t + 1, "years"), u(A - t, "years")], f"Age after {t} years = {A} + {t} = {A+t} years."))
            elif kind == 1 and A > t + 2:
                out.append(("age", "EASY", f"A teacher in {city} notes that {n1} is now {A} years old. What was the age {t} years ago?", u(A - t, "years"), [u(A, "years"), u(A + t, "years"), u(A - t - 1, "years")], f"Age {t} years ago = {A} - {t} = {A-t} years."))
            elif kind == 2:
                out.append(("age", "EASY", f"In {city}, {n1.split()[0]} will be {A} years old after {t} years. What is the present age?", u(A - t, "years"), [u(A, "years"), u(A + t, "years"), u(A - 1, "years")], f"Present age = {A} - {t} = {A-t} years."))
            elif kind == 3 and A > t + 2:
                out.append(("age", "EASY", f"{t} years ago, {n1} was {A} years old. Find the present age of {n1.split()[0]}.", u(A + t, "years"), [u(A, "years"), u(A + t - 1, "years"), u(A + 2 * t, "years")], f"Present age = {A} + {t} = {A+t} years."))
    # EASY multiple
    for m in (2, 3, 4, 5, 6):
        for k in range(3, 16):
            idx += 1
            r1, r2 = rel_pairs[idx % len(rel_pairs)]
            n1, n2 = NAMES[idx % 400], NAMES[(idx + 53) % 400]
            city = CITIES[idx % len(CITIES)]
            if m * k > 85:
                continue
            kind = idx % 3
            if kind == 0:
                out.append(("age", "EASY", f"A {r1} in {city} is {m} times as old as the {r2}. If the {r2} is {k} years old, how old is the {r1}?", u(m * k, "years"), [u(k, "years"), u(m * k + k, "years"), u(m + k, "years")], f"{r1.capitalize()} age = {m} x {k} = {m*k} years."))
            elif kind == 1:
                out.append(("age", "EASY", f"{n1.split()[0]}'s {r1} is {m} times {n1.split()[0]}'s age. Their ages add up to {(m+1)*k} years. How old is {n1.split()[0]}?", u(k, "years"), [u(m * k, "years"), u((m + 1) * k, "years"), u(k + 1, "years")], f"Ages k and {m}k sum to {m+1}k = {(m+1)*k}, so k = {k} years."))
            else:
                out.append(("age", "EASY", f"In a {city} family, a {r1} is {m} times as old as the {r2}. The older person is {(m-1)*k} years older. Age of the {r2} is:", u(k, "years"), [u(m * k, "years"), u((m - 1) * k, "years"), u(k + 2, "years")], f"Difference = {m-1}k = {(m-1)*k} gives k = {k} years."))
    # MEDIUM
    for a in range(2, 10):
        for b in range(a + 1, a + 7):
            for k in range(2, 10):
                for t in (3, 4, 5, 6, 8, 10, 12):
                    idx += 1
                    x, y = a * k, b * k
                    if y > 90 or x < 4:
                        continue
                    n1, n2 = NAMES[idx % 400], NAMES[(idx + 71) % 400]
                    city = CITIES[(idx + 3) % len(CITIES)]
                    kind = idx % 5
                    if kind == 0:
                        s2 = x + y + 2 * t
                        who_ans = y if idx % 2 else x
                        who = "elder" if idx % 2 else "younger"
                        out.append(("age", "MEDIUM", f"The present ages of {n1} and {n2} are in the ratio {a}:{b}. After {t} years their combined age will be {s2} years. What is the present age of the {who}?", u(who_ans, "years"), [u(x, "years"), u(y, "years"), u(s2, "years")], f"Sum after {t} years = {a+b}k + {2*t} = {s2}, so k = {k}; {who} present age = {who_ans} years."))
                    elif kind == 1:
                        g = gcd(x + t, y + t); r1, r2 = (x + t) // g, (y + t) // g
                        out.append(("age", "MEDIUM", f"In {city}, {n1} and {n2} are now aged in the ratio {a}:{b}. After {t} years their ages will be in the ratio {r1}:{r2}. Together they are {x+y} years old now. The younger is:", u(x, "years"), [u(y, "years"), u(x + t, "years"), u(x + y, "years")], f"Present ratio gives ages {a}k,{b}k with {a+b}k = {x+y}, so k = {k}; younger = {a}k = {x} years."))
                    elif kind == 2:
                        s2 = x + y + 2 * t
                        out.append(("age", "MEDIUM", f"Present ages of {n1.split()[0]} and {n2.split()[0]} are in ratio {a}:{b}. In {t} years the sum of their ages will be {s2} years. Find the elder's present age.", u(y, "years"), [u(x, "years"), u(y + t, "years"), u(s2, "years")], f"{a+b}k = {s2-2*t} gives k = {k}; elder = {b}k = {y} years."))
                    elif kind == 3:
                        g = gcd(x - t, y - t) if x - t > 0 else 1
                        if x - t <= 0:
                            continue
                        r1, r2 = (x - t) // g, (y - t) // g
                        out.append(("age", "MEDIUM", f"{t} years ago the ages of {n1.split()[0]} and {n2.split()[0]} were in the ratio {r1}:{r2}. Now they are in the ratio {a}:{b}. If they differ by {y-x} years now, the elder is presently:", u(y, "years"), [u(x, "years"), u(y - t, "years"), u(x + y, "years")], f"Present ages {a}k and {b}k differ by {b-a}k = {y-x}, so k = {k}; elder = {b}k = {y} years."))
                    else:
                        out.append(("age", "MEDIUM", f"A {city} family record shows {n1.split()[0]} and {n2.split()[0]} aged {a}:{b} today. How old will the younger be in {t} years if the elder is now {y} years old?", u(x + t, "years"), [u(y, "years"), u(x, "years"), u(y + t, "years")], f"Unit k = {y}/{b} = {k}; younger now = {a}k = {x}, in {t} years = {x+t} years."))
    # MEDIUM parent multiplier across time (construct backwards)
    for m in (3, 4, 5, 6):
        for n in range(2, m):
            for t in range(4, 31):
                # father = m*s now; f + t = n (s + t)  -> s = t(n-1)/(m-n)
                num_s = t * (n - 1); den = (m - n)
                if num_s % den:
                    continue
                s = num_s // den; f = m * s
                if s < 4 or f > 85 or s + t > 60:
                    continue
                idx += 1
                n1, n2 = NAMES[idx % 400], NAMES[(idx + 31) % 400]
                city = CITIES[idx % len(CITIES)]
                kind = idx % 3
                if kind == 0:
                    out.append(("age", "MEDIUM", f"A father in {city} is now {m} times as old as his son. After {t} years he will be {n} times as old as the son will be then. What is the son's present age?", u(s, "years"), [u(f, "years"), u(s + t, "years"), u(f - s, "years")], f"Father = {m}s; {m}s + {t} = {n}(s + {t}) gives s = {s} years."))
                elif kind == 1:
                    out.append(("age", "MEDIUM", f"{t} years ago, a mother was {n} times as old as her daughter. Now she is {m} times as old. If the daughter is now {s} years old, the mother is:", u(f, "years"), [u(s, "years"), u(f - t, "years"), u(f + t, "years")], f"Daughter now = {s}; mother = {m} x {s} = {f} years."))
                else:
                    out.append(("age", "MEDIUM", f"In {city}, {n2.split()[0]}'s father is {m} times {n2.split()[0]}'s age now, and will be {n} times as old after {t} years. Father's present age is:", u(f, "years"), [u(s, "years"), u(f + t, "years"), u(s + t, "years")], f"Solve {m}s + {t} = {n}(s+{t}): s = {s}; father = {m} x {s} = {f} years."))
    # MEDIUM three persons ratio
    for a in range(2, 8):
        for b in range(a + 2, a + 8):
            for c in range(b + 1, b + 8):
                for k in range(2, 8):
                    idx += 1
                    n1, n2, n3 = NAMES[idx % 400], NAMES[(idx + 41) % 400], NAMES[(idx + 83) % 400]
                    city = CITIES[(idx + 5) % len(CITIES)]
                    S = (a + b + c) * k
                    kind = idx % 3
                    if kind == 0:
                        out.append(("age", "MEDIUM", f"The ages of three siblings in {city} are in the ratio {a}:{b}:{c}. Together they are {S} years old. How old is the middle sibling?", u(b * k, "years"), [u(a * k, "years"), u(c * k, "years"), u(S, "years")], f"{a+b+c}k = {S} gives k = {k}; middle = {b}k = {b*k} years."))
                    elif kind == 1:
                        out.append(("age", "MEDIUM", f"{n1.split()[0]}, {n2.split()[0]} and {n3.split()[0]} have ages in the ratio {a}:{b}:{c}. Their combined age is {S} years. The youngest is:", u(a * k, "years"), [u(b * k, "years"), u(c * k, "years"), u(S, "years")], f"Combined ratio sum {a+b+c}k = {S}, k = {k}; youngest = {a}k = {a*k} years."))
                    else:
                        out.append(("age", "MEDIUM", f"In a {city} household, a grandfather, father and son have ages in the ratio {a}:{b}:{c} totalling {S} years. The father's age is:", u(b * k, "years"), [u(a * k, "years"), u(c * k, "years"), u(S // 3, "years")], f"{a+b+c}k = {S} gives k = {k}; middle age = {b}k = {b*k} years."))
    # MEDIUM family sum/differences
    for x in range(5, 60, 3):
        for d1 in (14, 20, 24, 28, 30):
            for d2 in (2, 3, 4, 6, 8):
                idx += 1
                M = x + d1 + d2  # mother older than elder child by d1+d2 etc: children x+d2, x ; mother x+d1+d2
                S = M + x + d2 + x
                n1, n2 = NAMES[idx % 400], NAMES[(idx + 59) % 400]
                city = CITIES[(idx + 2) % len(CITIES)]
                kind = idx % 2
                if kind == 0:
                    out.append(("age", "MEDIUM", f"In {city}, a mother and her two children have a combined age of {S} years. The mother is {d1+d2} years older than the younger child, and the elder child is {d2} years older than the younger. How old is the mother?", u(M, "years"), [u(x + d2, "years"), u(x, "years"), u(S, "years")], f"Younger = k, elder = k+{d2}, mother = k+{d1+d2}; sum 3k+{2*d2+d1} = {S} gives k = {x}; mother = {M} years."))
                else:
                    out.append(("age", "MEDIUM", f"The sum of the ages of {n1.split()[0]}, {n1.split()[0]}'s mother and {n2.split()[0]} in {city} is {S} years. The mother is {d1} years older than the elder child and the children differ by {d2} years. The younger child's age is:", u(x, "years"), [u(x + d2, "years"), u(M, "years"), u(x + 1, "years")], f"Let younger be k; elder = k+{d2}, mother = k+{d2+d1}; 3k+{2*d2+d1} = {S} gives k = {x} years."))
    # HARD construct backwards: present ratio + future ratio + (sum or difference)
    for a in range(2, 9):
        for b in range(a + 2, a + 8):
            for k in range(2, 9):
                for t in (4, 5, 6, 8, 10, 12, 15):
                    idx += 1
                    x, y = a * k, b * k
                    if y > 88 or x < 5 or x + t > 95:
                        continue
                    g = gcd(x + t, y + t); r1, r2 = (x + t) // g, (y + t) // g
                    n1, n2 = NAMES[idx % 400], NAMES[(idx + 89) % 400]
                    city = CITIES[(idx + 7) % len(CITIES)]
                    kind = idx % 4
                    if kind == 0:
                        out.append(("age", "HARD", f"The ages of {n1} and {n2} are now in the ratio {a}:{b}. After {t} years the ratio of their ages will be {r1}:{r2}. If the elder is now {y-x} years older than the younger, find the elder's present age.", u(y, "years"), [u(x, "years"), u(y + t, "years"), u(x + y, "years")], f"Present ages are {a}k,{b}k; difference {b-a}k = {y-x} gives k = {k} (consistent with the future ratio {r1}:{r2}); elder = {b}k = {y} years."))
                    elif kind == 1:
                        out.append(("age", "HARD", f"In {city}, two colleagues {n1.split()[0]} and {n2.split()[0]} are aged in the ratio {a}:{b} today and will be in the ratio {r1}:{r2} after {t} years. Their present ages total {x+y} years. The younger colleague is:", u(x, "years"), [u(y, "years"), u(x + t, "years"), u(x + y, "years")], f"{a+b}k = {x+y} gives k = {k}; younger = {a}k = {x} years."))
                    elif kind == 2:
                        g2 = gcd(x - t, y - t) if x - t > 0 else 1
                        if x - t <= 0:
                            continue
                        p1, p2 = (x - t) // g2, (y - t) // g2
                        out.append(("age", "HARD", f"{t} years ago, the ages of a {city} couple were in the ratio {p1}:{p2}. Today they are in the ratio {a}:{b} and together they are {x+y} years old. The older partner's present age is:", u(y, "years"), [u(x, "years"), u(y - t, "years"), u(x + y, "years")], f"Today {a+b}k = {x+y} gives k = {k}; older = {b}k = {y} years."))
                    else:
                        out.append(("age", "HARD", f"Present ages of {n1.split()[0]} and {n2.split()[0]} are in ratio {a}:{b}; in {t} years they will be in ratio {r1}:{r2}. If the sum of their present ages is {x+y} years, the elder's age now is:", u(y, "years"), [u(x, "years"), u(y + t, "years"), u(x + y, "years")], f"{a+b}k = {x+y} resolves k = {k}; elder = {b}k = {y} years."))
    # HARD born-when / parent age at birth multiples
    for M in range(18, 40, 2):
        for n in (2, 3, 4):
            if M % (n - 1):
                continue
            x = M // (n - 1); mom = x + M
            if mom > 80:
                continue
            idx += 1
            n1 = NAMES[idx % 400]; city = CITIES[idx % len(CITIES)]
            kind = idx % 3
            if kind == 0:
                out.append(("age", "HARD", f"When {n1.split()[0]} was born in {city}, the mother was {M} years old. Today the mother is {n} times as old as {n1.split()[0]}. What is the mother's present age?", u(mom, "years"), [u(x, "years"), u(mom + 1, "years"), u(M, "years")], f"Mother = x + {M} and = {n}x, so {n-1}x = {M}, x = {x}; mother = {mom} years."))
            elif kind == 1:
                out.append(("age", "HARD", f"A {city} mother was {M} years old when her son was born. Now she is {n} times his age. The son's present age is:", u(x, "years"), [u(mom, "years"), u(x + 1, "years"), u(M, "years")], f"Son = x; mother = x + {M} = {n}x gives x = {x} years."))
            else:
                out.append(("age", "HARD", f"{n1} recalls that at birth the mother was {M}. Today mother and child ages are in the ratio {n}:1 (mother to child). The child's age is:", u(x, "years"), [u(mom, "years"), u(x + 2, "years"), u(M, "years")], f"Child x with mother {n}x and gap {M}: {n}x - x = {M}, x = {x} years."))
    # HARD grandfather/father/son differences
    for gs in range(55, 80, 3):
        for fd in (24, 26, 28, 30):
            for sd in (22, 24, 26, 28):
                f_age = gs - fd; s_age = f_age - sd
                if s_age < 3:
                    continue
                idx += 1
                S = gs + f_age + s_age
                city = CITIES[idx % len(CITIES)]
                kind = idx % 3
                if kind == 0:
                    out.append(("age", "HARD", f"In {city}, a grandfather is {fd} years older than his son (the father), who in turn is {sd} years older than his own son. Their ages add to {S} years. How old is the grandfather?", u(gs, "years"), [u(f_age, "years"), u(s_age, "years"), u(S, "years")], f"Father = g-{fd}, grandson = g-{fd+sd}; sum 3g-{2*fd+sd} = {S} gives g = {gs} years."))
                elif kind == 1:
                    out.append(("age", "HARD", f"A {city} family's three generations total {S} years. The grandfather exceeds the father by {fd} years and the father exceeds his son by {sd} years. The youngest is:", u(s_age, "years"), [u(f_age, "years"), u(gs, "years"), u(s_age + 1, "years")], f"Let youngest be k; father = k+{sd}, grandfather = k+{sd+fd}; 3k+{2*sd+fd} = {S} gives k = {s_age} years."))
                else:
                    out.append(("age", "HARD", f"The father in {city} is {sd} years older than his son and {fd} years younger than his own father. All three ages sum to {S} years. The father's age is:", u(f_age, "years"), [u(gs, "years"), u(s_age, "years"), u(S, "years")], f"Father = k gives grandfather k+{fd}, son k-{sd}; 3k+{fd-sd} = {S} gives k = {f_age} years."))
    return out


# ---------------------------------------------------------------- MIXTURE
def mixture_candidates():
    out = []
    idx = 0
    liquids = [("milk", "water"), ("acid", "water"), ("alcohol", "water"), ("petrol", "kerosene"),
               ("juice", "water"), ("syrup", "water"), ("chemical", "solvent"), ("oil", "kerosene")]
    vessels = ["drum", "cask", "tank", "container", "vessel", "jar", "barrel", "bottle"]
    # EASY component from total & ratio
    for a in range(1, 9):
        for b in range(1, 9):
            if a == b:
                continue
            for k in (2, 3, 4, 5, 6, 8, 10):
                idx += 1
                l1, l2 = liquids[idx % len(liquids)]
                vessel = vessels[idx % len(vessels)]; city = CITIES[idx % len(CITIES)]
                V = (a + b) * k
                kind = idx % 5
                if kind == 0:
                    out.append(("mixture", "EASY", f"A {V}-litre {vessel} in {city} holds {l1} and {l2} in the ratio {a}:{b}. How many litres of {l1} does it contain?", u(a * k, "litres"), [u(b * k, "litres"), u(V, "litres"), u(abs(a - b) * k, "litres")], f"{l1.capitalize()} = {a}/({a+b}) x {V} = {a*k} litres."))
                elif kind == 1:
                    out.append(("mixture", "EASY", f"In {city}, a mixture has {l1} and {l2} in the ratio {a}:{b}. If the {l2} measures {b*k} litres, the total mixture is:", u(V, "litres"), [u(a * k, "litres"), u(b * k, "litres"), u(V + k, "litres")], f"Unit = {b*k}/{b} = {k}; total = {a+b} x {k} = {V} litres."))
                elif kind == 2:
                    out.append(("mixture", "EASY", f"A {vessel} contains {l1} and {l2} in the ratio {a}:{b}. The {l1} amounts to {a*k} litres. How much {l2} is present?", u(b * k, "litres"), [u(a * k, "litres"), u(V, "litres"), u(b * k + 1, "litres")], f"{l2.capitalize()} = {b}/{a} x {a*k} = {b*k} litres."))
                elif kind == 3:
                    out.append(("mixture", "EASY", f"{city} dairy {vessel} mixes {l1} and {l2} as {a}:{b}. With {V} litres in all, the {l2} quantity is:", u(b * k, "litres"), [u(a * k, "litres"), u(V, "litres"), u((a + b) * k // 2, "litres")], f"{l2.capitalize()} = {b}/({a+b}) x {V} = {b*k} litres."))
                else:
                    out.append(("mixture", "EASY", f"A {V} litre blend of {l1} and {l2} in {city} keeps the ratio {a}:{b}. The difference between the two quantities is:", u(abs(a - b) * k, "litres"), [u(a * k, "litres"), u(b * k, "litres"), u(V, "litres")], f"Quantities {a*k} and {b*k} litres; difference = {abs(a-b)*k} litres."))
    # MEDIUM add/remove one component changing ratio
    for a in range(1, 8):
        for b in range(1, 8):
            for k in (3, 4, 5, 6, 8, 10):
                for delta in (1, 2, 3):
                    idx += 1
                    l1, l2 = liquids[idx % len(liquids)]
                    vessel = vessels[(idx + 2) % len(vessels)]; city = CITIES[(idx + 4) % len(CITIES)]
                    kind = idx % 4
                    w = delta * k
                    if kind == 0:
                        out.append(("mixture", "MEDIUM", f"A {vessel} in {city} holds {l1} and {l2} in the ratio {a}:{b}. Adding {w} litres of {l2} changes the ratio to {a}:{b+delta}. The initial {l1} quantity was:", u(a * k, "litres"), [u(b * k, "litres"), u((a + b) * k, "litres"), u(a * k + w, "litres")], f"Let {l1} = {a}x. New {l2} = {b}x + {w} with ratio {b+delta}x gives x = {k}; {l1} = {a*k} litres."))
                    elif kind == 1:
                        if b <= delta:
                            continue
                        out.append(("mixture", "MEDIUM", f"In {city}, {l1} and {l2} are mixed as {a}:{b}. Removing {w} litres of {l2} leaves the ratio {a}:{b-delta}. How many litres of {l1} were there at first?", u(a * k, "litres"), [u(b * k, "litres"), u((a + b) * k, "litres"), u(b * k - w, "litres")], f"With {l1} = {a}x and {l2} = {b}x, removal gives x = {k}; initial {l1} = {a*k} litres."))
                    elif kind == 2:
                        V = (a + b) * k
                        out.append(("mixture", "MEDIUM", f"A {V}-litre {vessel} of {l1}-{l2} ({a}:{b}) in {city} receives {w} litres of pure {l1}. The {l2} quantity now is:", u(b * k, "litres"), [u(a * k + w, "litres"), u(V + w, "litres"), u(b * k + w, "litres")], f"{l2.capitalize()} is unchanged at {b}/({a+b}) x {V} = {b*k} litres."))
                    else:
                        V = (a + b) * k
                        rem = Fraction(b * k * (a + b), a + b)  # placeholder overwritten below
                        # remove w litres of l2 (pure component removal is dilution-style): ask initial total from new ratio & amounts
                        if b <= delta:
                            continue
                        out.append(("mixture", "MEDIUM", f"A {city} {vessel} of {l1} and {l2} starts in ratio {a}:{b}. After {w} litres of {l2} are drawn off, the ratio becomes {a}:{b-delta}. The mixture initially measured:", u(V, "litres"), [u(a * k, "litres"), u(b * k, "litres"), u(V - w, "litres")], f"Let quantities be {a}x and {b}x; drawing {w} litres of {l2} gives x = {k}; initial total = {V} litres."))
    # MEDIUM mix two vessels
    for a in range(1, 7):
        for b in range(1, 7):
            for c in range(1, 7):
                for d in range(1, 7):
                    for k1, k2 in ((3, 4), (4, 5), (5, 3), (6, 4)):
                        idx += 1
                        if idx % 3:
                            continue
                        l1, l2 = liquids[idx % len(liquids)]
                        city = CITIES[idx % len(CITIES)]
                        A1, B1 = a * k1, b * k1
                        A2, B2 = c * k2, d * k2
                        kind = idx % 2
                        if kind == 0:
                            out.append(("mixture", "MEDIUM", f"In {city}, one {vessels[idx % 8]} holds {l1} and {l2} as {a}:{b} ({A1+B1} litres), and another holds them as {c}:{d} ({A2+B2} litres). Mixed together, the {l1} quantity is:", u(A1 + A2, "litres"), [u(B1 + B2, "litres"), u(A1 + B1 + A2 + B2, "litres"), u(A1 + A2 + 1, "litres")], f"{l1.capitalize()} totals {A1} + {A2} = {A1+A2} litres."))
                        else:
                            g = gcd(A1 + A2, B1 + B2); r1, r2 = (A1 + A2) // g, (B1 + B2) // g
                            out.append(("mixture", "MEDIUM", f"Two vessels in {city} contain {l1}-{l2} mixes {a}:{b} ({A1+B1} L) and {c}:{d} ({A2+B2} L). Combined, the {l1} to {l2} ratio is:", f"{r1}:{r2}", [f"{a}:{b}", f"{c}:{d}", f"{r1+1}:{r2}"], f"{l1.capitalize()} = {A1+A2} litres and {l2} = {B1+B2} litres, ratio {r1}:{r2}."))
    # MEDIUM/HARD replacement & concentration (single)
    for V in (40, 50, 60, 80, 100, 120, 200):
        for r in (5, 10, 20, 25, 40):
            if r >= V:
                continue
            for a in range(1, 6):
                for b in range(1, 6):
                    if a == b:
                        continue
                    idx += 1
                    l1, l2 = liquids[idx % len(liquids)]
                    city = CITIES[idx % len(CITIES)]; vessel = vessels[idx % len(vessels)]
                    # initial ratio a:b scaled to V: require V divisible by a+b
                    if V % (a + b):
                        continue
                    k = V // (a + b)
                    acid0 = a * k
                    left = Fraction(acid0 * (V - r), V)
                    if not clean(left):
                        continue
                    kind = idx % 3
                    if kind == 0:
                        out.append(("mixture", "MEDIUM", f"A {V}-litre {vessel} in {city} has {l1} and {l2} in the ratio {a}:{b}. {r} litres of the mixture are removed and replaced with {l2}. How much {l1} remains?", u(left, "litres"), [u(acid0, "litres"), u(Fraction(acid0 * r, V), "litres"), u(left + 1, "litres")], f"{l1.capitalize()} after replacement = {acid0} x ({V}-{r})/{V} = {num(left)} litres."))
                    elif kind == 1:
                        conc = Fraction(left * 100, V)
                        if not clean(conc):
                            continue
                        out.append(("mixture", "MEDIUM", f"In {city}, {r} litres are drawn from a {V}-litre {l1}-{l2} mix (ratio {a}:{b}) and replaced with {l2}. The new {l1} percentage is:", u(conc, "%"), [u(Fraction(acid0 * 100, V), "%"), u(conc + 5, "%"), u(Fraction(100) - conc, "%")], f"{l1.capitalize()} left = {num(left)} litres of {V}; percentage = {num(conc)}%."))
                    else:
                        out.append(("mixture", "HARD", f"A {city} {vessel} holds {V} litres with {l1} and {l2} at {a}:{b}. A worker removes {r} litres of mixture and tops up with {l2}. {l1.capitalize()} left in litres is:", u(left, "litres"), [u(acid0 - r, "litres"), u(Fraction(acid0 * r, V), "litres"), u(left - 1, "litres")], f"Initial {l1} = {acid0} litres; fraction retained = {V-r}/{V}; remaining = {num(left)} litres."))
    # HARD repeated replacement
    for V, r, n in [(100, 10, 2), (100, 20, 2), (100, 25, 2), (100, 10, 3), (200, 40, 2), (200, 50, 2), (80, 20, 2), (120, 30, 2), (100, 20, 3), (200, 20, 3), (50, 10, 2), (60, 15, 2)]:
        pure = Fraction(V) * Fraction(V - r, V) ** n
        if not clean(pure):
            continue
        for li in range(6):
            idx += 1
            l1, l2 = liquids[(idx + li) % len(liquids)]
            city = CITIES[(idx + li) % len(CITIES)]; vessel = vessels[(idx + li) % len(vessels)]
            kind = (idx + li) % 3
            words = {0: "one after another", 1: "at successive stages", 2: "in turn"}[kind]
            if kind == 0:
                out.append(("mixture", "HARD", f"A {V}-litre {vessel} in {city} is full of pure {l1}. {n} times, {r} litres are removed and replaced with {l2}. Pure {l1} left is:", u(pure, "litres"), [u(V - n * r, "litres"), u(Fraction(V * (V - r), V), "litres"), u(pure + r, "litres")], f"Pure left = {V} x ({V-r}/{V})^{n} = {num(pure)} litres."))
            elif kind == 1:
                conc = pure * 100 / V
                if not clean(conc):
                    continue
                out.append(("mixture", "HARD", f"In {city}, a {V}-litre {l1} vessel undergoes {n} replacements of {r} litres each with {l2}. The final {l1} concentration is:", u(conc, "%"), [u(pure, "%"), u(conc + 2, "%"), u(Fraction(100) - conc, "%")], f"Remaining fraction = (({V-r})/{V})^{n}; concentration = {num(conc)}%."))
            else:
                out.append(("mixture", "HARD", f"A {city} {vessel} of {V} litres of {l1} has {r} litres replaced by {l2}, {n} times {words}. {l1.capitalize()} remaining (litres) is:", u(pure, "litres"), [u(V - r, "litres"), u(pure + 1, "litres"), u(Fraction(r), "litres")], f"After {n} operations: {V} x ({V-r}/{V})^{n} = {num(pure)} litres."))
    # HARD dilution of a percentage solution
    for conc0 in (20, 25, 30, 40, 50, 60, 75, 80):
        for V in (50, 60, 80, 100, 120, 200):
            for w in (10, 20, 25, 40, 50, 100):
                idx += 1
                solute = Fraction(conc0 * V, 100)
                newc = solute * 100 / (V + w)
                if not clean(newc):
                    continue
                l1, l2 = liquids[idx % len(liquids)]
                city = CITIES[idx % len(CITIES)]; vessel = vessels[idx % len(vessels)]
                kind = idx % 2
                if kind == 0:
                    out.append(("mixture", "HARD", f"A {V}-litre {l1} solution in {city} is {conc0}% strong. Adding {w} litres of {l2} gives a new strength of:", u(newc, "%"), [u(conc0, "%"), u(newc + 5, "%"), u(solute, "%")], f"{l1.capitalize()} = {num(solute)} litres in {V+w} litres; strength = {num(newc)}%."))
                else:
                    out.append(("mixture", "HARD", f"In {city}, {w} litres of water are stirred into {V} litres of {conc0}% {l1}. The resulting concentration is:", u(newc, "%"), [u(Fraction(conc0 * V, V + w), "%"), u(conc0, "%"), u(newc - 2, "%")], f"Concentration = {conc0} x {V}/({V}+{w}) = {num(newc)}%."))
    # HARD three vessels mixed
    for a in range(1, 6):
        for b in range(1, 6):
            for c in range(1, 6):
                for d in range(1, 6):
                    for e in range(1, 6):
                        for f in range(1, 6):
                            idx += 1
                            if idx % 7:
                                continue
                            l1, l2 = liquids[idx % len(liquids)]
                            city = CITIES[idx % len(CITIES)]
                            k = 4
                            A = a * k + c * k + e * k; B = b * k + d * k + f * k
                            g = gcd(A, B)
                            out.append(("mixture", "HARD", f"Three {vessels[idx % 8]}s in {city} hold {l1}-{l2} at {a}:{b}, {c}:{d} and {e}:{f}, each {k*(0) or ''}{ (a+b)*k } litres, {(c+d)*k} litres and {(e+f)*k} litres respectively. Combined {l1} is:", u(A, "litres"), [u(B, "litres"), u(A + B, "litres"), u(A + 1, "litres")], f"{l1.capitalize()} amounts are {a*k}, {c*k} and {e*k} litres; total = {A} litres."))
    return out


# ---------------------------------------------------------------- ALLIGATION
def alligation_candidates():
    out = []
    idx = 0
    goods = ["rice", "tea", "coffee", "sugar", "wheat flour", "spices", "cooking oil", "pulses", "herbal powder", "soap base"]
    # EASY ratio from prices & mean; mean from ratio; unknown price
    for p1 in range(20, 91, 5):
        for p2extra in (10, 15, 20, 25, 30, 40, 50):
            p2 = p1 + p2extra
            for pm in range(p1 + 5, p2, 5):
                idx += 1
                good = goods[idx % len(goods)]; city = CITIES[idx % len(CITIES)]
                r1, r2 = p2 - pm, pm - p1
                g = gcd(r1, r2); rr1, rr2 = r1 // g, r2 // g
                if rr1 == rr2:
                    continue
                kind = idx % 3
                if kind == 0:
                    out.append(("alligation", "EASY", f"In {city}, {good} at {money(p1)} per kg is mixed with {good} at {money(p2)} per kg to give a blend worth {money(pm)} per kg. The ratio of cheaper to costlier {good} is:", f"{rr1}:{rr2}", [f"{rr2}:{rr1}", f"{p1}:{p2}", f"{rr1+1}:{rr2}"], f"By alligation, cheaper:costlier = ({p2}-{pm}):({pm}-{p1}) = {rr1}:{rr2}."))
                elif kind == 1:
                    a, b = rr1, rr2
                    out.append(("alligation", "EASY", f"A {city} trader blends {good} costing {money(p1)}/kg and {money(p2)}/kg in the quantity ratio {a}:{b}. The blend costs per kg:", money(pm), [money(p1), money(p2), money(pm + 5)], f"Mean = ({a}x{p1} + {b}x{p2})/({a}+{b}) = Rs {pm} per kg."))
                else:
                    a, b = rr2, rr1
                    out.append(("alligation", "EASY", f"{good} of two grades priced {money(p1)} and {money(p2)} per kg in {city} are mixed as {a}:{b} (cheaper:costlier). The mixture price per kg is:", money(pm), [money(p2), money(p1), money(pm - 5)], f"Weighted mean = ({a}x{p1}+{b}x{p2})/{a+b} = Rs {pm} per kg."))
    # MEDIUM quantities & mean price
    for p1 in range(30, 121, 10):
        for p2 in range(p1 + 20, p1 + 81, 10):
            for q1 in (4, 5, 8, 10, 12, 15, 20):
                for q2 in (3, 4, 5, 6, 8, 10, 12):
                    mean = Fraction(p1 * q1 + p2 * q2, q1 + q2)
                    if not clean(mean):
                        continue
                    idx += 1
                    good = goods[idx % len(goods)]; city = CITIES[idx % len(CITIES)]
                    unit = "kg" if idx % 2 else "litre"
                    kind = idx % 4
                    if kind == 0:
                        out.append(("alligation", "MEDIUM", f"In {city}, {q1} {unit}s of {good} at {money(p1)} per {unit} are mixed with {q2} {unit}s at {money(p2)} per {unit}. The mean price is:", money(mean), [money(p1), money(p2), money(mean + 5)], f"Mean = ({q1}x{p1}+{q2}x{p2})/({q1+q2}) = Rs {num(mean)} per {unit}."))
                    elif kind == 1:
                        Q = q1 + q2
                        out.append(("alligation", "MEDIUM", f"A {city} blend of {Q} kilograms uses {good} of Rs {p1}/kg and Rs {p2}/kg in the ratio {q1}:{q2}. How many kilograms are of the dearer grade?", u(q2, "kg"), [u(q1, "kg"), u(Q, "kg"), u(q2 + 1, "kg")], f"Dearer's share = {q2}/({q1+q2}) x {Q} = {q2} kg."))
                    elif kind == 2:
                        out.append(("alligation", "MEDIUM", f"{q1} kg of {good} at Rs {p1}/kg and {q2} kg at Rs {p2}/kg are stocked in {city}. Their combined value per kg is:", money(mean), [money(p1), money(p2), money((p1 + p2) // 2)], f"Combined mean = ({q1}x{p1}+{q2}x{p2})/{q1+q2} = Rs {num(mean)} per kg."))
                    else:
                        # ask cheaper qty from total + mean
                        out.append(("alligation", "MEDIUM", f"To obtain {good} worth Rs {num(mean)}/kg in {city} from grades at Rs {p1}/kg and Rs {p2}/kg, using {q1+q2} kg in all, the cheaper grade taken is:", u(q1, "kg"), [u(q2, "kg"), u(q1 + q2, "kg"), u(q1 + 1, "kg")], f"Cheaper quantity = {q1+q2} x ({p2}-{num(mean)})/({p2}-{p1}) = {q1} kg."))
    # MEDIUM weighted average groups
    for n1 in (10, 15, 20, 24, 30, 36, 40):
        for n2 in (8, 12, 15, 20, 25, 30):
            for a1 in range(45, 81, 5):
                for a2 in range(45, 81, 5):
                    if a1 == a2:
                        continue
                    comb = Fraction(n1 * a1 + n2 * a2, n1 + n2)
                    idx += 1
                    city = CITIES[idx % len(CITIES)]
                    kind = idx % 2
                    ctx = ["students in a coaching class", "workers in a unit", "players in two squads", "trainees at a centre"][idx % 4]
                    if kind == 0:
                        out.append(("alligation", "MEDIUM", f"In {city}, {n1} {ctx} average {a1} marks and {n2} others average {a2} marks. The combined average is:", num(comb), [num(a1), num(a2), num(comb + 1)], f"Combined average = ({n1}x{a1}+{n2}x{a2})/{n1+n2} = {num(comb)}."))
                    else:
                        out.append(("alligation", "MEDIUM", f"Section A in {city} ({n1} {ctx}) averages Rs {a1} daily wage; Section B ({n2}) averages Rs {a2}. Overall average wage is:", money(comb), [money(a1), money(a2), money(comb + 5)], f"Overall = ({n1}x{a1}+{n2}x{a2})/{n1+n2} = Rs {num(comb)}."))
    # HARD three ingredients mean / unknown price
    for p1 in range(30, 101, 10):
        for p2 in range(p1 + 20, p1 + 71, 10):
            for p3 in range(p2 + 10, p2 + 61, 10):
                for q1, q2, q3 in ((5, 5, 5), (4, 6, 5), (6, 4, 5), (10, 5, 5), (3, 4, 6), (8, 4, 4)):
                    mean = Fraction(p1 * q1 + p2 * q2 + p3 * q3, q1 + q2 + q3)
                    if not clean(mean):
                        continue
                    idx += 1
                    good = goods[idx % len(goods)]; city = CITIES[idx % len(CITIES)]
                    kind = idx % 3
                    if kind == 0:
                        out.append(("alligation", "HARD", f"In {city}, {good} at Rs {p1}/kg ({q1} kg), Rs {p2}/kg ({q2} kg) and Rs {p3}/kg ({q3} kg) are blended. The blend's price per kg is:", money(mean), [money(p2), money(mean + 5), money((p1 + p2 + p3) // 3)], f"Three-way mean = ({q1}x{p1}+{q2}x{p2}+{q3}x{p3})/{q1+q2+q3} = Rs {num(mean)} per kg."))
                    elif kind == 1:
                        out.append(("alligation", "HARD", f"A {city} store mixes {q1} kg of {good} at Rs {p1}/kg, {q2} kg at Rs {p2}/kg and {q3} kg at Rs {p3}/kg. Selling the blend per kg fetches:", money(mean), [money(p3), money(mean - 5), money(p1)], f"Blend price = ({q1}x{p1}+{q2}x{p2}+{q3}x{p3})/{q1+q2+q3} = Rs {num(mean)} per kg."))
                    else:
                        out.append(("alligation", "HARD", f"In {city}, the mean price of a {q1+q2+q3} kg {good} blend is Rs {num(mean)}. It contains {q1} kg at Rs {p1}/kg and {q2} kg at Rs {p2}/kg; the rest is at Rs {p3}/kg. Quantity of the costliest grade is:", u(q3, "kg"), [u(q1, "kg"), u(q2, "kg"), u(q3 + 1, "kg")], f"Costliest quantity = ({q1+q2+q3} kg total) with weighted mean Rs {num(mean)} leaves {q3} kg at Rs {p3}/kg."))
    # HARD unknown third price given mean
    for p1, p2, q1, q2, q3 in [(40, 60, 10, 10, 10), (50, 70, 6, 4, 10), (25, 45, 8, 8, 4), (30, 70, 5, 5, 10), (60, 90, 10, 5, 15)]:
        for p3 in range(80, 141, 10):
            mean = Fraction(p1 * q1 + p2 * q2 + p3 * q3, q1 + q2 + q3)
            if not clean(mean):
                continue
            idx += 1
            good = goods[idx % len(goods)]; city = CITIES[idx % len(CITIES)]
            out.append(("alligation", "HARD", f"In {city}, {q1} kg {good} at Rs {p1}/kg, {q2} kg at Rs {p2}/kg and {q3} kg of a third grade blend to a mean of Rs {num(mean)}/kg. The third grade costs per kg:", money(p3), [money(p2), money(p3 + 10), money(mean)], f"Third price = ({q1+q2+q3}x{num(mean)} - {q1}x{p1} - {q2}x{p2})/{q3} = Rs {p3} per kg."))
    # HARD profit-based water/milk type and CP/SP of blends
    for p in (40, 50, 60, 80, 100):
        for gain in (20, 25, 33, 50, 100):
            cpmix = Fraction(p * 100, 100 + gain)
            if not clean(cpmix) or cpmix >= p:
                continue
            idx += 1
            city = CITIES[idx % len(CITIES)]
            r_water = p - cpmix; r_milk = cpmix
            g = gcd(r_water.numerator * r_milk.denominator, r_milk.numerator * r_water.denominator)
            # ratio via scaled integers (both integers here given clean choices)
            rw, rm = int(r_water), int(cpmix)
            gg = gcd(rw, rm); rw //= gg; rm //= gg
            if rw == rm or rw == 0:
                continue
            kind = idx % 2
            if kind == 0:
                out.append(("alligation", "HARD", f"In {city}, a milkman mixes water (free) with milk costing Rs {p}/litre and sells the mixture at Rs {p}/litre, gaining {gain}%. The water-to-milk ratio is:", f"{rw}:{rm}", [f"{rm}:{rw}", f"{rw+1}:{rm}", f"1:{rw}"], f"Mixture cost = {p} x 100/{100+gain} = Rs {num(cpmix)}; water:milk = ({p}-{num(cpmix)}):{num(cpmix)} = {rw}:{rm}."))
            else:
                out.append(("alligation", "HARD", f"A {city} seller gains {gain}% by selling at Rs {p}/litre a blend of free water and milk bought at Rs {p}/litre. Water per litre of blend is:", u(Fraction(rw, rw + rm), "litre"), [u(Fraction(rm, rw + rm), "litre"), u(Fraction(1, 2), "litre"), u(Fraction(rw, rw + rm) + Fraction(1, 10), "litre")], f"Cost of blend = Rs {num(cpmix)} per litre; water fraction = {rw}/({rw}+{rm}) = {num(Fraction(rw, rw+rm))} litre."))
    for cp in (36, 40, 48, 50, 60, 72, 80, 90):
        for gain in (10, 20, 25, 50):
            sp = Fraction(cp * (100 + gain), 100)
            if not clean(sp):
                continue
            idx += 1
            good = goods[idx % len(goods)]; city = CITIES[idx % len(CITIES)]
            out.append(("alligation", "HARD", f"A {city} {good} blend costs Rs {cp}/kg on average. Sold at a {gain}% profit, its selling price per kg is:", money(sp), [money(cp), money(sp + 5), money(cp * (100 - gain) // 100 if gain < 100 else cp)], f"SP = {cp} x {100+gain}/100 = Rs {num(sp)} per kg."))
    # HARD two-stage mixing
    for p1, p2, p3 in [(30, 50, 70), (40, 60, 90), (25, 45, 65), (50, 70, 100), (35, 55, 85)]:
        for q1, q2, q3 in ((10, 10, 10), (6, 4, 10), (8, 8, 4), (5, 5, 10)):
            m12 = Fraction(p1 * q1 + p2 * q2, q1 + q2)
            final = Fraction(m12 * (q1 + q2) + p3 * q3, q1 + q2 + q3)
            if not clean(final):
                continue
            idx += 1
            good = goods[idx % len(goods)]; city = CITIES[idx % len(CITIES)]
            out.append(("alligation", "HARD", f"In {city}, {good} at Rs {p1}/kg ({q1} kg) is first mixed with Rs {p2}/kg ({q2} kg); the blend is then mixed with {q3} kg at Rs {p3}/kg. Final price per kg is:", money(final), [money(m12), money(p3), money(final + 5)], f"First blend = Rs {num(m12)}/kg; final = ({q1+q2}x{num(m12)}+{q3}x{p3})/{q1+q2+q3} = Rs {num(final)} per kg."))
    return out


# ---------------------------------------------------------------- TIME & WORK
JOBS = ["painting a community hall", "harvesting a wheat field", "stitching school uniforms", "packing gift boxes",
        "laying tiles in a courtyard", "cleaning a school building", "assembling chairs", "weaving carpets",
        "loading trucks at a warehouse", "building a boundary wall", "printing exam booklets", "filling application forms"]
WORKERS = ["carpenters", "painters", "masons", "tailors", "daily-wage workers", "technicians", "helpers", "farm workers"]


def tw_candidates():
    out = []
    idx = 0
    # EASY together
    pairs = [(10, 15), (12, 6), (8, 24), (20, 30), (9, 18), (15, 10), (12, 24), (20, 20), (6, 12), (15, 30), (18, 9), (24, 8), (30, 15), (14, 21), (16, 48), (10, 10), (12, 36), (8, 8), (20, 60), (15, 15), (18, 36), (24, 12), (22, 11), (28, 14), (9, 27), (7, 14), (11, 22), (13, 26), (17, 34), (19, 38)]
    for x, y in pairs:
        for rep in range(3):
            idx += 1
            if rep and x == y:
                continue
            n1, n2 = NAMES[idx % 400], NAMES[(idx + 61) % 400]
            job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]
            ans = Fraction(x * y, x + y)
            if not clean(ans):
                continue
            kind = (idx + rep) % 3
            solo_wrong = Fraction(x * y, x + y)
            if kind == 0:
                out.append(("time-and-work", "EASY", f"{n1.split()[0]} can finish {job} in {x} days and {n2.split()[0]} in {y} days. Working together in {city}, they finish in:", u(ans, "days"), [u(x, "days"), u(y, "days"), u(ans + 1, "days")], f"Combined rate = 1/{x} + 1/{y}; time = {x}x{y}/{x+y} = {num(ans)} days."))
            elif kind == 1:
                out.append(("time-and-work", "EASY", f"Two {WORKERS[idx % len(WORKERS)]} in {city} individually need {x} days and {y} days for {job}. Together they need:", u(ans, "days"), [u(x // 2 or 1, "days"), u(y, "days"), u(ans + 2, "days")], f"Together time = 1/(1/{x}+1/{y}) = {num(ans)} days."))
            else:
                out.append(("time-and-work", "EASY", f"{n1} alone takes {x} days for {job}; {n2} alone takes {y} days. How long do they take jointly?", u(ans, "days"), [u(x, "days"), u(ans * 2, "days"), u(x + y, "days")], f"Joint time = {x*y}/({x}+{y}) = {num(ans)} days."))
    # EASY part-work & men-days & wages by days
    for x in (6, 8, 9, 10, 12, 15, 20, 24, 30):
        for t in (2, 3, 4, 5, 6):
            idx += 1
            if t >= x or (Fraction(t, x) * 100).denominator != 1 and (Fraction(t, x)).denominator > 12:
                pass
            fr = Fraction(t, x)
            n1 = NAMES[idx % 400]; job = JOBS[idx % len(JOBS)]; city = CITIES[(idx + 1) % len(CITIES)]
            if idx % 2 == 0:
                out.append(("time-and-work", "EASY", f"{n1.split()[0]} can do {job} in {x} days. What part is done in {t} days?", frac_str(fr), [frac_str(Fraction(x - t, x)), frac_str(Fraction(t, x + t)), frac_str(Fraction(1, t))], f"Rate = 1/{x} per day; in {t} days part = {t}/{x} = {frac_str(fr)} of the work."))
            else:
                out.append(("time-and-work", "EASY", f"In {city}, a job needs {x} days for one team. In {t} days the team completes which fraction?", frac_str(fr), [frac_str(Fraction(x - t, x)), frac_str(Fraction(t, 1) ), frac_str(Fraction(x, t))], f"Fraction done = {t}/{x} = {frac_str(fr)}."))
    for m in (4, 5, 6, 8, 10, 12, 15, 20):
        for d in (6, 8, 10, 12, 15, 18, 20, 24, 30):
            for d2 in (4, 5, 6, 8, 10, 12, 20, 24):
                idx += 1
                need = Fraction(m * d, d2)
                if need.denominator != 1 or need == m:
                    continue
                job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]; wk = WORKERS[idx % len(WORKERS)]
                if idx % 2:
                    out.append(("time-and-work", "EASY", f"{m} {wk} in {city} finish {job} in {d} days. How many {wk} are needed to finish in {d2} days?", u(need, "workers"), [u(m, "workers"), u(need + 1, "workers"), u(Fraction(d2), "workers")], f"Man-days = {m}x{d} = {num(need)}x{d2}; workers = {num(need)}."))
                else:
                    out.append(("time-and-work", "EASY", f"To complete {job} in {d2} days in {city}, if {m} {wk} take {d} days at present, the crew required is:", u(need, "workers"), [u(m, "workers"), u(need - 1, "workers"), u(d, "workers")], f"Total work = {m} x {d} worker-days; needed = {num(need)} workers."))
    for total in (1200, 1500, 1800, 2100, 2400, 3000, 3600):
        for t1, t2 in ((4, 6), (6, 4), (5, 5), (3, 7), (7, 3), (8, 4), (6, 6)):
            idx += 1
            if total % (t1 + t2):
                continue
            share = Fraction(total * t1, t1 + t2)
            job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]
            n1, n2 = NAMES[idx % 400], NAMES[(idx + 17) % 400]
            out.append(("time-and-work", "EASY", f"{n1.split()[0]} and {n2.split()[0]} in {city} share Rs {num(total)} for {job}. {n1.split()[0]} works {t1} days and {n2.split()[0]} {t2} days at equal daily rates. {n1.split()[0]}'s share is:", money(share), [money(total - share), money(total // 2), money(share + 100)], f"Equal rates share by days {t1}:{t2}; share = {t1}/{t1+t2} x {num(total)} = Rs {num(share)}."))
    # MEDIUM combined + solo; leaves; efficiency
    for x in (10, 12, 15, 20, 24, 30, 40):
        for y in (12, 15, 20, 30, 60):
            if x == y:
                continue
            idx += 1
            together = Fraction(x * y, x + y)
            if not clean(together):
                continue
            n1, n2 = NAMES[idx % 400], NAMES[(idx + 43) % 400]
            job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]
            kind = idx % 3
            if kind == 0:
                out.append(("time-and-work", "MEDIUM", f"Together, {n1.split()[0]} and {n2.split()[0]} finish {job} in {num(together)} days; {n1.split()[0]} alone needs {x} days. {n2.split()[0]} alone needs:", u(y, "days"), [u(x, "days"), u(together, "days"), u(y + x, "days")], f"B's rate = 1/{num(together)} - 1/{x} = 1/{y}; days = {y} days."))
            elif kind == 1:
                out.append(("time-and-work", "MEDIUM", f"In {city}, {n1} and {n2} working jointly complete {job} in {num(together)} days. If {n2} alone takes {y} days, {n1} alone takes:", u(x, "days"), [u(y, "days"), u(x + y, "days"), u(together, "days")], f"A's rate = 1/{num(together)} - 1/{y} = 1/{x}; so {x} days."))
            else:
                out.append(("time-and-work", "MEDIUM", f"A and B in {city} together do {job} in {num(together)} days. A alone needs {x} days. B alone needs how many days?", u(y, "days"), [u(x, "days"), u(together * 2, "days"), u(y + x, "days")], f"B rate = 1/{num(together)} - 1/{x} = 1/{y}; B takes {y} days."))
    for x, y in [(10, 15), (12, 20), (15, 20), (8, 12), (20, 30), (6, 10), (16, 24), (9, 18)]:
        for t in (2, 3, 4, 5):
            idx += 1
            done = Fraction(t, x)
            if done >= 1:
                continue
            rem = (1 - done) * y
            if not clean(rem):
                continue
            n1, n2 = NAMES[idx % 400], NAMES[(idx + 29) % 400]
            job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]
            kind = idx % 2
            if kind == 0:
                out.append(("time-and-work", "MEDIUM", f"{n1.split()[0]} starts {job} in {city} alone (needs {x} days), works {t} days, then {n2.split()[0]} (needs {y} days alone) finishes the rest. Time taken by {n2.split()[0]} is:", u(rem, "days"), [u(y, "days"), u(Fraction(x - t), "days"), u(rem + 1, "days")], f"Left = 1 - {t}/{x} = {frac_str(1-done)}; at rate 1/{y} time = {num(rem)} days."))
            else:
                out.append(("time-and-work", "MEDIUM", f"In {city}, A begins {job} solo (alone {x} days) and leaves after {t} days; B (alone {y} days) completes the balance. B requires:", u(rem, "days"), [u(y - t, "days"), u(x - t, "days"), u(rem + 2, "days")], f"Remaining fraction {frac_str(1-done)} at B's rate 1/{y} takes {num(rem)} days."))
    for a_b in ((2, 1), (3, 1), (3, 2), (4, 1), (5, 2), (2, 3), (4, 3), (5, 3)):
        for y in (6, 9, 12, 15, 18, 20, 24, 30, 36):
            A, B = a_b
            xa = Fraction(y * B, A)
            if xa.denominator != 1:
                continue
            idx += 1
            together = Fraction(xa * y, xa + y)
            if not clean(together):
                together = Fraction(y * B, A + B)
            n1, n2 = NAMES[idx % 400], NAMES[(idx + 37) % 400]
            job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]
            kind = idx % 3
            if kind == 0:
                out.append(("time-and-work", "MEDIUM", f"In {city}, {n1.split()[0]} is {A}/{B} times as efficient as {n2.split()[0]} for {job}. If {n2.split()[0]} alone needs {y} days, {n1.split()[0]} needs:", u(xa, "days"), [u(y, "days"), u(Fraction(y * A, B), "days"), u(xa + 1, "days")], f"A's rate is {A}/{B} of B's; time = {y} x {B}/{A} = {num(xa)} days."))
            elif kind == 1:
                out.append(("time-and-work", "MEDIUM", f"Efficiency ratio for {job} in {city} is {A}:{B} (first to second worker). The second takes {y} days alone. Joint time is:", u(together, "days"), [u(y, "days"), u(xa, "days"), u(together + 1, "days")], f"Rates proportional to {A} and {B}; with B alone {y} days, joint time = {num(together)} days."))
            else:
                out.append(("time-and-work", "MEDIUM", f"{n1} works {A} units for every {B} units by {n2} on {job} in {city}. {n2} alone finishes in {y} days; {n1} alone finishes in:", u(xa, "days"), [u(y, "days"), u(together, "days"), u(xa + 2, "days")], f"Time inversely proportional to efficiency: {y} x {B}/{A} = {num(xa)} days."))
    # MEDIUM men/women/children units
    for crew_m, crew_w, crew_c in [(3, 2, 3), (2, 4, 6), (4, 2, 3), (5, 4, 3), (2, 2, 6), (6, 4, 3), (3, 6, 3), (4, 4, 6)]:
        for total_md in (60, 72, 90, 120, 144, 180):
            eq = Fraction(crew_m) + Fraction(crew_w, 2) + Fraction(crew_c, 3)
            days = Fraction(total_md) / eq
            if not clean(days):
                continue
            idx += 1
            job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]
            out.append(("time-and-work", "MEDIUM", f"In {city}, {job} needs {total_md} man-days. A crew of {crew_m} men, {crew_w} women (each woman = 1/2 man) and {crew_c} children (each = 1/3 man) finishes in:", u(days, "days"), [u(days + 1, "days"), u(total_md // eq if eq.denominator == 1 else days + 2, "days"), u(eq, "days")], f"Crew = {crew_m}+{crew_w}/2+{crew_c}/3 = {num(eq)} man-equivalents; days = {total_md}/{num(eq)} = {num(days)} days."))
    # MEDIUM alternate days (simulate)
    def alt_days(x, y, first_x=True):
        rates = [Fraction(1, x), Fraction(1, y)] if first_x else [Fraction(1, y), Fraction(1, x)]
        done = Fraction(0); day = 0
        while done < 1:
            r = rates[day % 2]
            if done + r >= 1:
                return Fraction(day) + (1 - done) / r
            done += r; day += 1
            if day > 400:
                return None
        return Fraction(day)
    for x, y in [(6, 12), (8, 16), (10, 15), (12, 18), (9, 18), (15, 20), (8, 24), (12, 24), (10, 20), (14, 21)]:
        for fx in (True, False):
            ans = alt_days(x, y, fx)
            if ans is None or not clean(ans):
                continue
            idx += 1
            n1, n2 = NAMES[idx % 400], NAMES[(idx + 47) % 400]
            job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]
            who = n1.split()[0] if fx else n2.split()[0]
            out.append(("time-and-work", "MEDIUM", f"In {city}, {n1.split()[0]} (alone {x} days) and {n2.split()[0]} (alone {y} days) do {job} on alternate days, {who} starting. They finish in:", u(ans, "days"), [u(ans + 1, "days"), u(Fraction(x * y, x + y), "days"), u(ans - 1, "days")], f"Alternate-day rates 1/{x} and 1/{y} accumulate to the whole job in {num(ans)} days."))
    # HARD join later
    for x, y in [(12, 8), (15, 10), (20, 12), (18, 12), (24, 16), (10, 20), (30, 15), (16, 24)]:
        for t1 in (2, 3, 4, 5, 6):
            idx += 1
            done1 = Fraction(t1, x)
            if done1 >= 1:
                continue
            rem = (1 - done1) / (Fraction(1, x) + Fraction(1, y))
            total = t1 + rem
            if not clean(rem) or not clean(total):
                continue
            n1, n2 = NAMES[idx % 400], NAMES[(idx + 59) % 400]
            job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]
            kind = idx % 2
            if kind == 0:
                out.append(("time-and-work", "HARD", f"{n1.split()[0]} begins {job} in {city} alone (needs {x} days). After {t1} days {n2.split()[0]} (alone {y} days) joins and both finish together. Total time from the start is:", u(total, "days"), [u(t1 + rem, "days"), u(Fraction(x * y, x + y), "days"), u(rem, "days")], f"After {t1} days left = {frac_str(1-done1)}; together rate 1/{x}+1/{y} needs {num(rem)} more days; total = {num(total)} days."))
            else:
                out.append(("time-and-work", "HARD", f"In {city}, A starts {job} solo ({x} days alone), B ({y} days alone) joins after {t1} days. The job is completed in all:", u(total, "days"), [u(t1, "days"), u(total + 1, "days"), u(Fraction(x * y, x + y), "days")], f"Solo phase {t1} days, then joint phase {num(rem)} days; total = {num(total)} days."))
    # HARD pair rates -> individual
    for rab, rbc, rac in [(5, 7, 8), (4, 6, 7), (6, 8, 10), (3, 5, 6), (8, 10, 12), (5, 9, 10), (7, 9, 11), (4, 8, 9)]:
        # times together: AB rab days etc; rates solve
        rA = (Fraction(1, rab) + Fraction(1, rac) - Fraction(1, rbc)) / 2
        rB = (Fraction(1, rab) + Fraction(1, rbc) - Fraction(1, rac)) / 2
        rC = (Fraction(1, rbc) + Fraction(1, rac) - Fraction(1, rab)) / 2
        if rA <= 0 or rB <= 0 or rC <= 0:
            continue
        tA, tB, tC = 1 / rA, 1 / rB, 1 / rC
        if not clean(tA):
            continue
        idx += 1
        job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]
        all_t = 1 / (rA + rB + rC)
        kind = idx % 3
        if kind == 0:
            out.append(("time-and-work", "HARD", f"In {city}, A+B finish {job} in {rab} days, B+C in {rbc} days and A+C in {rac} days. A alone takes:", u(tA, "days"), [u(tB, "days"), u(tC, "days"), u(all_t, "days")], f"A rate = (1/{rab}+1/{rac}-1/{rbc})/2 = 1/{num(tA)}; so A alone = {num(tA)} days."))
        elif kind == 1:
            out.append(("time-and-work", "HARD", f"A+B do {job} in {rab} days in {city}; B+C take {rbc} days; A+C take {rac} days. B alone needs:", u(tB, "days"), [u(tA, "days"), u(tC, "days"), u(all_t, "days")], f"B rate = (1/{rab}+1/{rbc}-1/{rac})/2; B alone = {num(tB)} days."))
        else:
            out.append(("time-and-work", "HARD", f"Pairwise times for {job} in {city}: A+B {rab} days, B+C {rbc} days, C+A {rac} days. All three together take:", u(all_t, "days"), [u(tA, "days"), u(Fraction(rab + rbc, 2), "days"), u(all_t + 1, "days")], f"Combined rate = (1/{rab}+1/{rbc}+1/{rac})/2; time = {num(all_t)} days."))
    # HARD wages with efficiency & time
    for total_w in (1800, 2400, 3000, 3600, 4200, 4800):
        for eff in ((2, 1), (3, 1), (3, 2), (4, 1)):
            A, B = eff
            for tA, tB in ((6, 6), (8, 4), (5, 10), (4, 8), (10, 5)):
                wA = A * tA; wB = B * tB
                share = Fraction(total_w * wA, wA + wB)
                if not clean(share) or share.denominator != 1:
                    continue
                idx += 1
                n1, n2 = NAMES[idx % 400], NAMES[(idx + 23) % 400]
                job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]
                out.append(("time-and-work", "HARD", f"In {city}, {n1.split()[0]} is {A} times as efficient as {n2.split()[0]} on {job}. They earn Rs {num(total_w)} together; {n1.split()[0]} works {tA} days and {n2.split()[0]} works {tB} days. {n1.split()[0]}'s wage is:", money(share), [money(total_w - share), money(total_w // 2), money(share + 100)], f"Work units {A}x{tA}:{B}x{tB} = {wA}:{wB}; share = {wA}/{wA+wB} x {num(total_w)} = Rs {num(share)}."))
    # HARD crew leaves midway
    for m in (8, 10, 12, 15, 20):
        for d in (12, 15, 18, 20, 24, 30):
            job_md = m * d
            for t1 in (3, 4, 5, 6):
                for leave in (2, 3, 4, 5):
                    if leave >= m:
                        continue
                    done = Fraction(m * t1, job_md)
                    rem_days = Fraction(job_md - m * t1, m - leave)
                    if not clean(rem_days) or rem_days.denominator != 1:
                        continue
                    idx += 1
                    job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]
                    out.append(("time-and-work", "HARD", f"In {city}, {m} {WORKERS[idx % 8]} would finish {job} in {d} days. After {t1} days, {leave} workers leave. The rest finish the job in further:", u(rem_days, "days"), [u(d - t1, "days"), u(rem_days + 1, "days"), u(leave, "days")], f"Work left = {m}x{d}-{m}x{t1} = {job_md - m*t1} worker-days; with {m-leave} workers time = {num(rem_days)} days."))
    # HARD alternate with daily third worker (simulate)
    for x, y, z in [(12, 24, 30), (10, 20, 15), (15, 30, 20), (8, 16, 24), (18, 12, 36)]:
        rates = [Fraction(1, x), Fraction(1, y)]
        rz = Fraction(1, z)
        done = Fraction(0); day = 0; ok = True
        while done < 1:
            r = rates[day % 2] + rz
            if done + r >= 1:
                ans = Fraction(day) + (1 - done) / r
                break
            done += r; day += 1
            if day > 300:
                ok = False; break
        if not ok or not clean(ans):
            continue
        idx += 1
        n1, n2, n3 = NAMES[idx % 400], NAMES[(idx + 31) % 400], NAMES[(idx + 71) % 400]
        job = JOBS[idx % len(JOBS)]; city = CITIES[idx % len(CITIES)]
        out.append(("time-and-work", "HARD", f"In {city}, {job} is done by {n1.split()[0]} and {n2.split()[0]} on alternate days (alone {x} and {y} days) while {n3.split()[0]} works every day (alone {z} days). Completion time is:", u(ans, "days"), [u(ans + 1, "days"), u(Fraction(x), "days"), u(ans - 1, "days")], f"Daily work alternates between 1/{x}+1/{z} and 1/{y}+1/{z}; job finishes in {num(ans)} days."))
    return out


# ---------------------------------------------------------------- PIPES
def pipe_candidates():
    out = []
    idx = 0
    # EASY two inlets / inlet+outlet
    for a in (4, 6, 8, 10, 12, 15, 20, 24, 30, 36, 45, 60):
        for b in (6, 8, 10, 12, 15, 20, 24, 30, 36, 48, 60, 90):
            if a == b:
                continue
            idx += 1
            city = CITIES[idx % len(CITIES)]
            kind = idx % 4
            if idx % 2 == 0:
                ans = Fraction(a * b, a + b)
                if not clean(ans):
                    continue
                if kind == 0:
                    out.append(("pipe-and-cistern", "EASY", f"In {city}, two inlet pipes separately fill a tank in {a} hours and {b} hours. Opened together, they fill it in:", u(ans, "hours"), [u(a, "hours"), u(b, "hours"), u(ans + 1, "hours")], f"Combined rate = 1/{a}+1/{b}; time = {num(ans)} hours."))
                elif kind == 1:
                    out.append(("pipe-and-cistern", "EASY", f"A tank in {city} is filled by pipe P in {a} minutes and by pipe Q in {b} minutes. Both open together fill it in:", u(ans, "minutes"), [u(a, "minutes"), u(b, "minutes"), u(ans + 2, "minutes")], f"Joint filling time = {a}x{b}/({a}+{b}) = {num(ans)} minutes."))
                elif kind == 2:
                    out.append(("pipe-and-cistern", "EASY", f"Two taps in {city} can fill a cistern alone in {a} and {b} hours respectively. Together they take:", u(ans, "hours"), [u(Fraction(a + b, 2), "hours"), u(a, "hours"), u(ans + 1, "hours")], f"Rates add: 1/{a}+1/{b} gives {num(ans)} hours."))
                else:
                    out.append(("pipe-and-cistern", "EASY", f"Pipes A and B in {city} fill an empty overhead tank in {a} h and {b} h singly. Working side by side they fill it in:", u(ans, "hours"), [u(b, "hours"), u(ans + 1, "hours"), u(a + b, "hours")], f"Together time = {a*b}/({a+b}) = {num(ans)} hours."))
            else:
                if b <= a:
                    continue
                ans = Fraction(a * b, b - a)
                if not clean(ans):
                    continue
                if kind == 0:
                    out.append(("pipe-and-cistern", "EASY", f"In {city}, an inlet fills a tank in {a} hours while an outlet empties it in {b} hours. Both open together fill the empty tank in:", u(ans, "hours"), [u(a, "hours"), u(b, "hours"), u(ans + 1, "hours")], f"Net rate = 1/{a}-1/{b}; time = {num(ans)} hours."))
                elif kind == 1:
                    out.append(("pipe-and-cistern", "EASY", f"Pipe X fills a {city} cistern in {a} minutes; drain Y empties it in {b} minutes. With both open, filling takes:", u(ans, "minutes"), [u(a, "minutes"), u(b, "minutes"), u(ans + 3, "minutes")], f"Net rate 1/{a}-1/{b} fills in {num(ans)} minutes."))
                elif kind == 2:
                    out.append(("pipe-and-cistern", "EASY", f"An inlet (alone {a} h) and an outlet (alone {b} h) in {city} operate together on an empty tank. It fills in:", u(ans, "hours"), [u(b, "hours"), u(ans - 1, "hours"), u(a, "hours")], f"Net = 1/{a}-1/{b} per hour; filling time = {num(ans)} hours."))
                else:
                    out.append(("pipe-and-cistern", "EASY", f"Fill pipe takes {a} hours and emptying pipe {b} hours for a {city} tank. Open together from empty, tank fills in:", u(ans, "hours"), [u(a, "hours"), u(ans + 2, "hours"), u(b, "hours")], f"Effective rate 1/{a}-1/{b} gives {num(ans)} hours."))
    # EASY part filled / litres
    for a in (4, 5, 8, 10, 12, 20):
        for t in (1, 2, 3):
            if t >= a:
                continue
            idx += 1
            city = CITIES[idx % len(CITIES)]
            for C in (200, 400, 600, 800, 1000):
                vol = Fraction(C * t, a)
                if not clean(vol):
                    continue
                idx += 1
                if idx % 2:
                    out.append(("pipe-and-cistern", "EASY", f"A {C}-litre tank in {city} is filled by a pipe in {a} hours. Volume delivered in {t} hours is:", u(vol, "litres"), [u(C, "litres"), u(vol + 50, "litres"), u(Fraction(C, a), "litres")], f"Rate = {C}/{a} litres/hour; in {t} hours = {num(vol)} litres."))
                else:
                    out.append(("pipe-and-cistern", "EASY", f"In {city}, a pipe fills a tank in {a} hours. In {t} hours it fills which part of the tank?", frac_str(Fraction(t, a)), [frac_str(Fraction(a - t, a)), frac_str(Fraction(t, a + t)), frac_str(Fraction(1, a))], f"Part filled = {t}/{a} = {frac_str(Fraction(t,a))}."))
    # MEDIUM two inlets + outlet
    for a, b, c in [(6, 12, 24), (8, 12, 24), (10, 15, 30), (12, 18, 36), (5, 10, 20), (6, 8, 24), (9, 18, 36), (10, 20, 40), (12, 24, 48), (8, 16, 32)]:
        net = Fraction(1, a) + Fraction(1, b) - Fraction(1, c)
        if net <= 0:
            continue
        ans = 1 / net
        if not clean(ans):
            continue
        for rep in range(2):
            idx += 1
            city = CITIES[idx % len(CITIES)]
            unit = "minutes" if idx % 2 else "hours"
            if rep == 0:
                out.append(("pipe-and-cistern", "MEDIUM", f"In {city}, inlets fill a tank in {a} and {b} {unit} while an outlet empties it in {c} {unit}. All three together fill the empty tank in:", u(ans, unit), [u(a, unit), u(ans + 1, unit), u(c, unit)], f"Net rate = 1/{a}+1/{b}-1/{c} = {frac_str(net)} per {unit[:-1]}; time = {num(ans)} {unit}."))
            else:
                out.append(("pipe-and-cistern", "MEDIUM", f"Two filling pipes ({a} {unit}, {b} {unit}) and one emptying pipe ({c} {unit}) serve a {city} tank. From empty, with all open, filling time is:", u(ans, unit), [u(b, unit), u(ans + 2, unit), u(Fraction(a*b, a+b), unit)], f"Net rate 1/{a}+1/{b}-1/{c} fills in {num(ans)} {unit}."))
    # MEDIUM outlet closed midway / delayed opening
    for a, b, t in [(10, 15, 3), (12, 20, 4), (8, 12, 2), (15, 20, 5), (6, 10, 2), (12, 16, 3), (20, 30, 4), (9, 18, 3)]:
        idx += 1
        net = Fraction(1, a) - Fraction(1, b)
        if net <= 0:
            continue
        filled = net * t
        if filled >= 1:
            continue
        rem = (1 - filled) * a
        if not clean(rem):
            continue
        city = CITIES[idx % len(CITIES)]
        if idx % 2 == 0:
            out.append(("pipe-and-cistern", "MEDIUM", f"In {city}, an inlet fills in {a} hours and an outlet empties in {b} hours. Both run for {t} hours, then the outlet is closed. Remaining filling time is:", u(rem, "hours"), [u(a, "hours"), u(rem + t, "hours"), u(rem + 1, "hours")], f"In {t} h net fills {num(filled)} of tank; remaining {frac_str(1-filled)} at 1/{a} takes {num(rem)} hours."))
        else:
            out.append(("pipe-and-cistern", "MEDIUM", f"Tank in {city}: inlet alone {a} h, outlet alone {b} h. After {t} hours together the outlet is shut. Extra time to fill from that point is:", u(rem, "hours"), [u(a - t, "hours"), u(rem + 1, "hours"), u(t, "hours")], f"Filled in {t} h = {frac_str(filled)}; rest at inlet rate takes {num(rem)} hours."))
    for a, b, t in [(12, 20, 2), (10, 15, 3), (15, 25, 3), (8, 16, 2), (20, 30, 4), (9, 15, 2)]:
        idx += 1
        filled = Fraction(t, a)
        if filled >= 1:
            continue
        rem = (1 - filled) / (Fraction(1, a) - Fraction(1, b))
        total = t + rem
        if not clean(rem) or not clean(total):
            continue
        city = CITIES[idx % len(CITIES)]
        out.append(("pipe-and-cistern", "MEDIUM", f"In {city}, an inlet (alone {a} hours) runs alone for {t} hours; then an outlet (alone {b} hours) is also opened. Total filling time from empty is:", u(total, "hours"), [u(rem, "hours"), u(a, "hours"), u(total + 1, "hours")], f"Solo fills {frac_str(filled)}; net rate thereafter gives {num(rem)} more hours; total {num(total)} hours."))
    # MEDIUM/HARD leak classic
    for fill, withleak in [(8, 12), (10, 15), (12, 18), (6, 10), (15, 20), (20, 30), (9, 12), (16, 24), (14, 21), (18, 27)]:
        leak = 1 / (Fraction(1, fill) - Fraction(1, withleak))
        if not clean(leak):
            continue
        for rep in range(2):
            idx += 1
            city = CITIES[idx % len(CITIES)]
            if (idx + rep) % 2 == 0:
                out.append(("pipe-and-cistern", "MEDIUM", f"In {city}, a pipe fills a tank in {fill} hours, but with a leak it takes {withleak} hours. The leak alone empties a full tank in:", u(leak, "hours"), [u(withleak, "hours"), u(Fraction(fill * withleak, withleak - fill) if False else leak + 1, "hours"), u(fill, "hours")], f"Leak rate = 1/{fill}-1/{withleak}; leak empties in {num(leak)} hours."))
            else:
                out.append(("pipe-and-cistern", "HARD", f"A {city} cistern fills in {fill} hours normally; a leak makes filling take {withleak} hours. Time for the leak alone to drain the full cistern is:", u(leak, "hours"), [u(fill, "hours"), u(leak - 1, "hours"), u(withleak, "hours")], f"Drain rate = 1/{fill} - 1/{withleak}; drain time = {num(leak)} hours."))
    # HARD stages: inlet changes (one pipe closed later)
    for a, b, c, t in [(10, 15, 30, 3), (12, 20, 40, 4), (8, 16, 24, 2), (15, 30, 20, 5), (6, 12, 18, 2), (20, 30, 60, 5)]:
        # a,b inlets; c outlet; after t, pipe b closed
        net1 = Fraction(1, a) + Fraction(1, b) - Fraction(1, c)
        if net1 <= 0:
            continue
        filled = net1 * t
        net2 = Fraction(1, a) - Fraction(1, c)
        if filled >= 1 or net2 <= 0:
            continue
        rem = (1 - filled) / net2
        total = t + rem
        if not clean(rem) or not clean(total):
            continue
        for rep in range(2):
            idx += 1
            city = CITIES[idx % len(CITIES)]
            if rep == 0:
                out.append(("pipe-and-cistern", "HARD", f"In {city}, inlets A ({a} h) and B ({b} h) and outlet C ({c} h) run together for {t} hours; then B is closed. Total time to fill the empty tank is:", u(total, "hours"), [u(rem, "hours"), u(a, "hours"), u(total + 1, "hours")], f"Phase 1 net fills {frac_str(filled)}; phase 2 rate 1/{a}-1/{c} needs {num(rem)} h; total {num(total)} hours."))
            else:
                out.append(("pipe-and-cistern", "HARD", f"A {city} tank: pipes fill in {a} h and {b} h, drain in {c} h. All run {t} h, after which the second inlet is shut. Filling completes in:", u(total, "hours"), [u(t, "hours"), u(total - 1, "hours"), u(rem, "hours")], f"After {t} h, {frac_str(filled)} filled; remaining at net rate takes {num(rem)} h; total {num(total)} hours."))
    # HARD alternate hour operation (simulate)
    for a, b in [(6, 12), (10, 15), (8, 24), (12, 18), (15, 20), (9, 18), (20, 30)]:
        rates = [Fraction(1, a), Fraction(1, b)]
        done = Fraction(0); hour = 0; ans = None
        while hour < 500:
            r = rates[hour % 2]
            if done + r >= 1:
                ans = Fraction(hour) + (1 - done) / r
                break
            done += r; hour += 1
        if ans is None or not clean(ans):
            continue
        for rep in range(2):
            idx += 1
            city = CITIES[idx % len(CITIES)]
            unit = "hours" if idx % 2 else "hours"
            if rep == 0:
                out.append(("pipe-and-cistern", "HARD", f"In {city}, two inlets (alone {a} h and {b} h) are opened alternately for one hour each, the {a}-hour pipe first. The empty tank fills in:", u(ans, "hours"), [u(Fraction(a * b, a + b), "hours"), u(ans + 1, "hours"), u(a, "hours")], f"Alternating hourly rates 1/{a}, 1/{b} complete the tank in {num(ans)} hours."))
            else:
                out.append(("pipe-and-cistern", "HARD", f"Pipes in {city} alternate every hour ({a} h pipe, then {b} h pipe). Time to fill an empty cistern is:", u(ans, "hours"), [u(ans + 2, "hours"), u(b, "hours"), u(Fraction(a * b, a + b), "hours")], f"Hourly alternation of rates 1/{a} and 1/{b} fills in {num(ans)} hours."))
    # HARD multi-pipe net with litres capacity rates
    for rates in [(120, 80, 240), (150, 100, 300), (90, 60, 180), (200, 100, 400), (60, 120, 240), (250, 150, 500)]:
        r1, r2, r3 = rates  # litres/hour inlets, outlet
        net = r1 + r2 - r3
        if net <= 0:
            continue
        for C in (800, 1000, 1200, 1500, 2000, 2400, 3000):
            ans = Fraction(C, net)
            if not clean(ans):
                continue
            idx += 1
            city = CITIES[idx % len(CITIES)]
            kind = idx % 2
            if kind == 0:
                out.append(("pipe-and-cistern", "HARD", f"In {city}, pipes deliver {r1} and {r2} litres/hour into a {C}-litre tank while a drain removes {r3} litres/hour. Time to fill from empty is:", u(ans, "hours"), [u(Fraction(C, r1 + r2), "hours"), u(ans + 1, "hours"), u(Fraction(C, r3), "hours")], f"Net rate = {r1}+{r2}-{r3} = {net} litres/hour; time = {C}/{net} = {num(ans)} hours."))
            else:
                out.append(("pipe-and-cistern", "HARD", f"A {C}-litre cistern in {city} receives {r1} L/h and {r2} L/h with outflow {r3} L/h. Filling time from empty is:", u(ans, "hours"), [u(ans + 1, "hours"), u(Fraction(C, r1), "hours"), u(Fraction(C, net + r3), "hours")], f"Net inflow {net} litres/hour fills {C} litres in {num(ans)} hours."))
    return out


# ---------------------------------------------------------------- SPEED
def speed_candidates():
    out = []
    idx = 0
    vehicles = ["car", "bus", "motorcycle", "truck", "auto-rickshaw", "cyclist", "van", "taxi"]
    # EASY direct
    for v in (30, 36, 40, 45, 48, 50, 54, 60, 65, 72, 75, 80, 90):
        for t in (2, 3, 4, 5, 6):
            idx += 1
            veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
            D = v * t
            kind = idx % 4
            if kind == 0:
                out.append(("speed-time-and-distance", "EASY", f"A {veh} travelling at {v} km/h in {city} covers how much distance in {t} hours?", u(D, "km"), [u(v * (t + 1), "km"), u(D + v, "km"), u(v, "km")], f"Distance = {v} x {t} = {D} km."))
            elif kind == 1:
                out.append(("speed-time-and-distance", "EASY", f"How long does a {veh} at {v} km/h take to cover {D} km on a {city} highway?", u(t, "hours"), [u(t + 1, "hours"), u(D // v + 1 if D % v == 0 else t, "hours"), u(v, "hours")], f"Time = {D}/{v} = {t} hours."))
            elif kind == 2:
                out.append(("speed-time-and-distance", "EASY", f"A {veh} covers {D} km in {t} hours starting from {city}. Its speed is:", u(v, "km/h"), [u(v - 5, "km/h"), u(v + 5, "km/h"), u(D, "km/h")], f"Speed = {D}/{t} = {v} km/h."))
            else:
                out.append(("speed-time-and-distance", "EASY", f"At {v} km/h, a {veh} near {city} travels for {t} hours. Distance covered is:", u(D, "km"), [u(D - v, "km"), u(v * t + 5, "km"), u(t, "km")], f"Distance = speed x time = {v} x {t} = {D} km."))
    # EASY minutes variant
    for v in (30, 40, 50, 60, 72, 90, 120):
        for mins in (30, 40, 45, 60, 90, 120):
            D = Fraction(v * mins, 60)
            if not clean(D):
                continue
            idx += 1
            veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
            out.append(("speed-time-and-distance", "EASY", f"A {veh} at {v} km/h near {city} runs for {mins} minutes. Distance covered is:", u(D, "km"), [u(D + 5, "km"), u(v, "km"), u(Fraction(v * mins, 100), "km")], f"Distance = {v} x {mins}/60 = {num(D)} km."))
    # EASY conversion
    for v in (36, 54, 72, 90, 108, 45, 63, 81):
        idx += 1
        ms = Fraction(v * 5, 18)
        veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
        if idx % 2:
            out.append(("speed-time-and-distance", "EASY", f"Convert to m/s: a {veh} near {city} moves at {v} km/h. Speed in m/s is:", u(ms, "m/s"), [u(ms + 2, "m/s"), u(Fraction(v * 18, 5), "m/s"), u(v, "m/s")], f"{v} km/h = {v} x 5/18 = {num(ms)} m/s."))
        else:
            out.append(("speed-time-and-distance", "EASY", f"A {veh} in {city} travels at {num(ms)} m/s. This equals how many km/h?", u(v, "km/h"), [u(v - 9, "km/h"), u(v + 9, "km/h"), u(ms, "km/h")], f"{num(ms)} m/s = {num(ms)} x 18/5 = {v} km/h."))
    for ms in (10, 15, 20, 25, 30, 12, 18, 22):
        idx += 1
        v = Fraction(ms * 18, 5)
        if not clean(v):
            continue
        veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
        out.append(("speed-time-and-distance", "EASY", f"Express {ms} m/s (speed of a {veh} in {city}) in km/h:", u(v, "km/h"), [u(v - 4, "km/h"), u(v + 4, "km/h"), u(ms, "km/h")], f"{ms} m/s x 18/5 = {num(v)} km/h."))
    # MEDIUM average speed equal distances
    for v1 in (30, 36, 40, 45, 48, 50, 60, 72):
        for v2 in (40, 45, 50, 60, 72, 80, 90, 100):
            if v1 == v2:
                continue
            avg = Fraction(2 * v1 * v2, v1 + v2)
            if not clean(avg):
                continue
            idx += 1
            veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
            name = NAMES[idx % 400].split()[0]
            kind = idx % 3
            if kind == 0:
                out.append(("speed-time-and-distance", "MEDIUM", f"{name} drives from {city} to a town at {v1} km/h and returns at {v2} km/h over the same road. Average speed for the round trip is:", u(avg, "km/h"), [u(Fraction(v1 + v2, 2), "km/h"), u(v1, "km/h"), u(v2, "km/h")], f"Average = 2x{v1}x{v2}/({v1}+{v2}) = {num(avg)} km/h."))
            elif kind == 1:
                out.append(("speed-time-and-distance", "MEDIUM", f"A {veh} covers the first half of a {city} journey at {v1} km/h and the second half at {v2} km/h. Its average speed is:", u(avg, "km/h"), [u(Fraction(v1 + v2, 2), "km/h"), u(avg + 3, "km/h"), u(v1, "km/h")], f"Equal-distance average = 2x{v1}x{v2}/({v1}+{v2}) = {num(avg)} km/h."))
            else:
                out.append(("speed-time-and-distance", "MEDIUM", f"{name} cycles out of {city} at {v1} km/h and back at {v2} km/h along the same route. Mean speed overall is:", u(avg, "km/h"), [u(v2, "km/h"), u(avg - 2, "km/h"), u(Fraction(v1 + v2, 2), "km/h")], f"Harmonic mean for equal distances = {num(avg)} km/h."))
    # MEDIUM average unequal legs
    for legs in [((50, 1), (75, 2)), ((60, 2), (40, 1)), ((45, 2), (60, 1)), ((72, 1), (48, 2)), ((80, 2), (50, 1)), ((36, 3), (60, 1)), ((90, 1), (60, 2))]:
        (v1, t1), (v2, t2) = legs
        D = v1 * t1 + v2 * t2; T = t1 + t2; avg = Fraction(D, T)
        if not clean(avg):
            continue
        idx += 1
        veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
        name = NAMES[idx % 400].split()[0]
        kind = idx % 2
        if kind == 0:
            out.append(("speed-time-and-distance", "MEDIUM", f"A {veh} from {city} runs {t1} hours at {v1} km/h then {t2} hours at {v2} km/h. Average speed is:", u(avg, "km/h"), [u(Fraction(v1 + v2, 2), "km/h"), u(v1, "km/h"), u(avg + 4, "km/h")], f"Total distance {D} km in {T} hours; average = {D}/{T} = {num(avg)} km/h."))
        else:
            out.append(("speed-time-and-distance", "MEDIUM", f"{name} drives out of {city} for {t1} h at {v1} km/h and returns partly for {t2} h at {v2} km/h. Overall average speed is:", u(avg, "km/h"), [u(v2, "km/h"), u(avg - 3, "km/h"), u(Fraction(v1 + v2, 2), "km/h")], f"Distance {D} km over {T} hours gives average {num(avg)} km/h."))
    # MEDIUM meeting & chasing
    for v1, v2, D in [(40, 50, 180), (45, 55, 200), (36, 54, 180), (60, 40, 250), (72, 48, 240), (50, 70, 300), (55, 45, 150), (64, 56, 240), (38, 62, 250), (30, 60, 270)]:
        tmeet = Fraction(D, v1 + v2)
        if not clean(tmeet):
            continue
        idx += 1
        veh1, veh2 = vehicles[idx % 8], vehicles[(idx + 3) % 8]
        c1, c2 = CITIES[idx % len(CITIES)], CITIES[(idx + 7) % len(CITIES)]
        kind = idx % 3
        if kind == 0:
            out.append(("speed-time-and-distance", "MEDIUM", f"Two {veh1}s leave {c1} and {c2} ( {D} km apart) towards each other at {v1} and {v2} km/h. They meet after:", u(tmeet, "hours"), [u(Fraction(D, v1), "hours"), u(tmeet + 1, "hours"), u(Fraction(D, v2), "hours")], f"Relative speed = {v1+v2} km/h; meeting time = {D}/{v1+v2} = {num(tmeet)} hours."))
        elif kind == 1:
            d1 = v1 * tmeet
            out.append(("speed-time-and-distance", "MEDIUM", f"A {veh1} at {v1} km/h and a {veh2} at {v2} km/h start {D} km apart moving towards each other. Distance covered by the first before they meet is:", u(d1, "km"), [u(v2 * tmeet, "km"), u(D, "km"), u(d1 + 5, "km")], f"They meet in {num(tmeet)} hours; first covers {v1} x {num(tmeet)} = {num(d1)} km."))
        else:
            out.append(("speed-time-and-distance", "MEDIUM", f"From {c1}, a {veh1} at {v1} km/h and from {c2}, a {veh2} at {v2} km/h move towards each other over {D} km. Meeting time is:", u(tmeet, "hours"), [u(tmeet + 1, "hours"), u(Fraction(D, v1 + v2) + 1, "hours"), u(Fraction(D, v2), "hours")], f"Closing speed {v1+v2} km/h over {D} km takes {num(tmeet)} hours."))
    for vf, vs, gap in [(60, 45, 30), (72, 54, 36), (55, 40, 45), (80, 50, 60), (48, 36, 24), (90, 60, 90), (65, 50, 30), (70, 45, 50)]:
        tcatch = Fraction(gap, vf - vs)
        if not clean(tcatch):
            continue
        idx += 1
        veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
        kind = idx % 2
        if kind == 0:
            out.append(("speed-time-and-distance", "MEDIUM", f"A faster {veh} at {vf} km/h chases a slower one at {vs} km/h near {city}; the slower is {gap} km ahead. The faster catches up in:", u(tcatch, "hours"), [u(Fraction(gap, vf), "hours"), u(tcatch + 1, "hours"), u(Fraction(gap, vs), "hours")], f"Relative speed = {vf-vs} km/h; catch-up time = {gap}/{vf-vs} = {num(tcatch)} hours."))
        else:
            dcov = vf * tcatch
            out.append(("speed-time-and-distance", "MEDIUM", f"Near {city}, a {veh} at {vf} km/h pursues one at {vs} km/h that is {gap} km ahead. Distance the pursuer covers before catching it is:", u(dcov, "km"), [u(gap, "km"), u(dcov + 10, "km"), u(vs * tcatch, "km")], f"Catch in {num(tcatch)} hours; pursuer covers {vf} x {num(tcatch)} = {num(dcov)} km."))
    # MEDIUM late/early
    for v1, v2, late, early in [(40, 50, 12, 18), (45, 60, 10, 20), (36, 48, 15, 15), (50, 60, 12, 12), (30, 40, 20, 10), (55, 66, 12, 8), (42, 56, 15, 10), (48, 64, 10, 14)]:
        D = Fraction((late + early) * v1 * v2, 60 * (v2 - v1))
        if not clean(D) or D.denominator != 1:
            continue
        idx += 1
        veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
        name = NAMES[idx % 400].split()[0]
        out.append(("speed-time-and-distance", "MEDIUM", f" travelling at {v1} km/h, {name} reaches {city} {late} minutes late; at {v2} km/h the same {veh} would be {early} minutes early. The journey distance is:", u(D, "km"), [u(D + 10, "km"), u(Fraction(D * v1, v2), "km"), u(D - 5, "km")], f"D/{v1} - D/{v2} = {late+early} minutes; D = {num(D)} km."))
    # MEDIUM three-stage total time
    for legs in [((120, 1), (90, 2), (60, 1)), ((100, 2), (80, 1), (50, 2)), ((150, 2), (120, 1), (75, 1)), ((90, 1), (120, 1), (60, 2))]:
        # legs are (distance, hours)? interpret as distance km at speeds: use (v, d) below instead
        pass
    for (v1, d1), (v2, d2), (v3, d3) in [((60, 120), (45, 90), (90, 180)), ((50, 100), (75, 150), (40, 80)), ((72, 144), (48, 96), (60, 120)), ((40, 80), (80, 160), (56, 112))]:
        T = Fraction(d1, v1) + Fraction(d2, v2) + Fraction(d3, v3)
        if not clean(T):
            continue
        idx += 1
        veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
        out.append(("speed-time-and-distance", "MEDIUM", f"A {veh} journey from {city} covers {d1} km at {v1} km/h, {d2} km at {v2} km/h and {d3} km at {v3} km/h. Total travel time is:", u(T, "hours"), [u(T + 1, "hours"), u(Fraction(d1 + d2 + d3, v2), "hours"), u(T - 1, "hours")], f"Times: {d1}/{v1} + {d2}/{v2} + {d3}/{v3} = {num(T)} hours."))
    # HARD half/half with total time -> distance (construct D)
    for v1, v2 in [(40, 60), (45, 75), (50, 80), (36, 54), (60, 90), (48, 72), (55, 77), (30, 60)]:
        for D in (120, 144, 180, 200, 240, 300, 360):
            T = Fraction(D, 2 * v1) + Fraction(D, 2 * v2)
            if not clean(T):
                continue
            idx += 1
            veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
            name = NAMES[idx % 400].split()[0]
            kind = idx % 2
            if kind == 0:
                out.append(("speed-time-and-distance", "HARD", f"{name} drives half the {city} journey distance at {v1} km/h and the rest at {v2} km/h, taking {num(T)} hours in all. The full distance is:", u(D, "km"), [u(D + 10, "km"), u(Fraction(D, 2), "km"), u(D - 5, "km")], f"{D}/(2x{v1}) + {D}/(2x{v2}) = {num(T)} hours gives D = {D} km."))
            else:
                avg = Fraction(2 * D, 1) / T
                out.append(("speed-time-and-distance", "HARD", f"A {veh} covers half of a {D} km route from {city} at {v1} km/h and half at {v2} km/h in {num(T)} hours. Its average speed is:", u(avg, "km/h"), [u(Fraction(v1 + v2, 2), "km/h"), u(avg + 2, "km/h"), u(v1, "km/h")], f"Total {D} km in {num(T)} hours gives average {num(avg)} km/h."))
    # HARD speed-up saves time
    for v, pct, t0 in [(40, 25, 4), (50, 25, 5), (60, 20, 6), (45, 50, 6), (36, 20, 5), (72, 20, 5), (48, 33, 4), (55, 10, 11)]:
        t1 = Fraction(t0 * 100, 100 + pct)
        saved_min = (t0 - t1) * 60
        if not clean(saved_min) or saved_min <= 0:
            continue
        idx += 1
        veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
        name = NAMES[idx % 400].split()[0]
        kind = idx % 2
        D = v * t0
        if kind == 0:
            out.append(("speed-time-and-distance", "HARD", f"{name} normally drives from {city} at {v} km/h taking {t0} hours. Speeding up by {pct}% saves how many minutes?", u(saved_min, "minutes"), [u(saved_min + 10, "minutes"), u(saved_min - 5, "minutes"), u(t0 * 60 * pct // 100, "minutes")], f"New time = {t0} x 100/{100+pct} = {num(t1)} hours; saved = {num(saved_min)} minutes."))
        else:
            out.append(("speed-time-and-distance", "HARD", f"A {veh} route near {city} is {D} km. At {v} km/h it takes {t0} hours; driving {pct}% faster takes how long?", u(t1, "hours"), [u(t0, "hours"), u(t1 + 1, "hours"), u(Fraction(t0 * (100 - pct), 100), "hours")], f"Faster time = {t0} x 100/{100+pct} = {num(t1)} hours."))
    # HARD stoppage per hour
    for v_ex, v_in in [(60, 50), (50, 40), (72, 60), (60, 45), (80, 64), (54, 45), (90, 72), (48, 40)]:
        stop_min = (Fraction(1, v_in) - Fraction(1, v_ex)) * 60
        if not clean(stop_min) or stop_min <= 0:
            continue
        idx += 1
        veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
        out.append(("speed-time-and-distance", "HARD", f"A {veh} in {city} runs at {v_ex} km/h excluding stoppages and averages {v_in} km/h including them. Stoppage time per hour of travel is:", u(stop_min, "minutes"), [u(stop_min + 5, "minutes"), u(stop_min - 2, "minutes"), u(Fraction(60 * v_in, v_ex), "minutes")], f"Extra time per hour = 1/{v_in} - 1/{v_ex} hours = {num(stop_min)} minutes."))
    # HARD after meeting reach ends
    for v1, v2, D in [(50, 30, 160), (60, 40, 200), (45, 35, 160), (72, 48, 240), (55, 45, 200), (40, 60, 150)]:
        tm = Fraction(D, v1 + v2)
        d1 = v1 * tm; d2 = v2 * tm
        rem1 = Fraction(D - d1, v1)  # time for first to reach second's start point after meeting
        if not clean(rem1):
            continue
        idx += 1
        veh1, veh2 = vehicles[idx % 8], vehicles[(idx + 2) % 8]
        c1, c2 = CITIES[idx % len(CITIES)], CITIES[(idx + 5) % len(CITIES)]
        out.append(("speed-time-and-distance", "HARD", f"A {veh1} at {v1} km/h leaves {c1} and a {veh2} at {v2} km/h leaves {c2} ({D} km away), moving towards each other. After they meet, the first reaches {c2} in further:", u(rem1, "hours"), [u(tm, "hours"), u(Fraction(D, v1), "hours"), u(rem1 + 1, "hours")], f"They meet in {num(tm)} hours after the first covers {num(d1)} km; remaining {num(D-d1)} km at {v1} km/h takes {num(rem1)} hours."))
    # HARD find second speed from average (equal halves)
    for v1, avg in [(60, 48), (50, 40), (72, 54), (45, 36), (80, 64), (40, 32), (90, 72)]:
        # 2/v_avg = 1/v1 + 1/v2
        if 2 * v1 <= avg:
            continue
        v2 = Fraction(avg * v1, 2 * v1 - avg)
        if not clean(v2) or v2.denominator != 1 or v2 == v1:
            continue
        idx += 1
        veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
        name = NAMES[idx % 400].split()[0]
        out.append(("speed-time-and-distance", "HARD", f"{name}'s {veh} averages {avg} km/h over a {city} round trip, doing the outward leg at {v1} km/h. The return speed (equal distance) is:", u(v2, "km/h"), [u(v1, "km/h"), u(v2 + 6, "km/h"), u(avg, "km/h")], f"2/{avg} = 1/{v1} + 1/v2 gives v2 = {num(v2)} km/h."))
    # HARD delayed start catches schedule
    for v, v2, delay_h in [(40, 50, 1), (45, 60, 1), (50, 60, Fraction(1, 2)), (36, 48, Fraction(3, 2)), (60, 75, 1), (48, 64, Fraction(1, 1))]:
        # D/v = delay + D/v2 -> D = delay / (1/v - 1/v2)
        D = Fraction(delay_h) / (Fraction(1, v) - Fraction(1, v2))
        if not clean(D) or D.denominator != 1 or D > 2000:
            continue
        idx += 1
        veh = vehicles[idx % len(vehicles)]; city = CITIES[idx % len(CITIES)]
        name = NAMES[idx % 400].split()[0]
        dstr = f"{num(delay_h)} hours"
        out.append(("speed-time-and-distance", "HARD", f"{name} leaves {city} {dstr} late. Driving at {v2} km/h instead of the usual {v} km/h, the {veh} arrives on schedule. Journey distance is:", u(D, "km"), [u(D + 20, "km"), u(D - 10, "km"), u(v2 * delay_h if isinstance(delay_h, int) else D // 2, "km")], f"D/{v} = {num(delay_h)} + D/{v2} gives D = {num(D)} km."))
    return out


def main():
    existing = json.loads((OUT / "existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    registry = Registry(existing, semantic_threshold=0.93)
    print(f"existing registry rows: {len(existing)}")
    cands = age_candidates() + mixture_candidates() + alligation_candidates() + tw_candidates() + pipe_candidates() + speed_candidates()
    print(f"total candidates: {len(cands)}")
    rng = random.Random("batch3-2026")
    rng.shuffle(cands)
    counts = Counter()
    rej = Counter()
    accepted = []
    for ch, diff, text, answer, distract, expl in cands:
        if counts[(ch, diff)] >= TARGETS[(ch, diff)]:
            continue
        r = rec(ch, diff, text, answer, distract, expl, rng)
        if r is None:
            rej["rec_none"] += 1
            continue
        ans_str = r["options"][r["correct_option"]]
        issues = validate_question(ch, diff, r["question_text"], ans_str, [r["options"][k] for k in "ABCD"], r["explanation"], registry)
        if issues:
            for iss in issues:
                rej[iss.code] += 1
            continue
        registry.add(r["question_text"])
        accepted.append(r)
        counts[(ch, diff)] += 1
    accepted.sort(key=lambda r: (CHAPTERS.index(r["chapter_slug"]), DIFFS.index(r["difficulty"]), r["question_text"]))
    out_path = OUT / "generated_batch3.json"
    out_path.write_text(json.dumps(accepted, ensure_ascii=False, indent=2), encoding="utf-8")
    print("accepted", len(accepted))
    for ch in CHAPTERS:
        for d in DIFFS:
            print(ch, d, counts[(ch, d)], "/", TARGETS[(ch, d)])
    print("rejections", dict(rej.most_common(12)))


if __name__ == "__main__":
    main()
