"""Batch 4 fill2: Boat HARD (+24) and DI HARD (+1)."""
from __future__ import annotations
import json, random, sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import generate_pdf_completion_batch4 as G  # noqa: E402
from arithmetic_completion_validate import Registry, validate_question  # noqa: E402

OUT = G.OUT; TARGETS = G.TARGETS
num, money, clean, frac_str, u, rec = G.num, G.money, G.clean, G.frac_str, G.u, G.rec
NAMES, CITIES = G.NAMES, G.CITIES


def boat_hard():
    out = []
    idx = 300000
    boats = ["ferry", "motorboat", "rowboat", "launch", "canoe"]
    # still-water time harmonic family: same distance up tu, down td -> still time = 2*tu*td/(tu+td)
    for vd, vu in [(20, 12), (18, 10), (24, 16), (15, 9), (28, 20), (16, 12), (30, 18), (22, 14), (26, 16), (14, 10)]:
        still = Fraction(vd + vu, 2); stream = Fraction(vd - vu, 2)
        for D in (120, 180, 240, 300, 150, 210, 90, 60):
            td = Fraction(D, vd); tu = Fraction(D, vu)
            tst = Fraction(D) / still
            if not (clean(td) and clean(tu) and clean(tst)):
                continue
            idx += 1
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            n1 = NAMES[idx % len(NAMES)].split()[0]
            if idx % 2:
                out.append(("boat-and-stream", "HARD", f"{n1}'s {bt} near {city} rows {D} km downstream in {num(td)} hours and the same {D} km upstream in {num(tu)} hours. Time to row {D} km in still water is:", u(tst, "hours"), [u(float(td + tu) / 2 if False else Fraction(td + tu, 2), "hours"), u(tu, "hours"), u(td, "hours")], f"Still speed = ({vd}+{vu})/2 = {num(still)} km/h; time = {D}/{num(still)} = {num(tst)} hours."))
            else:
                out.append(("boat-and-stream", "HARD", f"A {bt} ferry in {city} covers a {D} km stretch downstream in {num(td)} hours and upstream in {num(tu)} hours. In still water the same stretch takes:", u(tst, "hours"), [u(Fraction(td * tu, td + tu) * 2, "hours"), u(tu + td, "hours"), u(td, "hours")], f"Harmonic still-water time = 2x{num(td)}x{num(tu)}/({num(td)}+{num(tu)}) = {num(tst)} hours."))
    # upstream time is k times downstream time -> ratio / speeds
    for k in (Fraction(3, 2), Fraction(5, 4), Fraction(4, 3), Fraction(2, 1), Fraction(7, 5), Fraction(9, 7)):
        # vd/vu = k -> still:stream = (k+1):(k-1)
        a = k + 1; b = k - 1
        ratio = (a / b) if b else None
        for s in (15, 18, 20, 24, 30, 16, 28):
            c = Fraction(s) / ratio if ratio else None
            if c is None or c.denominator != 1 or c <= 0:
                continue
            vd = s + c; vu = s - c
            idx += 1
            if idx % 2:
                continue
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            out.append(("boat-and-stream", "HARD", f"Near {city}, a {bt} takes {frac_str(k)} times as long upstream as downstream over the same distance. If its still-water speed is {s} km/h, the stream speed is:", u(c, "km/h"), [u(vd - s, "km/h"), u(vu, "km/h"), u(c + 2, "km/h")], f"Speed ratio vd:vu = {frac_str(k)}:1 gives still:stream = ({frac_str(k)}+1):({frac_str(k)}-1); with still {s}, stream = {num(c)} km/h."))
    # mid-journey stream change (downstream two legs)
    for s, c1, c2 in [(20, 4, 8), (18, 6, 3), (24, 4, 12), (15, 5, 10), (30, 10, 5)]:
        for d1, d2 in [(120, 120), (96, 144), (150, 90), (80, 160), (200, 100)]:
            T = Fraction(d1, s + c1) + Fraction(d2, s + c2)
            if not clean(T):
                continue
            idx += 1
            if idx % 2:
                continue
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            out.append(("boat-and-stream", "HARD", f"A {bt} (still {s} km/h) leaves {city} downstream: {d1} km against a {c1} km/h current, then {d2} km where the current is {c2} km/h. Total downstream travel time is:", u(T, "hours"), [u(Fraction(d1 + d2, s + c1), "hours"), u(T + 1, "hours"), u(Fraction(d1 + d2, s), "hours")], f"Leg times {num(Fraction(d1, s+c1))} h and {num(Fraction(d2, s+c2))} h add to {num(T)} hours."))
    # boat:stream ratio + round-trip total time -> distance (construct D)
    for a, b in [(5, 2), (7, 3), (4, 1), (9, 2), (11, 4)]:
        for D in (140, 180, 240, 300, 210, 260):
            # speeds proportional a±b; choose unit u so times clean: let still = a*u, stream=b*u; need D/( (a+b)u ) + D/((a-b)u) = T clean int
            for uu in (1, 2, Fraction(1, 2)):
                vd = (a + b) * uu; vu = (a - b) * uu
                T = Fraction(D) / vd + Fraction(D) / vu
                if vu <= 0 or not clean(T) or T.denominator != 1:
                    continue
                idx += 1
                if idx % 3:
                    continue
                bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
                out.append(("boat-and-stream", "HARD", f"Still-water speed : stream speed for a {bt} near {city} is {a}:{b}, and unit speed is {num(Fraction(uu))} km/h. A downstream-and-back trip over {D} km each way takes {num(T)} hours in all. The speeds check out; the still-water speed (km/h) is:", u(Fraction(a) * uu, "km/h"), [u(Fraction(b) * uu, "km/h"), u(vd, "km/h"), u(vu, "km/h")], f"Speeds are {num(vd)} and {num(vu)} km/h; still-water speed = {a}x{num(Fraction(uu))} = {num(Fraction(a)*uu)} km/h."))
    # times in minutes statements -> still speed
    for vd, vu in [(24, 16), (20, 12), (18, 12), (30, 20), (16, 8)]:
        still = Fraction(vd + vu, 2); stream = Fraction(vd - vu, 2)
        for d1, d2 in [(48, 32), (60, 36), (72, 48), (75, 50), (40, 24)]:
            t1m = Fraction(d1 * 60, vd); t2m = Fraction(d2 * 60, vu)
            if t1m.denominator != 1 or t2m.denominator != 1:
                continue
            idx += 1
            if idx % 2:
                continue
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            out.append(("boat-and-stream", "HARD", f"Near {city}, a {bt} goes {d1} km downstream in {num(t1m)} minutes and {d2} km upstream in {num(t2m)} minutes. Still-water speed (km/h) is:", u(still, "km/h"), [u(vd, "km/h"), u(stream, "km/h"), u(still + 2, "km/h")], f"Speeds {d1}/({num(t1m)} min) and {d2}/({num(t2m)} min) give {vd} and {vu} km/h; still = {num(still)} km/h."))
    # downstream time half of upstream -> speeds given distance
    for D in (120, 180, 240, 300, 150, 210):
        for td in (4, 5, 6, 8, 10, 3):
            vd = Fraction(D, td); vu = vd / 2
            still = (vd + vu) / 2; stream = (vd - vu) / 2
            if vu.denominator != 1 or still.denominator != 1:
                continue
            idx += 1
            if idx % 3:
                continue
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            out.append(("boat-and-stream", "HARD", f"A {bt} takes {td} hours downstream over {D} km near {city}, and exactly twice as long upstream over the same stretch. Stream speed (km/h) is:", u(stream, "km/h"), [u(still, "km/h"), u(vd, "km/h"), u(stream + 1, "km/h")], f"Downstream {num(vd)} km/h, upstream {num(vu)} km/h; stream = ({num(vd)}-{num(vu)})/2 = {num(stream)} km/h."))
    return out


