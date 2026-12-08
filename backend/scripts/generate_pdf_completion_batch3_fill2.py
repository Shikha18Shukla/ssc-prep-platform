"""Batch 3 fill2: Pipe & Cistern MEDIUM only (remaining 12)."""
from __future__ import annotations
import json, random, sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import generate_pdf_completion_batch3 as G  # noqa: E402
from arithmetic_completion_validate import Registry, validate_question  # noqa: E402

OUT = G.OUT; TARGETS = G.TARGETS
num, money, clean, frac_str, u, rec = G.num, G.money, G.clean, G.frac_str, G.u, G.rec
NAMES, CITIES = G.NAMES, G.CITIES


def cands():
    out = []
    idx = 40000
    # partially-filled tank, inlet+outlet net
    for fill_frac in (Fraction(1, 4), Fraction(1, 3), Fraction(1, 2), Fraction(2, 5), Fraction(3, 8)):
        for a in range(4, 31):
            for b in range(a + 3, 61, 3):
                net = Fraction(1, a) - Fraction(1, b)
                if net <= 0:
                    continue
                ans = (1 - fill_frac) / net
                if not clean(ans):
                    continue
                idx += 1
                if idx % 4:
                    continue
                city = CITIES[idx % len(CITIES)]
                vessel = ["sump", "reservoir", "cistern", "tank"][idx % 4]
                out.append(("pipe-and-cistern", "MEDIUM", f"A {city} {vessel} is already {frac_str(fill_frac)} full. An inlet fills it alone in {a} hours and an outlet empties it alone in {b} hours. With both open, time to fill it completely is:", u(ans, "hours"), [u(ans + 1, "hours"), u(a, "hours"), u(Fraction(1) / net, "hours")], f"Remaining {frac_str(1-fill_frac)} at net rate 1/{a}-1/{b} takes {num(ans)} hours."))
    # litres-per-minute single & paired pipes (minutes answers)
    for r1 in (30, 40, 50, 60, 75, 80, 90, 100, 120, 150):
        for r2 in (20, 30, 45, 60, 70, 90):
            net = r1 + r2
            for C in (900, 1200, 1800, 2400, 3000, 3600, 4500):
                ans = Fraction(C, net)
                if not clean(ans) or ans.denominator != 1:
                    continue
                idx += 1
                if idx % 3:
                    continue
                city = CITIES[idx % len(CITIES)]
                out.append(("pipe-and-cistern", "MEDIUM", f"In {city}, taps running at {r1} litres/minute and {r2} litres/minute fill a {C}-litre tank together. Time taken is:", u(ans, "minutes"), [u(ans + 5, "minutes"), u(Fraction(C, r1), "minutes"), u(ans - 5, "minutes")], f"Combined {r1}+{r2} = {net} litres/minute; time = {C}/{net} = {num(ans)} minutes."))
    # seepage (leak) with two inlets
    for a, b, lk in [(10, 15, 30), (12, 18, 36), (8, 12, 24), (15, 20, 60), (6, 12, 18), (20, 30, 60), (9, 18, 36), (16, 24, 48)]:
        net = Fraction(1, a) + Fraction(1, b) - Fraction(1, lk)
        if net <= 0:
            continue
        ans = 1 / net
        if not clean(ans):
            continue
        for rep in range(3):
            idx += 1
            city = CITIES[idx % len(CITIES)]
            out.append(("pipe-and-cistern", "MEDIUM", f"In {city}, two inlets fill a tank in {a} hours and {b} hours, but seepage alone would empty it in {lk} hours. With seepage present, filling time from empty is:", u(ans, "hours"), [u(Fraction(a * b, a + b), "hours"), u(ans + 1, "hours"), u(lk, "hours")], f"Net rate 1/{a}+1/{b}-1/{lk} fills in {num(ans)} hours."))
    # alternate two inlets (medium-labelled simple cycle)
    for a, b in [(8, 12), (10, 20), (12, 24), (15, 30), (9, 18), (20, 40), (14, 28), (16, 32)]:
        rates = [Fraction(1, a), Fraction(1, b)]
        done = Fraction(0); hour = 0; ans = None
        while hour < 400:
            r = rates[hour % 2]
            if done + r >= 1:
                ans = Fraction(hour) + (1 - done) / r
                break
            done += r; hour += 1
        if ans is None or not clean(ans):
            continue
        idx += 1
        city = CITIES[idx % len(CITIES)]
        out.append(("pipe-and-cistern", "MEDIUM", f"In {city}, two inlets taking {a} hours and {b} hours alone are used in turns, one hour each, starting with the {a}-hour pipe. The empty tank fills in:", u(ans, "hours"), [u(Fraction(a * b, a + b), "hours"), u(ans + 1, "hours"), u(a, "hours")], f"Alternating hourly inflows 1/{a} and 1/{b} fill in {num(ans)} hours."))
    # volume delivered by combined pipes in given time
    for a, b, t in [(10, 15, 6), (12, 24, 8), (8, 16, 4), (15, 30, 10), (20, 60, 15), (9, 18, 6)]:
        for C in (300, 600, 900, 1200):
            vol = (Fraction(1, a) + Fraction(1, b)) * t * C
            if not clean(vol) or vol.denominator != 1:
                continue
            idx += 1
            city = CITIES[idx % len(CITIES)]
            out.append(("pipe-and-cistern", "MEDIUM", f"A {C}-litre tank in {city} has inlets filling it alone in {a} hours and {b} hours. Volume added in {t} hours with both open is:", u(vol, "litres"), [u(C, "litres"), u(vol + 100, "litres"), u(Fraction(C * t, a), "litres")], f"Combined rate is 1/{a}+1/{b} of tank/hour; in {t} hours = {num(vol)} litres."))
    # inlet alone vs together with second inlet -> second alone time
    for a in range(8, 41):
        for T in range(4, a):
            idx += 1
            if idx % 6:
                continue
            # together T, first alone a -> second b: 1/b = 1/T - 1/a
            rb = Fraction(1, T) - Fraction(1, a)
            if rb <= 0:
                continue
            b = 1 / rb
            if b.denominator != 1:
                continue
            city = CITIES[idx % len(CITIES)]
            out.append(("pipe-and-cistern", "MEDIUM", f"In {city}, two inlets together fill a tank in {T} hours; one of them alone fills it in {a} hours. The other inlet alone needs:", u(b, "hours"), [u(a, "hours"), u(b + 1, "hours"), u(T, "hours")], f"Second rate = 1/{T}-1/{a} = 1/{num(b)}; time = {num(b)} hours."))
    return out


