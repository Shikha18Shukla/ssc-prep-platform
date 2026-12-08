"""Clean batch3 part1 (drop equal-ratio rows, fix ':?' endings) and top up affected cells."""
from __future__ import annotations
import json, random, re, sys
from collections import Counter
from fractions import Fraction
from math import gcd
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import generate_pdf_completion_batch3 as G  # noqa: E402
from arithmetic_completion_validate import Registry, validate_question  # noqa: E402

OUT = G.OUT; TARGETS = G.TARGETS
num, money, clean, frac_str, u, rec = G.num, G.money, G.clean, G.frac_str, G.u, G.rec
NAMES, CITIES = G.NAMES, G.CITIES


def polish(text: str) -> str:
    t = text.strip()
    while t.endswith(":?"):
        t = t[:-2] + "?"
    while t.endswith(".?"):
        t = t[:-2] + "?"
    if not t.endswith("?"):
        t = t.rstrip(":.") + "?"
    t = re.sub(r"\s+\?", "?", t)
    return t


def main():
    parts = {}
    for name in ("generated_batch3.json", "generated_batch3_part2.json", "generated_batch3_part3.json"):
        parts[name] = json.loads((OUT / name).read_text(encoding="utf-8"))
    p1 = parts["generated_batch3.json"]
    dropped = [r for r in p1 if re.search(r"(\d+):\1\b", r["question_text"])]
    p1 = [r for r in p1 if not re.search(r"(\d+):\1\b", r["question_text"])]
    print("dropped equal-ratio rows:", len(dropped), Counter((r["chapter_slug"], r["difficulty"]) for r in dropped))
    for rows in parts.values():
        for r in rows:
            r["question_text"] = polish(r["question_text"])
    p1 = [r for r in p1 if not re.search(r"(\d+):\1\b", r["question_text"])]
    parts["generated_batch3.json"] = p1
    counts = Counter()
    for rows in parts.values():
        for r in rows:
            counts[(r["chapter_slug"], r["difficulty"])] += 1
    deficits = {k: TARGETS[k] - counts[k] for k in TARGETS if counts[k] < TARGETS[k]}
    print("deficits:", deficits)
    for name, rows in parts.items():
        (OUT / name).write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    # Top-up candidates
    out = []
    idx = 70000
    liquids = [("milk", "water"), ("acid", "water"), ("alcohol", "water"), ("petrol", "kerosene"),
               ("juice", "water"), ("syrup", "water"), ("chemical", "solvent"), ("oil", "kerosene")]
    vessels = ["drum", "cask", "tank", "container", "vessel", "jar", "barrel", "bottle"]
    # mixture MEDIUM replacements: add/remove component (a != b, delta keeps unequal), mix two vessels unequal, single replacement
    for a in range(1, 8):
        for b in range(1, 8):
            if a == b:
                continue
            for k in (3, 4, 5, 6, 8, 10, 12):
                for delta in (1, 2, 3):
                    idx += 1
                    l1, l2 = liquids[idx % len(liquids)]
                    vessel = vessels[idx % len(vessels)]; city = CITIES[idx % len(CITIES)]
                    w = delta * k
                    kind = idx % 4
                    if kind == 0:
                        out.append(("mixture", "MEDIUM", f"A {vessel} at a {city} plant holds {l1} and {l2} as {a}:{b}. Topping up with {w} litres of {l2} makes the ratio {a}:{b+delta}. Initially the {l1} measured:", u(a * k, "litres"), [u(b * k, "litres"), u((a + b) * k, "litres"), u(a * k + w, "litres")], f"Let {l1} = {a}x; new {l2} pairing gives x = {k}; initial {l1} = {a*k} litres."))
                    elif kind == 1:
                        if b <= delta or b - delta == a:
                            continue
                        out.append(("mixture", "MEDIUM", f"In {city}, a {vessel} of {l1}-{l2} at {a}:{b} loses {w} litres of {l2}, leaving ratio {a}:{b-delta}. The {l1} present at the start was:", u(a * k, "litres"), [u(b * k, "litres"), u((a + b) * k, "litres"), u(a * k - w, "litres")], f"Quantities {a}x,{b}x with draw-off {w} litres give x = {k}; start {l1} = {a*k} litres."))
                    elif kind == 2:
                        V = (a + b) * k
                        out.append(("mixture", "MEDIUM", f"A {V}-litre {vessel} in {city} contains {l1} and {l2} in ratio {a}:{b}. After pouring in {w} litres of pure {l1}, the {l2} volume is:", u(b * k, "litres"), [u(a * k + w, "litres"), u(V + w, "litres"), u(b * k + w, "litres")], f"{l2.capitalize()} unchanged = {b}/({a+b}) x {V} = {b*k} litres."))
                    else:
                        if V0 := ((a + b) * k):
                            pass
                        V = (a + b) * k
                        out.append(("mixture", "MEDIUM", f"In {city}, {l1} and {l2} stand at {a}:{b} in a {vessel}. Drawing off {w} litres of {l2} changes the mix to {a}:{b+delta} if instead {l2} is added; the original total was:", u(V, "litres"), [u(a * k, "litres"), u(b * k, "litres"), u(V + w, "litres")], f"Unit x = {k} from the {w}-litre change; original total = ({a}+{b})x{k} = {V} litres."))
    # mix two vessels, unequal ratios & unequal combined
    for a in range(1, 7):
        for b in range(1, 7):
            if a == b:
                continue
            for c in range(1, 7):
                for d in range(1, 7):
                    if c == d or (a, b) == (c, d):
                        continue
                    for k1, k2 in ((3, 5), (4, 6), (5, 4), (6, 3)):
                        idx += 1
                        A1, B1, A2, B2 = a * k1, b * k1, c * k2, d * k2
                        if A1 + A2 == B1 + B2:
                            continue
                        l1, l2 = liquids[idx % len(liquids)]
                        city = CITIES[idx % len(CITIES)]
                        if idx % 2:
                            g = gcd(A1 + A2, B1 + B2); r1, r2 = (A1 + A2) // g, (B1 + B2) // g
                            out.append(("mixture", "MEDIUM", f"Vessel P in {city} ({a}:{b}, {A1+B1} L of {l1}-{l2}) is emptied into vessel Q ({c}:{d}, {A2+B2} L). The combined {l1}:{l2} ratio is:", f"{r1}:{r2}", [f"{a}:{b}", f"{c}:{d}", f"{r1+1}:{r2}"], f"{l1.capitalize()} = {A1+A2} L, {l2} = {B1+B2} L; ratio = {r1}:{r2}."))
                        else:
                            out.append(("mixture", "MEDIUM", f"In {city}, {A1+B1} litres at {a}:{b} and {A2+B2} litres at {c}:{d} of the same {l1}-{l2} pair are combined. Total {l1} obtained is:", u(A1 + A2, "litres"), [u(B1 + B2, "litres"), u(A1 + B1 + A2 + B2, "litres"), u(A1 + A2 + 2, "litres")], f"{l1.capitalize()} = {A1} + {A2} = {A1+A2} litres."))
    # mixture HARD replacements: repeated replacement new params + three vessels unequal ratios
    for V, r, n in [(150, 30, 2), (90, 30, 3), (160, 40, 2), (75, 15, 3), (250, 50, 2), (120, 40, 2), (200, 25, 3), (80, 40, 2), (300, 60, 2), (140, 35, 2)]:
        pure = Fraction(V) * Fraction(V - r, V) ** n
        if not clean(pure):
            continue
        for li in range(5):
            idx += 1
            l1, l2 = liquids[(idx + li) % len(liquids)]
            city = CITIES[(idx + li) % len(CITIES)]; vessel = vessels[(idx + li) % len(vessels)]
            kind = (idx + li) % 2
            if kind == 0:
                out.append(("mixture", "HARD", f"A {V}-litre {vessel} at a {city} plant is pure {l1}. Repeatedly, {r} litres are taken out and {l2} put back, {n} times in all. Pure {l1} remaining is:", u(pure, "litres"), [u(V - n * r, "litres"), u(V - r, "litres"), u(pure + r, "litres")], f"Remaining pure = {V} x ({V-r}/{V})^{n} = {num(pure)} litres."))
            else:
                out.append(("mixture", "HARD", f"In {city}, {n} successive {r}-litre replacements of a {V}-litre pure {l1} stock by {l2} leave how many litres of {l1}?", u(pure, "litres"), [u(V - r * n, "litres"), u(pure + 1, "litres"), u(Fraction(V - r), "litres")], f"Pure left = {V} x ({V-r}/{V})^{n} = {num(pure)} litres."))
    for a, b, c, d, e, f in [(1, 3, 2, 3, 1, 2), (2, 3, 1, 4, 3, 5), (1, 2, 3, 4, 2, 5), (3, 1, 2, 5, 1, 4), (2, 5, 1, 3, 4, 1), (1, 4, 3, 2, 2, 1)]:
        for k in (4, 5, 6):
            idx += 1
            l1, l2 = liquids[idx % len(liquids)]
            city = CITIES[idx % len(CITIES)]
            A = a * k + c * k + e * k; B = b * k + d * k + f * k
            if A == B:
                continue
            out.append(("mixture", "HARD", f"In {city}, three stocks of {l1}-{l2} at {a}:{b} ({(a+b)*k} L), {c}:{d} ({(c+d)*k} L) and {e}:{f} ({(e+f)*k} L) are pooled. Pooled {l1} quantity is:", u(A, "litres"), [u(B, "litres"), u(A + B, "litres"), u(A + 2, "litres")], f"{l1.capitalize()} parts {a*k}+{c*k}+{e*k} = {A} litres."))
    # alligation MEDIUM replacement: quantities mean price, unequal ratios
    goods = ["tea", "rice", "coffee", "sugar", "pulses", "spices"]
    for p1 in range(30, 111, 10):
        for p2 in range(p1 + 20, p1 + 81, 10):
            for q1, q2 in ((6, 4), (8, 6), (15, 5), (10, 15), (12, 8), (9, 6), (20, 12)):
                mean = Fraction(p1 * q1 + p2 * q2, q1 + q2)
                if not clean(mean):
                    continue
                idx += 1
                good = goods[idx % len(goods)]; city = CITIES[idx % len(CITIES)]
                out.append(("alligation", "MEDIUM", f"In {city}, {q1} kg of {good} priced Rs {p1}/kg is blended with {q2} kg priced Rs {p2}/kg. Mean price of the blend per kg is:", money(mean), [money(p1), money(p2), money(mean + 5)], f"Mean = ({q1}x{p1}+{q2}x{p2})/{q1+q2} = Rs {num(mean)} per kg."))
    # accept
    existing = json.loads((OUT / "existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    registry = Registry(existing, semantic_threshold=0.93)
    for rows in parts.values():
        for r in rows:
            registry.add(r["question_text"])
    rng = random.Random("batch3-topup")
    rng.shuffle(out)
    accepted = []
    rej = Counter()
    for ch, diff, text, ans, distract, expl in out:
        if counts[(ch, diff)] >= TARGETS[(ch, diff)]:
            continue
        r = rec(ch, diff, polish(text), ans, distract, expl, rng)
        if r is None:
            rej["rec_none"] += 1
            continue
        if re.search(r"(\d+):\1\b", r["question_text"]):
            rej["equal_ratio"] += 1
            continue
        issues = validate_question(ch, diff, r["question_text"], r["options"][r["correct_option"]], [r["options"][k] for k in "ABCD"], r["explanation"], registry)
        if issues:
            for iss in issues:
                rej[iss.code] += 1
            continue
        registry.add(r["question_text"])
        accepted.append(r)
        counts[(ch, diff)] += 1
    (OUT / "generated_batch3_part4.json").write_text(json.dumps(accepted, ensure_ascii=False, indent=2), encoding="utf-8")
    print("topup added", len(accepted))
    for k in sorted(deficits):
        print(k, counts[k], "/", TARGETS[k])
    print("rejections", dict(rej.most_common(10)))


if __name__ == "__main__":
    main()