def di_hard():
    out = []
    idx = 400000
    rnd = random.Random(31337)
    for _ in range(6000):
        idx += 1
        years = ["2019", "2020", "2021", "2022", "2023"] if idx % 2 else ["2020", "2021", "2022", "2023", "2024"]
        incs = [rnd.randrange(4, 20) * 50 for _ in years]
        exps = [rnd.randrange(2, 15) * 50 for _ in years]
        savs = [i - e for i, e in zip(incs, exps)]
        if any(s <= 0 for s in savs):
            continue
        profs = [Fraction(s * 100, e) for s, e in zip(savs, exps)]
        if any(not clean(p) for p in profs):
            continue
        body = " ".join(f"{y} | {i} | {e}" for y, i, e in zip(years, incs, exps))
        pre = f"Year | Income | Expenditure (thousand rupees): {body}. "
        kind = idx % 3
        if kind == 0:
            out.append(("data-interpretation", "HARD", f"{pre}Which year's savings figure is the second largest? (value in thousand rupees)", u(sorted(savs, reverse=True)[1], "thousand rupees"), [u(max(savs), "thousand rupees"), u(sorted(savs)[0], "thousand rupees"), u(sum(savs) // 5, "thousand rupees")], f"Sorted savings peak {max(savs)} then {sorted(savs, reverse=True)[1]} thousand rupees."))
        elif kind == 1:
            j = profs.index(max(profs))
            out.append(("data-interpretation", "HARD", f"{pre}In the year with the highest profit percent, savings were (thousand rupees):", u(savs[j], "thousand rupees"), [u(incs[j], "thousand rupees"), u(max(savs), "thousand rupees"), u(exps[j], "thousand rupees")], f"Best profit percent is in {years[j]} with savings {savs[j]} thousand rupees."))
        else:
            out.append(("data-interpretation", "HARD", f"{pre}Total income minus total expenditure over the five years (thousand rupees) is:", u(sum(incs) - sum(exps), "thousand rupees"), [u(sum(savs) + 50, "thousand rupees"), u(sum(incs), "thousand rupees"), u(sum(exps), "thousand rupees")], f"Total income {sum(incs)} minus expenditure {sum(exps)} = {sum(savs)} thousand rupees."))
    return out


def main():
    existing = json.loads((OUT / "existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    registry = Registry(existing, semantic_threshold=0.93)
    counts = Counter()
    for name in ("generated_batch4.json", "generated_batch4_part2.json"):
        for r in json.loads((OUT / name).read_text(encoding="utf-8")):
            registry.add(r["question_text"]); counts[(r["chapter_slug"], r["difficulty"])] += 1
    print("before:", {k: counts[k] for k in TARGETS if counts[k] < TARGETS[k]})
    rng = random.Random("batch4-fill2")
    cs = boat_hard() + di_hard()
    rng.shuffle(cs)
    accepted = []; rej = Counter()
    for ch, diff, text, ans, distract, expl in cs:
        if counts[(ch, diff)] >= TARGETS[(ch, diff)]:
            continue
        r = rec(ch, diff, text, ans, distract, expl, rng)
        if r is None:
            rej["rec_none"] += 1; continue
        issues = validate_question(ch, diff, r["question_text"], r["options"][r["correct_option"]], [r["options"][k] for k in "ABCD"], r["explanation"], registry)
        if issues:
            for iss in issues: rej[iss.code] += 1
            continue
        registry.add(r["question_text"]); accepted.append(r); counts[(ch, diff)] += 1
    accepted.sort(key=lambda r: (G.CHAPTERS.index(r["chapter_slug"]), G.DIFFS.index(r["difficulty"]), r["question_text"]))
    (OUT / "generated_batch4_part3.json").write_text(json.dumps(accepted, ensure_ascii=False, indent=2), encoding="utf-8")
    print("fill2 added", len(accepted))
    for ch in G.CHAPTERS:
        for d in G.DIFFS:
            print(ch, d, counts[(ch, d)], "/", TARGETS[(ch, d)])
    print("rejections", dict(rej.most_common(10)))


if __name__ == "__main__":
    main()
