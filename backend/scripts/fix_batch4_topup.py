"""Batch 4 fix: drop equal-ratio rows from part1/part2 and top up boat/train MEDIUM."""
from __future__ import annotations
import json, random, re, sys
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
kmh_to_ms = G.kmh_to_ms
EQ = re.compile(r"(\d+):\1\b")


def main():
    parts = {}
    for name in ("generated_batch4.json", "generated_batch4_part2.json", "generated_batch4_part3.json"):
        parts[name] = json.loads((OUT / name).read_text(encoding="utf-8"))
    dropped = 0
    for name in parts:
        before = len(parts[name])
        parts[name] = [r for r in parts[name] if not EQ.search(r["question_text"])]
        dropped += before - len(parts[name])
    print("dropped:", dropped)
    counts = Counter()
    for rows in parts.values():
        for r in rows:
            counts[(r["chapter_slug"], r["difficulty"])] += 1
    deficits = {k: TARGETS[k] - counts[k] for k in TARGETS if counts[k] < TARGETS[k]}
    print("deficits:", deficits)
    for name, rows in parts.items():
        (OUT / name).write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    out = []
    idx = 500000
    boats = ["ferry", "motorboat", "rowboat", "launch", "canoe"]
    # boat MEDIUM replacements: ratio a:b (skip any text matching EQ), time-difference distance
    for a in range(6, 25):
        for b in range(1, 9):
            if a <= b:
                continue
            for td in (2, 3, 4, 5, 6, 7):
                tu = Fraction(td * (a + b), a - b)
                if not clean(tu):
                    continue
                idx += 1
                bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
                txt = f"On a river near {city}, the ratio of a {bt}'s still-water speed to the current speed is {a}:{b}. Downstream over a fixed stretch it takes {td} hours. Returning upstream over the same stretch takes:"
                if EQ.search(txt):
                    continue
                out.append(("boat-and-stream", "MEDIUM", txt, u(tu, "hours"), [u(td, "hours"), u(tu + 1, "hours"), u(Fraction(td * (a - b), a + b), "hours")], f"Upstream time = {td} x ({a}+{b})/({a}-{b}) = {num(tu)} hours."))
    for s, c in [(22, 6), (26, 8), (17, 4), (28, 6), (19, 5), (33, 9)]:
        for D in (132, 176, 220, 264, 154, 198):
            dt = Fraction(D, s - c) - Fraction(D, s + c)
            if not clean(dt) or dt.denominator != 1:
                continue
            idx += 1
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            txt = f"A {bt} (still-water {s} km/h) on the {city} river (current {c} km/h) takes {num(dt)} hours longer going upstream than downstream over a certain distance. The distance (km) is:"
            if EQ.search(txt):
                continue
            out.append(("boat-and-stream", "MEDIUM", txt, u(D, "km"), [u(D + 22, "km"), u(D - 22, "km"), u(s * dt if dt.denominator == 1 else D - 11, "km")], f"D/({s}-{c}) - D/({s}+{c}) = {num(dt)} hours gives D = {D} km."))
    # train MEDIUM replacements: stations meeting with unequal ratio, opposite crossing
    ttypes = ["Express train", "Passenger train", "Superfast train", "Intercity train"]
    for D in (260, 340, 420, 500, 560, 640, 760, 840):
        for p, q in [(2, 3), (3, 5), (4, 5), (3, 2), (5, 3), (5, 4)]:
            for T in (4, 5, 6, 8, 10):
                ssum = Fraction(D, T)
                if ssum.denominator != 1:
                    continue
                v1 = ssum * p / (p + q); v2 = ssum - v1
                if v1.denominator != 1 or v2.denominator != 1:
                    continue
                idx += 1
                c1, c2 = CITIES[idx % len(CITIES)], CITIES[(idx + 4) % len(CITIES)]
                txt = f"Stations {c1} and {c2} are {D} km apart. Trains leaving simultaneously towards each other meet after {T} hours, their speeds being in the ratio {p}:{q}. Speed of the train from {c1} (km/h) is:"
                if EQ.search(txt):
                    continue
                out.append(("train", "MEDIUM", txt, u(v1, "km/h"), [u(v2, "km/h"), u(v1 + 10, "km/h"), u(ssum / 2, "km/h")], f"Speeds sum to {D}/{T} = {num(ssum)} km/h in ratio {p}:{q}; first = {num(v1)} km/h."))
    for v2 in (48, 57, 66, 75, 84, 99):
        for L1, L2 in [(210, 270), (260, 340), (190, 290), (320, 280), (240, 330)]:
            for v1 in (63, 81, 99, 54, 72, 90):
                t = Fraction(L1 + L2) / kmh_to_ms(v1 + v2)
                if not clean(t):
                    continue
                idx += 1
                tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
                txt = f"Near {city}, a {L1} m {tt.lower()} completely crosses an oncoming {L2} m train travelling at {v2} km/h in {num(t)} seconds. The first train's speed (km/h) is:"
                if EQ.search(txt):
                    continue
                out.append(("train", "MEDIUM", txt, u(v1, "km/h"), [u(v2, "km/h"), u(v1 - 12, "km/h") if v1 > 12 else u(v1 + 6, "km/h"), u(v1 + 12, "km/h")], f"Relative speed = ({L1}+{L2})/{num(t)} m/s, giving first train {v1} km/h."))
    # accept
    existing = json.loads((OUT / "existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    registry = Registry(existing, semantic_threshold=0.93)
    for rows in parts.values():
        for r in rows:
            registry.add(r["question_text"])
    rng = random.Random("batch4-topup")
    rng.shuffle(out)
    accepted = []; rej = Counter()
    for ch, diff, text, ans, distract, expl in out:
        if counts[(ch, diff)] >= TARGETS[(ch, diff)]:
            continue
        r = rec(ch, diff, text, ans, distract, expl, rng)
        if r is None:
            rej["rec_none"] += 1; continue
        if EQ.search(r["question_text"]):
            rej["equal_ratio"] += 1; continue
        issues = validate_question(ch, diff, r["question_text"], r["options"][r["correct_option"]], [r["options"][k] for k in "ABCD"], r["explanation"], registry)
        if issues:
            for iss in issues: rej[iss.code] += 1
            continue
        registry.add(r["question_text"]); accepted.append(r); counts[(ch, diff)] += 1
    (OUT / "generated_batch4_part4.json").write_text(json.dumps(accepted, ensure_ascii=False, indent=2), encoding="utf-8")
    print("topup added", len(accepted))
    for k in sorted(deficits):
        print(k, counts[k], "/", TARGETS[k])
    print("rejections", dict(rej.most_common(10)))


if __name__ == "__main__":
    main()