def main():
    existing = json.loads((OUT / "existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    registry = Registry(existing, semantic_threshold=0.93)
    counts = Counter()
    for name in ("generated_batch3.json", "generated_batch3_part2.json"):
        for r in json.loads((OUT / name).read_text(encoding="utf-8")):
            registry.add(r["question_text"])
            counts[(r["chapter_slug"], r["difficulty"])] += 1
    print("before fill2 pipe MEDIUM:", counts[("pipe-and-cistern", "MEDIUM")])
    cs = cands()
    print("candidates:", len(cs))
    rng = random.Random("batch3-fill2")
    rng.shuffle(cs)
    accepted = []
    rej = Counter()
    for ch, diff, text, ans, distract, expl in cs:
        if counts[(ch, diff)] >= TARGETS[(ch, diff)]:
            continue
        r = rec(ch, diff, text, ans, distract, expl, rng)
        if r is None:
            rej["rec_none"] += 1
            continue
        issues = validate_question(ch, diff, r["question_text"], r["options"][r["correct_option"]], [r["options"][k] for k in "ABCD"], r["explanation"], r and registry)
        if issues:
            for iss in issues:
                rej[iss.code] += 1
            continue
        registry.add(r["question_text"])
        accepted.append(r)
        counts[(ch, diff)] += 1
    (OUT / "generated_batch3_part3.json").write_text(json.dumps(accepted, ensure_ascii=False, indent=2), encoding="utf-8")
    print("fill2 added", len(accepted), "pipe MEDIUM now", counts[("pipe-and-cistern", "MEDIUM")])
    print("rejections", dict(rej.most_common(10)))


if __name__ == "__main__":
    main()
