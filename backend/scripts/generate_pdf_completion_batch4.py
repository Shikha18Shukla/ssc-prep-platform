"""Batch 4 generator: Train / Boat & Stream / Data Interpretation / Race originals.

All answers computed with exact Fractions; non-clean values filtered in recipes.
DI questions are self-contained embedded datasets (existing text architecture, no schema change).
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
CHAPTERS = ["train", "boat-and-stream", "data-interpretation", "race"]
DIFFS = ["EASY", "MEDIUM", "HARD"]
TARGETS = {}
for _ch in CHAPTERS:
    for _d in DIFFS:
        TARGETS[(_ch, _d)] = 69 if (_ch, _d) == ("race", "HARD") else 70
SRC = {
    "train": "Original: Batch 4 Train pattern (YouTube: RBE TSD CHSL 2024, Singh GQ, Adda247 Train MCQs) with recomputed answer.",
    "boat-and-stream": "Original: Batch 4 Boat & Stream pattern (PDF/YouTube: RBE CGL 2023 Boat, Pinnacle, Adda247) with recomputed answer.",
    "data-interpretation": "Original: Batch 4 DI pattern (PDF/YouTube: RBE DI type-wise, Singh CGL Pre 2024 DI) with recomputed answer.",
    "race": "Original: Batch 4 Race pattern (PDF/YouTube: RBE linear+circular Race, Singh Race best questions) with recomputed answer.",
}
NAMES = ["Aarav Sharma","Aditi Verma","Akash Patel","Ananya Khan","Arjun Reddy","Asha Nair","Bala Gupta","Bina Singh","Chirag Iyer","Divya Rao","Farhan Kaur","Gauri Mehta","Gopal Desai","Hari Pillai","Heena Bose","Imran Chandra","Ira Kulkarni","Jaya Pandey","Karan Sinha","Kavita Tiwari","Kunal Sharma","Lakshmi Verma","Madan Patel","Meera Khan","Naina Reddy","Nikhil Nair","Nisha Gupta","Pari Singh","Pooja Iyer","Priya Rao","Rahul Kaur","Rani Mehta","Ravi Desai","Rekha Pillai","Ritu Bose","Rohan Chandra","Sahil Kulkarni","Sanvi Pandey","Seema Sinha","Shiv Tiwari","Simran Sharma","Sneha Verma","Sohan Patel","Sunita Khan","Tarun Reddy","Uma Nair","Varun Gupta","Veena Singh","Vikas Iyer","Yash Rao","Zara Kaur","Kabir Mehta","Tara Desai","Dev Pillai","Mala Bose","Rhea Chandra","Yuvraj Kulkarni","Indu Pandey","Om Sinha","Tina Tiwari"]
CITIES = ["Pune","Jaipur","Indore","Surat","Nagpur","Bhopal","Lucknow","Kanpur","Patna","Vadodara","Ghaziabad","Ludhiana","Agra","Nashik","Faridabad","Meerut","Rajkot","Varanasi","Srinagar","Dhanbad","Amritsar","Allahabad","Ranchi","Howrah","Coimbatore","Gwalior","Kolhapur","Ujjain","Haldwani","Ratlam"]


def num(v):
    if isinstance(v, Fraction):
        if v.denominator == 1:
            return f"{v.numerator:,}"
        return f"{float(v):,.2f}".rstrip("0").rstrip(".")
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


def u(v, unit):
    return f"{num(v)} {unit}"


def rec(ch, diff, text, answer, distract, expl, rng):
    opts = []
    for o in [answer] + list(distract):
        o = str(o)
        if o not in opts:
            opts.append(o)
    j = 1
    while len(opts) < 4:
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
    text = text.strip()
    while text.endswith(":?"):
        text = text[:-2] + "?"
    while text.endswith(".?"):
        text = text[:-2] + "?"
    if not text.endswith("?"):
        text = text.rstrip(":.") + "?"
    return {"subject_slug": "maths", "subcategory_slug": "arithmetic-maths", "chapter_slug": ch,
            "question_text": text, "options": {k: v for k, v in zip("ABCD", opts)},
            "correct_option": "ABCD"[opts.index(answer)], "explanation": expl,
            "difficulty": diff, "is_pyq": False, "source": SRC[ch]}


def kmh_to_ms(v):
    return Fraction(v) * Fraction(5, 18)


def ms_to_kmh(v):
    return Fraction(v) * Fraction(18, 5)


# ---------------------------------------------------------------- TRAIN
def train_candidates():
    out = []
    idx = 0
    ttypes = ["Express train", "Passenger train", "Superfast train", "Freight train", "Intercity train", "Mail train"]
    # EASY pole / speed / platform
    for v in (36, 45, 54, 63, 72, 81, 90, 108, 40, 48, 60, 66, 75, 84, 96, 120):
        vms = kmh_to_ms(v)
        for L in (120, 150, 180, 200, 225, 240, 250, 270, 300, 330, 360, 400, 450, 500, 540, 600, 750):
            t = Fraction(L) / vms
            if not clean(t) or t <= 0:
                continue
            idx += 1
            tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
            kind = idx % 4
            if kind == 0:
                out.append(("train", "EASY", f"A {L} m long {tt.lower()} passes a signal pole near {city} at {v} km/h. Time taken to cross the pole is:", u(t, "seconds"), [u(t + 2, "seconds"), u(Fraction(L, v), "seconds"), u(t * 2, "seconds")], f"Speed = {v} km/h = {num(vms)} m/s; time = {L}/{num(vms)} = {num(t)} seconds."))
            elif kind == 1:
                out.append(("train", "EASY", f"How long does a {L} m {tt.lower()} travelling at {v} km/h take to pass a trackside marker outside {city}?", u(t, "seconds"), [u(t + 3, "seconds"), u(t - 2 if t > 3 else t + 1, "seconds"), u(Fraction(L) / v * 18, "seconds")], f"At {num(vms)} m/s the train covers {L} m in {num(t)} seconds."))
            elif kind == 2:
                out.append(("train", "EASY", f"A {tt.lower()} of length {L} m crossed a pole in {num(t)} seconds near {city}. Its speed in km/h is:", u(v, "km/h"), [u(v - 9, "km/h"), u(v + 9, "km/h"), u(Fraction(L) / t * 18 / 5 if False else int(vms) * 18 // 5 + 5, "km/h")], f"Speed = {L}/{num(t)} = {num(vms)} m/s = {v} km/h."))
            else:
                out.append(("train", "EASY", f"In {city}, a {tt.lower()} running at {v} km/h just completely passes a pole. If the train is {L} m long, the crossing takes:", u(t, "seconds"), [u(t + 1, "seconds"), u(Fraction(L, v), "seconds"), u(t + 5, "seconds")], f"Crossing time = length/speed = {L}/{num(vms)} = {num(t)} seconds."))
    for v in (36, 54, 72, 90, 45, 63, 48, 60, 75, 84, 108):
        vms = kmh_to_ms(v)
        for L in (150, 180, 200, 240, 300, 360, 450):
            for B in (200, 250, 300, 400, 500, 600, 750, 800, 1000, 1200):
                t = Fraction(L + B) / vms
                if not clean(t):
                    continue
                idx += 1
                if idx % 3:
                    continue
                tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
                kind = idx % 3
                if kind == 0:
                    out.append(("train", "EASY", f"A {L} m {tt.lower()} at {v} km/h crosses a {B} m platform at {city}. Time taken is:", u(t, "seconds"), [u(Fraction(B) / vms, "seconds"), u(t + 2, "seconds"), u(Fraction(L) / vms, "seconds")], f"Distance = {L}+{B} = {L+B} m at {num(vms)} m/s; time = {num(t)} seconds."))
                elif kind == 1:
                    out.append(("train", "EASY", f"How long does a {L} m {tt.lower()} at {v} km/h take to clear a {B} m bridge near {city}?", u(t, "seconds"), [u(t + 4, "seconds"), u(Fraction(L + B, v), "seconds"), u(t - 3 if t > 5 else t + 2, "seconds")], f"Total distance {L+B} m at {num(vms)} m/s takes {num(t)} seconds."))
                else:
                    out.append(("train", "EASY", f"A {tt.lower()} ({L} m) running at {v} km/h passes completely over a {B} m platform in {city} in:", u(t, "seconds"), [u(t + 1, "seconds"), u(Fraction(L) / vms + 2, "seconds"), u(Fraction(B) / vms, "seconds")], f"Covered distance {L}+{B} m at {num(vms)} m/s gives {num(t)} seconds."))
    # EASY bridge length / train length from time
    for v in (36, 54, 72, 90, 48, 60, 84):
        vms = kmh_to_ms(v)
        for L in (180, 200, 240, 300, 360, 450):
            for B in (300, 400, 500, 600, 800, 1000):
                t = Fraction(L + B) / vms
                if not clean(t):
                    continue
                idx += 1
                if idx % 4:
                    continue
                tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
                if idx % 2:
                    out.append(("train", "EASY", f"A {L} m {tt.lower()} at {v} km/h crosses a bridge near {city} in {num(t)} seconds. The bridge length is:", u(B, "m"), [u(B + L, "m"), u(B - 50, "m"), u(v * t, "m")], f"Distance covered = {num(vms)} x {num(t)} = {L+B} m; bridge = {L+B}-{L} = {B} m."))
                else:
                    out.append(("train", "EASY", f"In {city}, a {tt.lower()} at {v} km/h crosses a {B} m platform in {num(t)} seconds. Train length is:", u(L, "m"), [u(B, "m"), u(L + 50, "m"), u(L - 50, "m")], f"Total distance = {num(vms)} x {num(t)} = {L+B} m; train = {L+B}-{B} = {L} m."))
    # EASY distance/speed direct + conversion in context
    for v in (40, 50, 60, 72, 80, 90, 100):
        for t_h in (2, 3, 4, 5, 6):
            idx += 1
            tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
            D = v * t_h
            if idx % 2:
                out.append(("train", "EASY", f"A {tt.lower()} travels from {city} at {v} km/h for {t_h} hours without a halt. Distance covered is:", u(D, "km"), [u(D + v, "km"), u(D - 20, "km"), u(v, "km")], f"Distance = {v} x {t_h} = {D} km."))
            else:
                out.append(("train", "EASY", f"Covering {D} km in {t_h} hours from {city}, a {tt.lower()} averages:", u(v, "km/h"), [u(v - 10, "km/h"), u(v + 10, "km/h"), u(D, "km/h")], f"Average speed = {D}/{t_h} = {v} km/h."))
    for vms in (10, 15, 20, 25, 30, 35, 12, 18, 22):
        kmh = ms_to_kmh(vms)
        if not clean(kmh):
            continue
        idx += 1
        tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
        out.append(("train", "EASY", f"A {tt.lower()} near {city} runs at {vms} m/s. Express its speed in km/h:", u(kmh, "km/h"), [u(kmh - 9, "km/h"), u(kmh + 9, "km/h"), u(vms, "km/h")], f"{vms} m/s x 18/5 = {num(kmh)} km/h."))
    # MEDIUM two trains opposite / same direction
    for v1, v2 in [(54, 36), (72, 54), (90, 72), (60, 48), (80, 64), (45, 36), (108, 72), (75, 60), (84, 66), (96, 84)]:
        for L1, L2 in [(200, 250), (180, 220), (240, 300), (150, 200), (300, 240), (220, 180), (270, 330), (160, 140)]:
            rel_opp = kmh_to_ms(v1 + v2)
            t_opp = Fraction(L1 + L2) / rel_opp
            if not clean(t_opp):
                continue
            idx += 1
            c1, c2 = CITIES[idx % len(CITIES)], CITIES[(idx + 6) % len(CITIES)]
            t1 = ttypes[idx % len(ttypes)]; t2 = ttypes[(idx + 2) % len(ttypes)]
            kind = idx % 3
            if kind == 0:
                out.append(("train", "MEDIUM", f"A {L1} m {t1.lower()} at {v1} km/h from {c1} and a {L2} m {t2.lower()} at {v2} km/h from {c2} move towards each other. Time for the trains to cross each other completely is:", u(t_opp, "seconds"), [u(Fraction(L1 + L2, v1 + v2) * Fraction(18, 5), "seconds"), u(t_opp + 3, "seconds"), u(Fraction(L1, kmh_to_ms(v1)), "seconds")], f"Relative speed = {v1+v2} km/h = {num(rel_opp)} m/s; time = {L1+L2}/{num(rel_opp)} = {num(t_opp)} seconds."))
            elif kind == 1 and v1 != v2:
                rel_same = kmh_to_ms(abs(v1 - v2))
                t_same = Fraction(L1 + L2) / rel_same
                if clean(t_same):
                    out.append(("train", "MEDIUM", f"Two {ttypes[idx % 6].lower()}s ({L1} m at {v1} km/h and {L2} m at {v2} km/h) run in the same direction between {c1} and {c2}. The faster takes to completely pass the slower:", u(t_same, "seconds"), [u(t_opp, "seconds"), u(t_same + 4, "seconds"), u(Fraction(L1 + L2, abs(v1 - v2)), "seconds")], f"Relative speed = {abs(v1-v2)} km/h; passing time = {L1+L2} m at that speed = {num(t_same)} seconds."))
            else:
                out.append(("train", "MEDIUM", f"Trains of lengths {L1} m ({v1} km/h) and {L2} m ({v2} km/h) approach each other near {c1}. Complete crossing takes:", u(t_opp, "seconds"), [u(t_opp + 2, "seconds"), u(Fraction(L1, kmh_to_ms(v2)), "seconds"), u(t_opp * 2, "seconds")], f"Combined length {L1+L2} m at relative speed {num(rel_opp)} m/s crosses in {num(t_opp)} seconds."))
    # MEDIUM man crossing (opposite / same)
    for v in (54, 72, 90, 63, 81, 45, 60, 84):
        vms = kmh_to_ms(v)
        for u_k in (4, 5, 6, 8, 10, 3, 12):
            ums = kmh_to_ms(u_k * Fraction(18, 5) / Fraction(18, 5)) if False else Fraction(u_k) * Fraction(5, 18)
            for L in (180, 200, 240, 300, 360, 225, 270, 150):
                idx += 1
                if idx % 3:
                    continue
                tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
                kind = idx % 3
                if kind == 0:
                    t = Fraction(L) / (vms + ums)
                    if not clean(t):
                        continue
                    out.append(("train", "MEDIUM", f"In {city}, a {L} m {tt.lower()} at {v} km/h crosses a man walking towards it at {u_k} km/h. Crossing time is:", u(t, "seconds"), [u(Fraction(L) / vms, "seconds"), u(t + 2, "seconds"), u(Fraction(L) / (vms - ums) if vms != ums else t + 1, "seconds")], f"Relative speed = {num(vms + ums)} m/s; time = {L}/{num(vms+ums)} = {num(t)} seconds."))
                elif kind == 1:
                    t = Fraction(L) / (vms - ums) if vms > ums else None
                    if t is None or not clean(t):
                        continue
                    out.append(("train", "MEDIUM", f"A man walks at {u_k} km/h in the same direction as a {L} m {tt.lower()} ({v} km/h) near {city}. Time for the train to pass him completely is:", u(t, "seconds"), [u(Fraction(L) / (vms + ums), "seconds"), u(t + 3, "seconds"), u(Fraction(L) / vms, "seconds")], f"Relative speed = {num(vms - ums)} m/s; time = {L}/{num(vms-ums)} = {num(t)} seconds."))
                else:
                    t = Fraction(L) / (vms + ums)
                    dman = ums * t
                    if not clean(t) or not clean(dman):
                        continue
                    out.append(("train", "MEDIUM", f"Near {city}, a {tt.lower()} ({L} m, {v} km/h) crosses a man approaching at {u_k} km/h. Distance the man walks during the crossing is:", u(dman, "m"), [u(ums * Fraction(L) / vms, "m"), u(dman + 5, "m"), u(L, "m")], f"Crossing takes {num(t)} seconds, in which the man walks {num(dman)} m."))
    # MEDIUM two-condition pole + platform -> speed / length
    for v in (54, 72, 90, 63, 81, 45, 108, 36, 84, 96):
        vms = kmh_to_ms(v)
        for L in (200, 240, 300, 360, 225, 270, 180, 450):
            tp = Fraction(L) / vms
            if not clean(tp):
                continue
            for B in (300, 400, 500, 600, 750, 900, 1200):
                tB = Fraction(L + B) / vms
                if not clean(tB):
                    continue
                idx += 1
                if idx % 3:
                    continue
                tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
                if idx % 2:
                    out.append(("train", "MEDIUM", f"A {tt.lower()} near {city} crosses a pole in {num(tp)} seconds and a {B} m platform in {num(tB)} seconds. Its speed in km/h is:", u(v, "km/h"), [u(v - 12, "km/h"), u(v + 12, "km/h"), u(Fraction(B) / (tB - tp) * Fraction(18, 5) if tB != tp else v, "km/h")], f"Speed = {B}/({num(tB)}-{num(tp)}) m/s = {num(Fraction(B) / (tB - tp))} m/s = {v} km/h."))
                else:
                    out.append(("train", "MEDIUM", f"In {city}, a {tt.lower()} passes a pole in {num(tp)} s and covers a {B} m platform in {num(tB)} s. Train length (m) is:", u(L, "m"), [u(B, "m"), u(L + 60, "m"), u(L - 60, "m")], f"Speed = {B}/({num(tB)}-{num(tp)}) = {num(vms)} m/s; length = {num(vms)} x {num(tp)} = {L} m."))
    # MEDIUM meeting point of two trains between stations
    for D in (240, 300, 360, 400, 450, 500, 540, 600, 720):
        for v1, v2 in [(40, 50), (54, 72), (60, 80), (45, 65), (72, 48), (90, 60), (36, 54), (55, 75)]:
            meet_dist = Fraction(v1 * D, v1 + v2)
            if meet_dist.denominator != 1:
                continue
            idx += 1
            if idx % 4:
                continue
            c1, c2 = CITIES[idx % len(CITIES)], CITIES[(idx + 8) % len(CITIES)]
            out.append(("train", "MEDIUM", f"Stations {c1} and {c2} are {D} km apart. Trains leave simultaneously towards each other at {v1} km/h and {v2} km/h. Their fronts meet at a distance from {c1} of:", u(meet_dist, "km"), [u(Fraction(v2 * D, v1 + v2), "km"), u(Fraction(D, 2), "km"), u(meet_dist + 10, "km")], f"Meeting time = {D}/{v1+v2} h; distance from {c1} = {v1} x that = {num(meet_dist)} km."))
    # MEDIUM journey with halt
    for D, v in [(240, 60), (300, 75), (360, 72), (200, 50), (450, 90), (270, 54), (320, 80)]:
        for halt in (Fraction(1, 2), 1, Fraction(3, 2), 2):
            T = Fraction(D, v) + Fraction(halt)
            if not clean(T):
                continue
            idx += 1
            if idx % 3:
                continue
            tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
            name = NAMES[idx % len(NAMES)].split()[0]
            if idx % 2:
                out.append(("train", "MEDIUM", f"A {tt.lower()} journey of {D} km from {city} at {v} km/h includes a halt of {num(Fraction(halt))} hours. Total journey time is:", u(T, "hours"), [u(Fraction(D, v), "hours"), u(T + 1, "hours"), u(Fraction(D, v) + Fraction(halt) / 2, "hours")], f"Running time {D}/{v} = {num(Fraction(D, v))} hours plus halt {num(Fraction(halt))} hours = {num(T)} hours."))
            else:
                avg = Fraction(D) / T
                if not clean(avg):
                    continue
                out.append(("train", "MEDIUM", f"{name} rides a {D} km {tt.lower()} trip from {city} at {v} km/h with a {num(Fraction(halt))}-hour stop. Average speed including the stop is:", u(avg, "km/h"), [u(v, "km/h"), u(avg + 5, "km/h"), u(Fraction(D, Fraction(D, v)), "km/h")], f"Total time {num(T)} hours for {D} km gives average {num(avg)} km/h."))
    # HARD man both directions -> train/man speed
    for v, um in [(72, 6), (90, 10), (54, 8), (63, 7), (81, 9), (108, 12), (60, 5), (84, 14)]:
        vms, ums = kmh_to_ms(v), Fraction(um) * Fraction(5, 18)
        for L in (200, 240, 300, 360, 270, 225, 450, 180):
            t_opp = Fraction(L) / (vms + ums)
            t_same = Fraction(L) / (vms - ums)
            if not (clean(t_opp) and clean(t_same)):
                continue
            idx += 1
            if idx % 2:
                continue
            tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
            n1 = NAMES[idx % len(NAMES)].split()[0]
            if idx % 4 == 0:
                out.append(("train", "HARD", f"Near {city}, a {L} m {tt.lower()} passes a walking man in {num(t_same)} seconds when he walks in the train's direction, and in {num(t_opp)} seconds when he walks towards it. The man's speed in km/h is:", u(um, "km/h"), [u(v, "km/h"), u(Fraction(um) + 2, "km/h"), u(Fraction(um) - 1, "km/h")], f"v-u = {L}/{num(t_same)} and v+u = {L}/{num(t_opp)} m/s; solving gives man speed {um} km/h."))
            else:
                out.append(("train", "HARD", f"{n1} notes a {L} m {tt.lower()} near {city} passing him in {num(t_same)} s (same direction walk) and {num(t_opp)} s (opposite walk). Train speed (km/h) is:", u(v, "km/h"), [u(v - 18, "km/h"), u(v + 18, "km/h"), u(Fraction(L) / t_same * Fraction(18, 5) if t_same else v, "km/h")], f"(v+u)/2 in m/s from the two times gives train speed {v} km/h."))
    # HARD two trains from stations: full crossing completion from start
    for D in (300, 400, 500, 600, 720, 900):
        for v1, v2 in [(50, 70), (60, 90), (45, 75), (72, 48), (80, 100), (54, 66)]:
            for L1, L2 in [(200, 200), (240, 260), (180, 220), (300, 200)]:
                meet_t = Fraction(D, v1 + v2) * 3600  # seconds to meet fronts
                cross_t = Fraction(L1 + L2) / kmh_to_ms(v1 + v2)
                total_s = Fraction(D * 3600, v1 + v2) + cross_t
                if not clean(total_s) or total_s.denominator != 1:
                    continue
                idx += 1
                if idx % 3:
                    continue
                c1, c2 = CITIES[idx % len(CITIES)], CITIES[(idx + 5) % len(CITIES)]
                heads_dist = Fraction(D * v1, v1 + v2)
                if heads_dist.denominator == 1 and idx % 2:
                    out.append(("train", "HARD", f"From {c1} and {c2} ({D} km apart) trains of {L1} m at {v1} km/h and {L2} m at {v2} km/h start towards each other. From the start, the second train finishes completely crossing the first after:", u(total_s, "seconds"), [u(meet_t, "seconds"), u(total_s + 60, "seconds"), u(cross_t, "seconds")], f"Fronts meet in {num(meet_t)} s; complete crossing needs {num(cross_t)} s more; total {num(total_s)} seconds."))
                else:
                    dist_between = None
                    out.append(("train", "HARD", f"Trains ({L1} m at {v1} km/h; {L2} m at {v2} km/h) start {D} km apart moving towards each other. Time from start until they have completely passed each other is:", u(total_s, "seconds"), [u(total_s - cross_t, "seconds"), u(total_s + 30, "seconds"), u(Fraction(D * 3600, v1 + v2), "seconds")], f"Meeting {num(Fraction(D * 3600, v1+v2))} s plus crossing {num(cross_t)} s = {num(total_s)} seconds."))
    # HARD distance between fronts after t seconds (opposite from stations)
    for D in (500, 600, 720, 800, 900, 1000):
        for v1, v2 in [(50, 70), (60, 80), (72, 108), (45, 75), (90, 60)]:
            for tsec in (600, 900, 1200, 1800, 3600, 2700):
                covered = Fraction((v1 + v2) * tsec, 3600)
                gap = Fraction(D) - covered
                if gap <= 0 or gap.denominator != 1:
                    continue
                idx += 1
                if idx % 5:
                    continue
                c1, c2 = CITIES[idx % len(CITIES)], CITIES[(idx + 11) % len(CITIES)]
                out.append(("train", "HARD", f"Trains leave {c1} and {c2} ({D} km apart) towards each other at {v1} and {v2} km/h. Distance between their fronts after {tsec} seconds is:", u(gap, "km"), [u(covered, "km"), u(gap + 20, "km"), u(D, "km")], f"Together they cover {num(covered)} km in {tsec} s; gap = {D}-{num(covered)} = {num(gap)} km."))
    # HARD same platform two speeds -> length
    for B in (400, 600, 800, 500, 1000, 750):
        for v1, v2 in [(72, 54), (90, 60), (108, 72), (84, 63), (96, 72)]:
            # choose t1 such that L+B = v1*t1 and v2*t2 with t2 = (v1/v2)t1 clean & L = v1 t1 - B > 50
            for t1 in (20, 24, 30, 36, 40, 48, 60):
                dtot = kmh_to_ms(v1) * t1
                L = dtot - B
                t2 = Fraction(dtot) / kmh_to_ms(v2)
                if L <= 50 or L.denominator != 1 or not clean(t2):
                    continue
                idx += 1
                if idx % 4:
                    continue
                tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
                out.append(("train", "HARD", f"A {tt.lower()} near {city} crosses a {B} m platform in {t1} seconds at {v1} km/h, and in {num(t2)} seconds at {v2} km/h. Train length (m) is:", u(L, "m"), [u(B, "m"), u(L + 50, "m"), u(int(dtot), "m")], f"Total distance = {num(dtot)} m in both cases; length = {num(dtot)}-{B} = {num(L)} m."))
    # HARD pole + opposite man -> length (given man speed)
    for v, um in [(72, 8), (90, 12), (63, 7), (108, 15), (84, 10)]:
        vms, ums = kmh_to_ms(v), Fraction(um) * Fraction(5, 18)
        for L in (240, 270, 300, 360, 450, 225, 200):
            tp = Fraction(L) / vms
            to = Fraction(L) / (vms + ums)
            if not (clean(tp) and clean(to)):
                continue
            idx += 1
            if idx % 3:
                continue
            tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
            out.append(("train", "HARD", f"In {city}, a {tt.lower()} passes a pole in {num(tp)} seconds and crosses a man walking towards it at {um} km/h in {num(to)} seconds. Train length (m) is:", u(L, "m"), [u(L + 30, "m"), u(L - 30, "m"), u(int(vms * to), "m")], f"Opposite crossing: v+u = {num(vms+ums)} m/s over {num(to)} s implies length {L} m (pole check {num(tp)} s)."))
    return out


# ---------------------------------------------------------------- BOAT
def boat_candidates():
    out = []
    idx = 0
    boats = ["rowboat", "motorboat", "ferry", "canoe", "launch", "speedboat"]
    # EASY effective speeds
    for s in range(5, 31):
        for c in range(1, 9):
            if c >= s:
                continue
            idx += 1
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            kind = idx % 4
            if kind == 0:
                out.append(("boat-and-stream", "EASY", f"A {bt} moves at {s} km/h in still water on a river near {city} where the current flows at {c} km/h. Its speed downstream is:", u(s + c, "km/h"), [u(s - c, "km/h"), u(s, "km/h"), u(s + c + 1, "km/h")], f"Downstream = {s}+{c} = {s+c} km/h."))
            elif kind == 1:
                out.append(("boat-and-stream", "EASY", f"On a {city} river with current {c} km/h, a {bt} whose still-water speed is {s} km/h rows upstream at:", u(s - c, "km/h"), [u(s + c, "km/h"), u(s, "km/h"), u(s - c + 1, "km/h")], f"Upstream = {s}-{c} = {s-c} km/h."))
            elif kind == 2:
                out.append(("boat-and-stream", "EASY", f"A {bt} near {city} has effective speeds {s+c} km/h downstream and {s-c} km/h upstream. Speed of the stream is:", u(c, "km/h"), [u(s, "km/h"), u(s + c, "km/h"), u((s + c) // 2, "km/h")], f"Stream = ({s+c}-{s-c})/2 = {c} km/h."))
            else:
                out.append(("boat-and-stream", "EASY", f"Effective speeds of a {bt} near {city} are {s+c} km/h (with the current) and {s-c} km/h (against it). Still-water speed is:", u(s, "km/h"), [u(c, "km/h"), u(s + c, "km/h"), u(s - 1, "km/h")], f"Still-water = ({s+c}+{s-c})/2 = {s} km/h."))
    # EASY distance/time with effective speed
    for s in range(6, 26, 2):
        for c in range(1, 7):
            for t in (2, 3, 4, 5):
                idx += 1
                bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
                down = (s + c) * t
                up = (s - c) * t
                if idx % 3 == 0:
                    out.append(("boat-and-stream", "EASY", f"A {bt} (still-water {s} km/h) goes downstream near {city} where the stream is {c} km/h. Distance covered in {t} hours is:", u(down, "km"), [u(up, "km"), u(s * t, "km"), u(down + c, "km")], f"Downstream speed {s+c} km/h x {t} h = {down} km."))
                elif idx % 3 == 1:
                    out.append(("boat-and-stream", "EASY", f"How long does a {bt} (still {s} km/h, stream {c} km/h) take to row {up} km upstream near {city}?", u(t, "hours"), [u(t + 1, "hours"), u(Fraction(down, s + c), "hours"), u(t * 2, "hours")], f"Upstream speed {s-c} km/h; time = {up}/{s-c} = {t} hours."))
                else:
                    out.append(("boat-and-stream", "EASY", f"A {bt} on a {city} river (still {s} km/h, current {c} km/h) covers {down} km downstream. Time taken is:", u(t, "hours"), [u(t + 1, "hours"), u(Fraction(down, s), "hours"), u(t - 1 if t > 1 else t + 1, "hours")], f"Downstream {s+c} km/h over {down} km takes {t} hours."))
    # EASY still speed from equal-distance times
    for vd in (12, 15, 16, 18, 20, 24, 15):
        for vu in (8, 9, 10, 12, 6, 14):
            if vu >= vd:
                continue
            D = vd * 6
            tu = Fraction(D, vu)
            if tu.denominator != 1:
                continue
            idx += 1
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            still = Fraction(vd + vu, 2); stream = Fraction(vd - vu, 2)
            if idx % 2:
                out.append(("boat-and-stream", "EASY", f"A {bt} covers {D} km downstream from {city} in 6 hours and the same distance upstream in {num(tu)} hours. Boat speed in still water is:", u(still, "km/h"), [u(vd, "km/h"), u(stream, "km/h"), u(still + 1, "km/h")], f"Speeds {vd} and {vu} km/h; still-water speed = ({vd}+{vu})/2 = {num(still)} km/h."))
            else:
                out.append(("boat-and-stream", "EASY", f"Near {city}, a {bt} takes 6 hours downstream and {num(tu)} hours upstream over {D} km. The stream speed is:", u(stream, "km/h"), [u(still, "km/h"), u(stream + 1, "km/h"), u(vd, "km/h")], f"Effective speeds {vd} and {vu} km/h; stream = ({vd}-{vu})/2 = {num(stream)} km/h."))
    # MEDIUM ratio boat:stream from times
    for tu in range(5, 16):
        for td in range(3, tu):
            a, b = tu + td, tu - td
            g = gcd(a, b); a1, b1 = a // g, b // g
            if a1 == b1:
                continue
            idx += 1
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            out.append(("boat-and-stream", "MEDIUM", f"A {bt} takes {tu} hours upstream and {td} hours downstream over the same stretch near {city}. Ratio of boat speed (still water) to stream speed is:", f"{a1}:{b1}", [f"{b1}:{a1}", f"{td}:{tu}", f"{a1+1}:{b1}"], f"Speeds are inversely proportional to times; boat:stream = ({tu}+{td}):({tu}-{td}) = {a1}:{b1}."))
    # MEDIUM downstream time + ratio -> upstream time
    for a in range(5, 21):
        for b in range(1, 8):
            if a <= b:
                continue
            for td in (2, 3, 4, 5, 6):
                tu = Fraction(td * (a + b), a - b)
                if not clean(tu) or tu.denominator not in (1, 2):
                    continue
                idx += 1
                if idx % 3:
                    continue
                bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
                out.append(("boat-and-stream", "MEDIUM", f"The ratio of a {bt}'s still-water speed to the stream near {city} is {a}:{b}. Downstream it covers a stretch in {td} hours. Time to return upstream over the same stretch is:", u(tu, "hours"), [u(td, "hours"), u(tu + 1, "hours"), u(Fraction(td * (a - b), a + b), "hours")], f"Upstream/downstream speed ratio = {a-b}:{a+b}; upstream time = {td} x ({a}+{b})/({a}-{b}) = {num(tu)} hours."))
    # MEDIUM downstream time x% less -> still speed
    for s, c in [(15, 5), (20, 4), (18, 6), (12, 3), (25, 5), (10, 2), (16, 4), (30, 10), (14, 2), (24, 6)]:
        # td = D/(s+c), tu = D/(s-c); % less = (tu-td)/tu*100
        pct = (Fraction(1, s - c) - Fraction(1, s + c)) / Fraction(1, s - c) * 100
        if not clean(pct):
            continue
        for D in ((s + c) * 4, (s + c) * 6, (s + c) * 3):
            td = Fraction(D, s + c); tu = Fraction(D, s - c)
            idx += 1
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            out.append(("boat-and-stream", "MEDIUM", f"A {bt} rows {D} km downstream near {city} in {num(td)} hours, which is {num(pct)}% less than its upstream time for the same distance. Still-water speed (km/h) is:", u(s, "km/h"), [u(s + c, "km/h"), u(s - c, "km/h"), u(s + 2, "km/h")], f"Downstream speed {s+c} and upstream {s-c} km/h from the {num(pct)}% time gap; still-water = {s} km/h."))
    # MEDIUM time-difference -> distance
    for s, c in [(45, 15), (20, 5), (18, 3), (30, 10), (15, 5), (24, 8), (12, 4), (50, 10)]:
        for D in (120, 180, 240, 300, 360, 450, 540):
            dt = Fraction(D, s - c) - Fraction(D, s + c)
            if not clean(dt) or dt.denominator != 1:
                continue
            idx += 1
            if idx % 3:
                continue
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            out.append(("boat-and-stream", "MEDIUM", f"A {bt} (still {s} km/h) on a {c} km/h stream near {city} takes {num(dt)} hours longer upstream than downstream over a certain distance. The distance (km) is:", u(D, "km"), [u(D + 30, "km"), u(D - 30, "km"), u(s * dt if dt.denominator == 1 else D - 10, "km")], f"D/({s}-{c}) - D/({s}+{c}) = {num(dt)} hours gives D = {D} km."))
    # MEDIUM stream speed changes
    for s, c in [(18, 3), (20, 4), (15, 5), (24, 6), (12, 2)]:
        for D, t in [((s + c) * 3, 3), ((s + c) * 5, 5)]:
            idx += 1
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            if idx % 2:
                out.append(("boat-and-stream", "MEDIUM", f"A {bt} (still {s} km/h) covers {D} km downstream near {city} (stream {c} km/h). If the stream speed doubles, downstream time becomes:", u(Fraction(D, s + 2 * c), "hours"), [u(t, "hours"), u(Fraction(D, s), "hours"), u(Fraction(D, s + c), "hours")], f"New downstream speed = {s}+{2*c} = {s+2*c} km/h; time = {D}/{s+2*c} = {num(Fraction(D, s+2*c))} hours."))
            else:
                out.append(("boat-and-stream", "MEDIUM", f"Near {city}, a {bt} of still-water speed {s} km/h goes downstream in a {c} km/h current. With the current halved, its downstream speed is:", u(Fraction(s) + Fraction(c, 2), "km/h"), [u(s + c, "km/h"), u(s, "km/h"), u(s + c + 1, "km/h")], f"Downstream with halved stream = {s}+{num(Fraction(c,2))} = {num(Fraction(s)+Fraction(c,2))} km/h."))
    # HARD two-statement effective speeds
    for vd, vu in [(20, 12), (18, 10), (24, 16), (15, 9), (28, 20), (16, 12), (22, 14)]:
        still = Fraction(vd + vu, 2); stream = Fraction(vd - vu, 2)
        for (a, b, cc, d) in [(60, 40, 84, 63), (80, 60, 60, 88), (20, 44, 15, 22), (50, 30, 70, 42)]:
            T1 = Fraction(a, vd) + Fraction(b, vu)
            T2 = Fraction(cc, vd) + Fraction(d, vu)
            if not (clean(T1) and clean(T2)):
                continue
            idx += 1
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            if idx % 2:
                out.append(("boat-and-stream", "HARD", f"A {bt} near {city} can go {a} km downstream and {b} km upstream in {num(T1)} hours in total; also {cc} km downstream and {d} km upstream in {num(T2)} hours. Still-water speed (km/h) is:", u(still, "km/h"), [u(vd, "km/h"), u(stream, "km/h"), u(still + 2, "km/h")], f"Solving the two time equations gives speeds {vd} and {vu} km/h; still-water = ({vd}+{vu})/2 = {num(still)} km/h."))
            else:
                out.append(("boat-and-stream", "HARD", f"Near {city}, a {bt} covers {a} km downstream plus {b} km upstream in {num(T1)} hours, and {cc} km downstream plus {d} km upstream in {num(T2)} hours. Stream speed (km/h) is:", u(stream, "km/h"), [u(still, "km/h"), u(vu, "km/h"), u(stream + 1, "km/h")], f"Effective speeds {vd} and {vu} km/h give stream = ({vd}-{vu})/2 = {num(stream)} km/h."))
    # HARD round trip distance from total time
    for s, c in [(20, 5), (24, 4), (18, 6), (30, 10), (15, 5), (16, 4)]:
        for D in (120, 180, 240, 300, 200, 160):
            T = Fraction(D, s + c) + Fraction(D, s - c)
            if not clean(T):
                continue
            idx += 1
            if idx % 3:
                continue
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            out.append(("boat-and-stream", "HARD", f"A {bt} (still {s} km/h) goes from {city} downstream to a point and back upstream, taking {num(T)} hours in all (stream {c} km/h). One-way distance is:", u(D, "km"), [u(D + 20, "km"), u(D - 20, "km"), u(s * T if T.denominator == 1 else D + 10, "km")], f"D/({s}+{c}) + D/({s}-{c}) = {num(T)} hours gives D = {D} km."))
    # HARD downstream = p% of still
    for s, p in [(40, 125), (32, 125), (24, 150), (20, 120), (36, 125), (48, 125)]:
        c = Fraction(s * (p - 100), 100)
        down = Fraction(s * p, 100); up = Fraction(s) - c
        for Din in (down * 2, down * 3):
            if Din.denominator != 1:
                continue
            idx += 1
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            t_up = Fraction(Din) / up
            if not clean(t_up):
                continue
            out.append(("boat-and-stream", "HARD", f"A {bt}'s downstream speed near {city} is {p}% of its still-water speed of {s} km/h. Time to row {num(Din)} km upstream is:", u(t_up, "hours"), [u(Fraction(Din) / down, "hours"), u(t_up + 1, "hours"), u(Fraction(Din) / s, "hours")], f"Downstream = {num(down)} km/h implies stream {num(c)} km/h; upstream {num(up)} km/h gives {num(t_up)} hours."))
    # HARD average speed mixed journey (down then up different distances)
    for s, c in [(20, 4), (18, 6), (24, 8), (15, 3)]:
        for d1, d2 in [(120, 96), (100, 80), (150, 120), (90, 72), (200, 160)]:
            T = Fraction(d1, s + c) + Fraction(d2, s - c)
            Dtot = d1 + d2
            avg = Fraction(Dtot) / T
            if not (clean(T) and clean(avg)):
                continue
            idx += 1
            if idx % 3:
                continue
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            out.append(("boat-and-stream", "HARD", f"A {bt} (still {s} km/h) on a {c} km/h stream near {city} goes {d1} km downstream then {d2} km upstream. Average speed for the whole trip is:", u(avg, "km/h"), [u(s, "km/h"), u(avg + 2, "km/h"), u(Fraction(s + c + s - c, 2), "km/h")], f"Total {Dtot} km in {num(T)} hours gives average {num(avg)} km/h."))
    # HARD ratio + downstream covering -> upstream time (two-step)
    for a, b in [(31, 6), (17, 3), (12, 5), (20, 4), (9, 4), (15, 7)]:
        for td in (Fraction(25, 6), 4, 5, 3, 6):
            tu = td * Fraction(a + b, a - b)
            if not clean(tu):
                continue
            idx += 1
            if idx % 3:
                continue
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            out.append(("boat-and-stream", "HARD", f"For a {bt} near {city}, still-water speed : stream speed = {a}:{b}. It covers a downstream stretch in {num(td)} hours. Return upstream over the same stretch takes:", u(tu, "hours"), [u(td, "hours"), u(tu + 1, "hours"), u(td * Fraction(a - b, a + b), "hours")], f"Upstream time = {num(td)} x ({a}+{b})/({a}-{b}) = {num(tu)} hours."))
    return out


# ---------------------------------------------------------------- DATA INTERPRETATION
def di_candidates():
    out = []
    idx = 0

    def fmt_rows(rows, labels_header):
        # rows: list of (label, v1, v2)
        body = " ".join(f"{lab} | {v1} | {v2}" for lab, v1, v2 in rows)
        return body

    domains = [
        ("units produced by two factories", "Factory A", "Factory B", "units"),
        ("books sold by two bookshops", "Shop X", "Shop Y", "books"),
        ("mobile phones sold by two stores", "Store P", "Store Q", "phones"),
        ("students enrolled in two schools", "School M", "School N", "students"),
        ("quintals of wheat harvested by two farms", "Farm R", "Farm S", "quintals"),
        ("patients treated by two clinics", "Clinic U", "Clinic V", "patients"),
        ("buses operated by two depots each day", "Depot C", "Depot D", "buses"),
        ("cars assembled by two plants", "Plant E", "Plant F", "cars"),
    ]
    row_sets = [
        ["2019", "2020", "2021", "2022", "2023"],
        ["2020", "2021", "2022", "2023", "2024"],
        ["Jan", "Feb", "Mar", "Apr", "May"],
        ["Apr", "May", "Jun", "Jul", "Aug"],
        ["2018", "2019", "2020", "2021", "2022"],
    ]
    openers = [
        "The table below gives {dom} ({unit}). {l1} and {l2} are shown for each row: {body}.",
        "Study the following table of {dom} ({unit}): {body}.",
        "Refer to the data on {dom} ({unit}): {body}.",
        "The figures below show {dom} ({unit}), row by row: {body}.",
        "Data regarding {dom} ({unit}) is presented here: {body}.",
    ]
    rnd = random.Random(4242)
    attempts = 0
    while attempts < 26000:
        attempts += 1
        idx += 1
        dom, l1, l2, unit = domains[idx % len(domains)]
        rows_labels = row_sets[idx % len(row_sets)]
        # values: multiples of 5/10 in plausible ranges
        vals1 = [rnd.randrange(4, 91) * 10 for _ in rows_labels]
        vals2 = [rnd.randrange(4, 91) * 10 for _ in rows_labels]
        rows = list(zip(rows_labels, vals1, vals2))
        body = fmt_rows(rows, "")
        opener = openers[idx % len(openers)].format(dom=dom, unit=unit, l1=l1, l2=l2, body=body)
        tot1, tot2 = sum(vals1), sum(vals2)
        comb = tot1 + tot2
        kind = idx % 12
        if kind == 0:
            out.append(("data-interpretation", "EASY", f"{opener} What is the total recorded for {l1} over all five rows?", u(tot1, unit), [u(tot2, unit), u(comb, unit), u(tot1 + vals1[0], unit)], f"{l1} total = {'+'.join(map(str, vals1))} = {tot1} {unit}."))
        elif kind == 1:
            out.append(("data-interpretation", "EASY", f"{opener} The combined total for both series over the five rows is:", u(comb, unit), [u(tot1, unit), u(tot2, unit), u(comb + vals1[1], unit)], f"Combined = {tot1} + {tot2} = {comb} {unit}."))
        elif kind == 2:
            j = idx % 5
            out.append(("data-interpretation", "EASY", f"{opener} In row {rows_labels[j]}, how many {unit} are shown for {l2}?", u(vals2[j], unit), [u(vals1[j], unit), u(vals2[j] + 10, unit), u(vals1[j] + vals2[j], unit)], f"{l2} in {rows_labels[j]} = {vals2[j]} {unit}."))
        elif kind == 3:
            out.append(("data-interpretation", "EASY", f"{opener} What is the absolute difference between the five-row totals of {l1} and {l2}?", u(abs(tot1 - tot2), unit), [u(comb, unit), u(tot1, unit), u(abs(tot1 - tot2) + 10, unit)], f"Totals {tot1} and {tot2}; difference = {abs(tot1-tot2)} {unit}."))
        elif kind == 4:
            avg1 = Fraction(tot1, 5)
            if not clean(avg1):
                continue
            out.append(("data-interpretation", "EASY", f"{opener} The average per row for {l1} is:", u(avg1, unit), [u(Fraction(tot2, 5), unit), u(avg1 + 10, unit), u(tot1, unit)], f"Average = {tot1}/5 = {num(avg1)} {unit}."))
        elif kind == 5:
            j = (idx + 1) % 5
            out.append(("data-interpretation", "EASY", f"{opener} Combined figures for row {rows_labels[j]} (both series together) add up to:", u(vals1[j] + vals2[j], unit), [u(vals1[j], unit), u(vals2[j], unit), u(vals1[j] + vals2[j] + 10, unit)], f"Row {rows_labels[j]} combined = {vals1[j]}+{vals2[j]} = {vals1[j]+vals2[j]} {unit}."))
        elif kind == 6:
            if tot1 == tot2:
                continue
            g = gcd(tot1, tot2); r1, r2 = tot1 // g, tot2 // g
            if r1 == r2:
                continue
            out.append(("data-interpretation", "MEDIUM", f"{opener} The ratio of the five-row total of {l1} to that of {l2} is:", f"{r1}:{r2}", [f"{r2}:{r1}", f"{tot1//100}:{tot2//100}" if tot2 % 100 == 0 else f"{r1+1}:{r2}", f"{r1}:{r2+1}"], f"Totals are {tot1} and {tot2}; ratio = {r1}:{r2}."))
        elif kind == 7:
            pct = Fraction(tot1 * 100, comb)
            if not clean(pct):
                continue
            out.append(("data-interpretation", "MEDIUM", f"{opener} {l1}'s five-row total is what percent of the combined total of both series?", u(pct, "%"), [u(Fraction(tot2 * 100, comb), "%"), u(pct + 5, "%"), u(Fraction(50), "%")], f"Share = {tot1}/{comb} x 100 = {num(pct)}%."))
        elif kind == 8:
            if vals1[0] == 0:
                continue
            growth1 = Fraction((vals1[-1] - vals1[0]) * 100, vals1[0])
            growth2 = Fraction((vals2[-1] - vals2[0]) * 100, vals2[0])
            if not (clean(growth1) and clean(growth2)):
                continue
            diff = growth1 - growth2
            out.append(("data-interpretation", "MEDIUM", f"{opener} By how many percentage points does the growth% of {l1} from the first row to the last row exceed that of {l2}?", u(diff, "percentage points"), [u(growth1, "percentage points"), u(diff + 5 if (diff + 5) >= 0 else diff + 10, "percentage points"), u(abs(diff) + 2, "percentage points")], f"{l1} growth = {num(growth1)}% and {l2} growth = {num(growth2)}%; excess = {num(diff)} percentage points."))
        elif kind == 9:
            first3_1 = sum(vals1[:3]); last2_1 = sum(vals1[3:])
            out.append(("data-interpretation", "MEDIUM", f"{opener} For {l1}, the total of the first three rows exceeds the total of the last two rows by:", u(first3_1 - last2_1, unit), [u(first3_1, unit), u(last2_1, unit), u(abs(first3_1 - last2_1) + 10, unit)], f"First three {l1} = {first3_1}; last two = {last2_1}; difference = {first3_1-last2_1} {unit}."))
        elif kind == 10:
            combined_rows = [a + b for a, b in zip(vals1, vals2)]
            avgc = Fraction(comb, 5)
            if not clean(avgc):
                continue
            out.append(("data-interpretation", "MEDIUM", f"{opener} What is the average combined (both series) figure per row?", u(avgc, unit), [u(Fraction(tot1, 5), unit), u(Fraction(tot2, 5), unit), u(avgc + 10, unit)], f"Combined total {comb} over 5 rows averages {num(avgc)} {unit} per row."))
        else:
            # HARD: max combined row value (two-step)
            combined_rows = [a + b for a, b in zip(vals1, vals2)]
            mx = max(combined_rows)
            out.append(("data-interpretation", "HARD", f"{opener} The highest combined (both series) figure among the five rows is:", u(mx, unit), [u(max(vals1), unit), u(mx + 10, unit), u(min(combined_rows), unit)], f"Row combined totals are {combined_rows}; the maximum is {mx} {unit}."))
    # Pie-chart datasets
    pie_heads = ["Rent", "Staff salaries", "Raw material", "Transport", "Marketing", "Utilities", "Maintenance"]
    pie_domains = [("total expenditure of a firm", "Rs lakh"), ("total students in a coaching institute by stream share", "students"), ("total production of a plant across shifts share", "units")]
    for _ in range(6000):
        idx += 1
        dom, punit = pie_domains[idx % len(pie_domains)]
        heads = pie_heads[:5] if idx % 2 else pie_heads[:6]
        if idx % 2:
            heads = [pie_heads[0], pie_heads[1], pie_heads[2], pie_heads[3], pie_heads[5]]
        # percentages multiples of 5 summing to 100
        cuts = sorted(rnd.sample(range(5, 60, 5), len(heads) - 1))
        pcts = []
        prev = 0
        for cpt in cuts:
            pcts.append(cpt - prev); prev = cpt
        pcts.append(100 - prev)
        if any(p <= 0 for p in pcts):
            continue
        total = rnd.choice([200, 240, 300, 400, 500, 600, 800, 1000, 1200, 2000])
        amounts = [Fraction(total * p, 100) for p in pcts]
        if any(a.denominator != 1 for a in amounts):
            continue
        dist = ", ".join(f"{h} {p}%" for h, p in zip(heads, pcts))
        pre = f"The pie chart shows the percentage distribution of {dom} ({punit} {num(total)} in all): {dist}. "
        kind = idx % 6
        j = idx % len(heads)
        if kind == 0:
            out.append(("data-interpretation", "EASY", f"{pre}How many {punit} fall under {heads[j]}?", u(amounts[j], punit), [u(amounts[(j + 1) % len(heads)], punit), u(total, punit), u(amounts[j] + 20, punit)], f"{heads[j]} = {pcts[j]}% of {num(total)} = {num(amounts[j])} {punit}."))
        elif kind == 1:
            k2 = (j + 2) % len(heads)
            out.append(("data-interpretation", "EASY", f"{pre}The difference between the amounts for {heads[j]} and {heads[k2]} is:", u(abs(amounts[j] - amounts[k2]), punit), [u(amounts[j] + amounts[k2], punit), u(abs(amounts[j] - amounts[k2]) + 10, punit), u(total // 2, punit)], f"Amounts {num(amounts[j])} and {num(amounts[k2])} {punit}; difference = {num(abs(amounts[j]-amounts[k2]))} {punit}."))
        elif kind == 2:
            k2 = (j + 1) % len(heads)
            comb_pct = pcts[j] + pcts[k2]
            comb_amt = amounts[j] + amounts[k2]
            out.append(("data-interpretation", "MEDIUM", f"{pre}Combined, {heads[j]} and {heads[k2]} account for how many {punit}?", u(comb_amt, punit), [u(amounts[j], punit), u(amounts[k2], punit), u(comb_amt + 20, punit)], f"Combined share = {comb_pct}% of {num(total)} = {num(comb_amt)} {punit}."))
        elif kind == 3:
            # missing share: hide last head pct
            known = pcts[:-1]
            txt_heads = ", ".join(f"{h} {p}%" for h, p in zip(heads[:-1], known))
            pre2 = f"A pie chart distributes {dom} ({punit} {num(total)}) as follows: {txt_heads}, and the remaining share goes to {heads[-1]}. "
            out.append(("data-interpretation", "HARD", f"{pre2}What percentage of the total goes to {heads[-1]}?", u(pcts[-1], "%"), [u(pcts[0], "%"), u(pcts[-1] + 5, "%"), u(100 - pcts[-1], "%")], f"Remaining share = 100 - sum of listed = {pcts[-1]}%."))
        elif kind == 4:
            avg = Fraction(total, len(heads))
            if not clean(avg):
                continue
            out.append(("data-interpretation", "MEDIUM", f"{pre}What is the average amount per head (in {punit})?", u(avg, punit), [u(amounts[j], punit), u(avg + 25, punit), u(total // len(heads) + 10, punit)], f"Average = {num(total)}/{len(heads)} = {num(avg)} {punit}."))
        else:
            # HARD: head amount as % of another head amount
            k2 = (j + 3) % len(heads)
            if amounts[k2] == 0:
                continue
            share = amounts[j] * 100 / amounts[k2]
            if not clean(share):
                continue
            out.append(("data-interpretation", "HARD", f"{pre}The amount under {heads[j]} is what percent of the amount under {heads[k2]}?", u(share, "%"), [u(share + 10, "%"), u(Fraction(amounts[k2] * 100, amounts[j]) if amounts[j] else share + 5, "%"), u(pcts[j], "%")], f"{heads[j]} amount {num(amounts[j])} as percent of {heads[k2]} amount {num(amounts[k2])} = {num(share)}%."))
    # Income / expenditure tables
    for _ in range(6000):
        idx += 1
        years = row_sets[idx % len(row_sets)]
        incs = [rnd.randrange(3, 19) * 50 for _ in years]
        exps = [rnd.randrange(2, 14) * 50 for _ in years]
        savs = [i - e for i, e in zip(incs, exps)]
        if any(s <= 0 for s in savs):
            continue
        body = " ".join(f"{y} | {i} | {e}" for y, i, e in zip(years, incs, exps))
        pre = f"The table shows income and expenditure (in thousand rupees) of a company: Year | Income | Expenditure {body}. "
        kind = idx % 5
        j = idx % 5
        if kind == 0:
            out.append(("data-interpretation", "EASY", f"{pre}Savings in {years[j]} (thousand rupees) are:", u(savs[j], "thousand rupees"), [u(incs[j], "thousand rupees"), u(exps[j], "thousand rupees"), u(savs[j] + 50, "thousand rupees")], f"Savings = {incs[j]}-{exps[j]} = {savs[j]} thousand rupees."))
        elif kind == 1:
            out.append(("data-interpretation", "EASY", f"{pre}Total savings over the five years (thousand rupees) are:", u(sum(savs), "thousand rupees"), [u(sum(incs), "thousand rupees"), u(sum(exps), "thousand rupees"), u(sum(savs) + 50, "thousand rupees")], f"Yearly savings sum to {sum(savs)} thousand rupees."))
        elif kind == 2:
            prof = Fraction(savs[j] * 100, exps[j])
            if not clean(prof):
                continue
            out.append(("data-interpretation", "MEDIUM", f"{pre}Profit percent in {years[j]} (profit as percent of expenditure) is:", u(prof, "%"), [u(Fraction(savs[j] * 100, incs[j]), "%"), u(prof + 5, "%"), u(Fraction(50), "%")], f"Profit% = {savs[j]}/{exps[j]} x 100 = {num(prof)}%."))
        elif kind == 3:
            out.append(("data-interpretation", "MEDIUM", f"{pre}Average yearly savings (thousand rupees) over the five years are:", u(Fraction(sum(savs), 5), "thousand rupees"), [u(Fraction(sum(savs), 5) + 25, "thousand rupees"), u(savs[j], "thousand rupees"), u(sum(savs), "thousand rupees")], f"Average savings = {sum(savs)}/5 = {num(Fraction(sum(savs),5))} thousand rupees."))
        else:
            mx = max(savs)
            out.append(("data-interpretation", "HARD", f"{pre}The maximum yearly savings among the five years (thousand rupees) are:", u(mx, "thousand rupees"), [u(max(exps), "thousand rupees"), u(mx + 50, "thousand rupees"), u(min(savs), "thousand rupees")], f"Yearly savings are {savs}; maximum = {mx} thousand rupees."))
    # Single-series bar values
    cats_pool = [["Books", "Pens", "Bags", "Bottles", "Boxes"], ["Wheat", "Rice", "Maize", "Barley", "Millet"], ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"], ["North", "South", "East", "West", "Central"], ["Chairs", "Tables", "Desks", "Benches", "Cupboards"]]
    for _ in range(6000):
        idx += 1
        cats = cats_pool[idx % len(cats_pool)]
        vals = [rnd.randrange(3, 60) * 10 for _ in cats]
        dist = ", ".join(f"{c} {v}" for c, v in zip(cats, vals))
        noun = ["units sold of","quintals harvested of","visitors on","passengers from","items stocked of"][idx % 5]
        pre = f"A bar graph shows {noun} five categories: {dist}. "
        kind = idx % 4
        j = idx % len(cats)
        if kind == 0:
            out.append(("data-interpretation", "EASY", f"{pre}What is the total across all five categories?", num(sum(vals)), [num(sum(vals) + 50), num(max(vals)), num(sum(vals) - 50)], f"Total = {'+'.join(map(str, vals))} = {sum(vals)}."))
        elif kind == 1:
            out.append(("data-interpretation", "EASY", f"{pre}The figure for {cats[j]} is:", num(vals[j]), [num(vals[(j+1) % len(cats)]), num(vals[j] + 20), num(max(vals))], f"{cats[j]} = {vals[j]} from the bar graph."))
        elif kind == 2:
            avg = Fraction(sum(vals), len(vals))
            if not clean(avg):
                continue
            out.append(("data-interpretation", "MEDIUM", f"{pre}Average value across the five categories is:", num(avg), [num(avg + 10), num(max(vals)), num(min(vals))], f"Average = {sum(vals)}/5 = {num(avg)}."))
        else:
            out.append(("data-interpretation", "MEDIUM", f"{pre}By how much does the largest value exceed the smallest?", num(max(vals) - min(vals)), [num(max(vals)), num(max(vals) - min(vals) + 10), num(min(vals))], f"Largest {max(vals)} minus smallest {min(vals)} = {max(vals)-min(vals)}."))
    # Caselets
    schools = ["Kendriya Vidyalaya", "Delhi Public School", "St. Mary's School", "Springdales School", "DAV Public School"]
    for _ in range(4000):
        idx += 1
        total = rnd.choice([400, 500, 600, 800, 900, 1000, 1200])
        boys_pct = rnd.choice([45, 50, 55, 60, 65, 40])
        girls = Fraction(total * (100 - boys_pct), 100)
        boys = Fraction(total * boys_pct, 100)
        if girls.denominator != 1 or boys.denominator != 1:
            continue
        sci_pct = rnd.choice([40, 50, 60, 25, 75, 30])
        sci = Fraction(total * sci_pct, 100)
        if sci.denominator != 1:
            continue
        sch = schools[idx % len(schools)]
        city = CITIES[idx % len(CITIES)]
        pre = f"In {city}, {sch} has {total} students. Boys form {boys_pct}% of the strength, and students opting for the science stream form {sci_pct}% of the total. "
        kind = idx % 4
        if kind == 0:
            out.append(("data-interpretation", "EASY", f"{pre}How many girls study in the school?", u(girls, "students"), [u(boys, "students"), u(total // 2, "students"), u(girls + 20, "students")], f"Girls = {100-boys_pct}% of {total} = {num(girls)} students."))
        elif kind == 1:
            out.append(("data-interpretation", "EASY", f"{pre}Number of boys in the school is:", u(boys, "students"), [u(girls, "students"), u(boys + 25, "students"), u(total, "students")], f"Boys = {boys_pct}% of {total} = {num(boys)} students."))
        elif kind == 2:
            out.append(("data-interpretation", "MEDIUM", f"{pre}How many students are in the science stream?", u(sci, "students"), [u(total - sci, "students"), u(sci + 20, "students"), u(boys, "students")], f"Science = {sci_pct}% of {total} = {num(sci)} students."))
        else:
            nonsci = total - sci
            out.append(("data-interpretation", "MEDIUM", f"{pre}Students not in the science stream number:", u(Fraction(nonsci), "students"), [u(sci, "students"), u(Fraction(nonsci) + 30, "students"), u(girls, "students")], f"Non-science = {total}-{num(sci)} = {nonsci} students."))
    # Missing-cell tables
    for _ in range(4000):
        idx += 1
        dom, l1, l2, unit = domains[idx % len(domains)]
        years = row_sets[idx % len(row_sets)][:3]
        a = [rnd.randrange(5, 60) * 10 for _ in years]
        b = [rnd.randrange(5, 60) * 10 for _ in years]
        miss_i = idx % 3
        row_total = a[miss_i] + b[miss_i]
        shown = []
        rows_txt = []
        for i, y in enumerate(years):
            va = "?" if i == miss_i else str(a[i])
            rows_txt.append(f"{y} | {va} | {b[i]}")
        body = " ".join(rows_txt)
        pre = f"The table gives {dom} ({unit}) for {l1} and {l2}: {body}. The combined total for {years[miss_i]} is {row_total} {unit}. "
        if idx % 2:
            out.append(("data-interpretation", "HARD", f"{pre}The missing {l1} figure for {years[miss_i]} is:", u(a[miss_i], unit), [u(row_total, unit), u(b[miss_i], unit), u(a[miss_i] + 20, unit)], f"Missing = combined {row_total} - {l2} {b[miss_i]} = {a[miss_i]} {unit}."))
        else:
            out.append(("data-interpretation", "HARD", f"{pre}Three-row total for {l1} (including the missing figure) is:", u(sum(a), unit), [u(sum(a) + 10, unit), u(sum(b), unit), u(sum(a) + b[miss_i], unit)], f"{l1} values {a}; total = {sum(a)} {unit}."))
    return out


# ---------------------------------------------------------------- RACE
def race_candidates():
    out = []
    idx = 0
    runners = ["sprinter", "athlete", "cyclist", "school runner", "college athlete", "state-level runner"]
    # EASY speed/time/distance & pace conversion
    for D in (100, 150, 200, 400, 800, 1000, 1500, 60, 120, 240, 300, 500):
        for t in (10, 12, 15, 16, 20, 25, 30, 40, 50, 60, 8, 24, 32):
            v = Fraction(D, t)
            if not clean(v):
                continue
            idx += 1
            if idx % 4:
                continue
            rn = runners[idx % len(runners)]; name = NAMES[idx % len(NAMES)].split()[0]; city = CITIES[idx % len(CITIES)]
            if idx % 3 == 0:
                out.append(("race", "EASY", f"{name}, a {rn} in {city}, covers {D} m in {t} seconds. Average speed (m/s) is:", u(v, "m/s"), [u(v + 1, "m/s"), u(Fraction(D) / (t + 5) if False else v + 2, "m/s"), u(Fraction(t), "m/s")], f"Speed = {D}/{t} = {num(v)} m/s."))
            elif idx % 3 == 1:
                out.append(("race", "EASY", f"Running at {num(v)} m/s in {city}, {name} finishes a {D} m race in:", u(t, "seconds"), [u(t + 5, "seconds"), u(t - 2 if t > 3 else t + 1, "seconds"), u(Fraction(D) / (v + 1), "seconds")], f"Time = {D}/{num(v)} = {t} seconds."))
            else:
                t2 = t * 2
                out.append(("race", "EASY", f"At the same speed, {name} covers how far in {t2} seconds (race pace {num(v)} m/s in {city})?", u(v * t2, "m"), [u(D, "m"), u(v * t2 + 20, "m"), u(v * t, "m")], f"Distance = {num(v)} x {t2} = {num(v*t2)} m."))
    for pace in (3, 4, 5, 6, 8, 10):
        idx += 1
        v = Fraction(60, pace)  # km/h: 60 min / pace-min-per-km... speed km/h = 60/pace
        rn = runners[idx % len(runners)]; name = NAMES[idx % len(NAMES)].split()[0]; city = CITIES[idx % len(CITIES)]
        out.append(("race", "EASY", f"{name}'s racing pace in {city} is {pace} minutes per kilometre. Speed in km/h is:", u(v, "km/h"), [u(v + 3, "km/h"), u(Fraction(50, pace), "km/h"), u(pace, "km/h")], f"Speed = 60/{pace} = {num(v)} km/h."))
    for vms in (5, 6, 8, 10, 4, 12, 15):
        idx += 1
        rn = runners[idx % len(runners)]; name = NAMES[idx % len(NAMES)].split()[0]; city = CITIES[idx % len(CITIES)]
        out.append(("race", "EASY", f"A {rn} ({name}) in {city} runs at {vms} m/s. The same speed in km/h is:", u(ms_to_kmh(vms), "km/h"), [u(ms_to_kmh(vms) - 5, "km/h"), u(ms_to_kmh(vms) + 5, "km/h"), u(vms, "km/h")], f"{vms} m/s x 18/5 = {num(ms_to_kmh(vms))} km/h."))
    # EASY beats by distance given times for same D
    for D in (100, 200, 400, 500, 800, 1000, 1200, 1500):
        for ta, tb in [(20, 25), (12, 15), (25, 30), (16, 20), (30, 40), (40, 50), (10, 12), (36, 40), (65, 90), (50, 60)]:
            va, vb = Fraction(D, ta), Fraction(D, tb)
            margin = D - vb * ta
            if not clean(margin):
                continue
            idx += 1
            if idx % 3:
                continue
            n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 37) % len(NAMES)]
            city = CITIES[idx % len(CITIES)]
            out.append(("race", "EASY", f"In a {D} m race in {city}, {n1.split()[0]} finishes in {ta} seconds and {n2.split()[0]} in {tb} seconds. {n1.split()[0]} beats {n2.split()[0]} by:", u(margin, "m"), [u(D - margin, "m"), u(margin + 10, "m"), u(Fraction(D * (tb - ta), tb), "m")], f"In {ta} s {n2.split()[0]} covers {num(vb*ta)} m; margin = {D}-{num(vb*ta)} = {num(margin)} m."))
    # EASY/MEDIUM beats by distance given speeds
    for va, vb in [(10, 8), (12, 10), (8, 6), (15, 12), (9, 7), (11, 8), (7, 5), (16, 12)]:
        for D in (100, 200, 300, 400, 500, 800, 1000):
            margin = Fraction(D * (va - vb), va)
            if not clean(margin):
                continue
            idx += 1
            if idx % 3:
                continue
            n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 43) % len(NAMES)]
            city = CITIES[idx % len(CITIES)]
            diff = "EASY" if idx % 2 else "MEDIUM"
            out.append(("race", diff, f"In a {D} m race in {city}, {n1.split()[0]} runs at {va} m/s and {n2.split()[0]} at {vb} m/s. {n1.split()[0]} beats {n2.split()[0]} by:", u(margin, "m"), [u(D * (va - vb) // va + 5 if (D*(va-vb)) % va == 0 else margin + 5, "m"), u(D - margin, "m"), u(margin + 2, "m")], f"{n2.split()[0]} covers {num(Fraction(vb * D, va))} m in {n1.split()[0]}'s time; margin = {num(margin)} m."))
    # EASY average speed two equal laps
    for D in (400, 500, 800, 1000, 200, 600):
        for t1, t2 in [(50, 50), (60, 40), (75, 25), (40, 60), (100, 50), (80, 40), (45, 55), (625, 375)]:
            if D == 500 and t1 == 625:
                pass
            avg = Fraction(2 * D, t1 + t2)
            if not clean(avg):
                continue
            idx += 1
            if idx % 4:
                continue
            name = NAMES[idx % len(NAMES)].split()[0]; city = CITIES[idx % len(CITIES)]
            out.append(("race", "EASY", f"A cyclist in {city} covers lap one ({D} m) in {t1} seconds and lap two (same length) in {t2} seconds. Average speed (m/s) is:", u(avg, "m/s"), [u(Fraction(D, t1), "m/s"), u(avg + 1, "m/s"), u(Fraction(D, t2), "m/s")], f"Average = {2*D}/({t1}+{t2}) = {num(avg)} m/s."))
    # MEDIUM beats by metres or seconds
    for vb in (4, 5, 6, 8, 10, 3, 12):
        for tsec in (5, 8, 10, 12, 15, 20, 25, 30):
            margin_m = vb * tsec
            for D in (1000, 800, 1500, 500, 2000, 400):
                if margin_m >= D:
                    continue
                ta_time = Fraction(D - margin_m, vb)
                # winner covers D in ta_time? No: loser speed vb: loser covers D-margin in winner time; winner time = (D-margin)/vb; loser total = D/vb = winner + tsec check
                idx += 1
                if idx % 4:
                    continue
                n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 31) % len(NAMES)]
                city = CITIES[idx % len(CITIES)]
                if idx % 2:
                    out.append(("race", "MEDIUM", f"In a {D} m race in {city}, {n1.split()[0]} beats {n2.split()[0]} by {margin_m} m or {tsec} seconds. {n2.split()[0]}'s speed (m/s) is:", u(vb, "m/s"), [u(Fraction(margin_m, tsec + 1), "m/s"), u(vb + 1, "m/s"), u(Fraction(D, tsec), "m/s")], f"{n2.split()[0]} covers the margin {margin_m} m in {tsec} s, so speed = {margin_m}/{tsec} = {vb} m/s."))
                else:
                    if not clean(ta_time):
                        continue
                    out.append(("race", "MEDIUM", f"In {city}, {n1.split()[0]} beats {n2.split()[0]} by {margin_m} metres or {tsec} seconds in a {D} m race. Time taken by {n1.split()[0]} is:", u(ta_time, "seconds"), [u(Fraction(D, vb), "seconds"), u(ta_time + tsec, "seconds"), u(ta_time + 5, "seconds")], f"{n2.split()[0]} speed = {margin_m}/{tsec} = {vb} m/s; {n1.split()[0]} time = ({D}-{margin_m})/{vb} = {num(ta_time)} seconds."))
    # MEDIUM head start dead heat (distance)
    for va, vb in [(10, 8), (12, 9), (15, 10), (8, 6), (20, 16), (9, 6), (25, 20), (14, 7)]:
        for D in (100, 200, 400, 500, 1000, 800, 600, 1500):
            start = Fraction(D * (va - vb), va)
            if start.denominator != 1 or start <= 0:
                continue
            idx += 1
            if idx % 3:
                continue
            n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 53) % len(NAMES)]
            city = CITIES[idx % len(CITIES)]
            out.append(("race", "MEDIUM", f"In a {D} m race in {city}, {n1.split()[0]} runs at {va} m/s and {n2.split()[0]} at {vb} m/s. What start (m) can {n1.split()[0]} give {n2.split()[0]} for a dead heat?", u(start, "m"), [u(D - start, "m"), u(start + 10, "m"), u(Fraction(D * (va - vb), vb), "m")], f"Dead-heat start = {D} x ({va}-{vb})/{va} = {num(start)} m."))
    # MEDIUM start given, faster wins by time -> slower speed
    for va in (10, 12, 15, 16, 8, 20):
        for D in (400, 500, 200, 1000, 800):
            if D % va:
                continue
            ta = D // va
            for h in (10, 15, 20, 25, 30, 40, 50):
                if h >= D:
                    continue
                for tsec in (5, 8, 10, 4, 6, 12):
                    vb = Fraction(D - h, ta + tsec)
                    if not clean(vb) or vb >= va:
                        continue
                    idx += 1
                    if idx % 4:
                        continue
                    n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 29) % len(NAMES)]
                    city = CITIES[idx % len(CITIES)]
                    out.append(("race", "MEDIUM", f"In a {D} m race in {city}, {n1.split()[0]} runs at {va} m/s. Giving {n2.split()[0]} a start of {h} m, {n1.split()[0]} still beats {n2.split()[0]} by {tsec} seconds. {n2.split()[0]}'s speed (m/s) is:", u(vb, "m/s"), [u(va, "m/s"), u(vb + 1, "m/s"), u(Fraction(D - h, ta), "m/s")], f"{n1.split()[0]} takes {ta} s; {n2.split()[0]} covers {D-h} m in {ta+tsec} s at {num(vb)} m/s."))
    # MEDIUM three-runner chain same race
    for D in (100, 200, 400, 500, 1000, 1500, 1200):
        for x in (10, 20, 50, 100, 150, 75, 80, 120):
            for y in (10, 20, 25, 50, 75, 60, 40):
                if x + y >= D:
                    continue
                bd = D - x
                cd = Fraction(bd * (D - y), D)
                margin = D - cd
                if not clean(margin):
                    continue
                idx += 1
                if idx % 4:
                    continue
                n1, n2, n3 = NAMES[idx % len(NAMES)], NAMES[(idx + 41) % len(NAMES)], NAMES[(idx + 83) % len(NAMES)]
                city = CITIES[idx % len(CITIES)]
                out.append(("race", "MEDIUM", f"In a {D} m race in {city}, {n1.split()[0]} beats {n2.split()[0]} by {x} m and {n2.split()[0]} beats {n3.split()[0]} by {y} m. {n1.split()[0]} beats {n3.split()[0]} by:", u(margin, "m"), [u(x + y, "m"), u(margin + 5, "m"), u(D - x, "m")], f"Distances in {n1.split()[0]}'s time: {n2.split()[0]} {bd} m, {n3.split()[0]} {num(cd)} m; margin = {num(margin)} m."))
    # MEDIUM circular meetings
    for L in (200, 300, 400, 500, 600, 800, 1000, 1200):
        for v1, v2 in [(6, 10), (4, 6), (8, 12), (5, 9), (3, 7), (10, 14), (2, 6), (7, 11)]:
            idx += 1
            if idx % 4:
                continue
            n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 47) % len(NAMES)]
            city = CITIES[idx % len(CITIES)]
            if idx % 2:
                t = Fraction(L, v1 + v2)
                if not clean(t):
                    continue
                out.append(("race", "MEDIUM", f"On a circular track of {L} m in {city}, {n1.split()[0]} ({v1} m/s) and {n2.split()[0]} ({v2} m/s) start together in opposite directions. They meet first after:", u(t, "seconds"), [u(Fraction(L, abs(v1 - v2)), "seconds"), u(t + 5, "seconds"), u(Fraction(L, v2), "seconds")], f"Closing speed {v1+v2} m/s over {L} m gives {num(t)} seconds."))
            else:
                t = Fraction(L, abs(v1 - v2))
                if not clean(t):
                    continue
                out.append(("race", "MEDIUM", f"{n1.split()[0]} ({v1} m/s) and {n2.split()[0]} ({v2} m/s) start together on a {L} m circular track in {city}, running the same way. First meeting again is after:", u(t, "seconds"), [u(Fraction(L, v1 + v2), "seconds"), u(t + 10, "seconds"), u(Fraction(L, v1), "seconds")], f"Relative speed {abs(v1-v2)} m/s over {L} m takes {num(t)} seconds."))
    # HARD stronger ratio + lead -> winning post/meeting distance
    for p, q in [(5, 2), (4, 3), (3, 2), (8, 3), (7, 2), (5, 3), (3, 1)]:
        for lead in (30, 40, 50, 60, 80, 100, 160, 90, 120):
            # faster = p/q times slower; meeting distance from start (slower's start = faster's start? lead given to slower)
            # dead-heat race length from faster start = lead * p/(p-q); meeting point from slower start when faster catches = lead*q/(p-q)? Present: winning post for dead heat
            dist = Fraction(lead * p, p - q)
            if not clean(dist):
                continue
            idx += 1
            if idx % 3:
                continue
            n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 39) % len(NAMES)]
            city = CITIES[idx % len(CITIES)]
            if idx % 2:
                out.append(("race", "HARD", f"{n1.split()[0]} runs {frac_str(Fraction(p,q))} times as fast as {n2.split()[0]}. If {n1.split()[0]} gives {n2.split()[0]} a lead of {lead} m in {city}, the winning post (from the faster runner's start) for a dead heat is:", u(dist, "m"), [u(lead * q, "m") if False else u(Fraction(lead * q, p - q), "m"), u(dist + 20, "m"), u(lead * p, "m")], f"Equal times: race length = lead x {p}/({p}-{q}) = {num(dist)} m."))
            else:
                meet_from_fast = dist  # faster catches slower after covering dist? faster runs dist, slower runs dist-lead; times equal
                out.append(("race", "HARD", f"In {city}, {n1.split()[0]} is {frac_str(Fraction(p,q))} times as fast as {n2.split()[0]}. With a lead of {lead} m to {n2.split()[0]}, {n1.split()[0]} draws level with {n2.split()[0]} after running:", u(meet_from_fast, "m"), [u(Fraction(lead * q, p - q), "m"), u(meet_from_fast + 10, "m"), u(lead * p, "m")], f"Level after faster covers {num(meet_from_fast)} m while slower covers {num(dist-lead)} m."))
    # HARD margin rescaling to different race length (two-stage chain)
    for D1, x, D2, y, Dt in [(500, 50, 600, 60, 400), (1000, 100, 500, 50, 800), (1500, 150, 1500, 75, 1000), (400, 40, 800, 60, 600), (1200, 100, 600, 100, 720), (800, 80, 400, 30, 1000)]:
        rAB = Fraction(D1 - x, D1)
        rBC = Fraction(D2 - y, D2)
        cdist = Dt * rAB * rBC
        margin = Dt - cdist
        if not clean(margin):
            continue
        idx += 1
        if idx % 2:
            continue
        n1, n2, n3 = NAMES[idx % len(NAMES)], NAMES[(idx + 43) % len(NAMES)], NAMES[(idx + 79) % len(NAMES)]
        city = CITIES[idx % len(CITIES)]
        out.append(("race", "HARD", f"In {city}, over {D1} m {n1.split()[0]} beats {n2.split()[0]} by {x} m; over {D2} m {n2.split()[0]} beats {n3.split()[0]} by {y} m. Over {Dt} m, {n1.split()[0]} beats {n3.split()[0]} by:", u(margin, "m"), [u(x + y, "m"), u(margin + 5, "m"), u(Fraction(Dt * (D1 - x), D1) - 0, "m")], f"Speed-cover fractions {num(rAB)} and {num(rBC)} over {Dt} m leave {n3.split()[0]} at {num(cdist)} m; margin = {num(margin)} m."))
    # HARD starting point LCM (lap times)
    def lcm(a, b):
        return a * b // gcd(a, b)
    for t1, t2 in [(75, 60), (45, 36), (50, 40), (80, 100), (24, 36), (70, 105), (90, 60), (33, 44)]:
        Lsec = lcm(t1, t2)
        idx += 1
        if idx % 2:
            continue
        n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 37) % len(NAMES)]
        city = CITIES[idx % len(CITIES)]
        out.append(("race", "HARD", f"On a circular track in {city}, {n1.split()[0]} completes a lap in {t1} seconds and {n2.split()[0]} in {t2} seconds, both running the same way from the same point. They are together again at the starting point after:", u(Lsec, "seconds"), [u(t1 + t2, "seconds"), u(Lsec + t1, "seconds"), u(lcm(t1, t2) // 2 if Lsec % 2 == 0 else Lsec + 5, "seconds")], f"LCM({t1},{t2}) = {Lsec} seconds."))
    # HARD distinct crossing points
    for v1, v2 in [(20, 30), (12, 18), (15, 25), (24, 36), (10, 15), (14, 21), (18, 27), (16, 24)]:
        idx += 1
        n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 41) % len(NAMES)]
        city = CITIES[idx % len(CITIES)]
        g = gcd(v1, v2)
        if idx % 2:
            pts = (v1 + v2) // g
            out.append(("race", "HARD", f"{n1.split()[0]} ({v1} m/s) and {n2.split()[0]} ({v2} m/s) start together on a circular track in {city} in opposite directions. Number of distinct points where they cross is:", str(pts), [str(pts + 1), str(abs(v1 - v2) // g), str(pts * 2)], f"Distinct crossing points = ({v1}+{v2})/gcd = {pts}."))
        else:
            pts = abs(v1 - v2) // g
            if pts == 0:
                continue
            out.append(("race", "HARD", f"On a circular track in {city}, {n1.split()[0]} at {v1} m/s and {n2.split()[0]} at {v2} m/s run the same way from one point. They cross each other at how many distinct points?", str(pts), [str(pts + 1), str((v1 + v2) // g), str(max(1, pts - 1))], f"Distinct points = |{v1}-{v2}|/gcd = {pts}."))
    # HARD passes count in long race
    for L, R_k, p, q in [(400, 50, 5, 4), (700, 420, 6, 5), (800, 18, None, None), (500, 25, 5, 3), (1000, 60, 7, 5)]:
        idx += 1
        n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 53) % len(NAMES)]
        city = CITIES[idx % len(CITIES)]
        if p:
            total_laps_fast = Fraction(R_k * 1000, L) * p / (p + q) * 0 + Fraction(R_k * 1000 * p, L * (p + q)) * 0  # placeholder avoided below
            # passes = relative laps gained by winner over race: winner laps = R/(L) * (share) -> use laps proportional: passes = (R/L)*(p-q)/p when race length is winner distance
            passes = Fraction(R_k * 1000, L) * Fraction(p - q, p)
            if passes.denominator != 1:
                continue
            out.append(("race", "HARD", f"{n1.split()[0]} and {n2.split()[0]} race {R_k} km on a round course of {L} m in {city}, speeds in ratio {p}:{q} (same direction). Number of times the winner passes the other is:", u(passes, "times"), [u(passes + 1, "times"), u(passes - 1 if passes.denominator == 1 and passes > 1 else passes + 2, "times"), u(Fraction(R_k * 1000, L), "times")], f"Winner completes {num(Fraction(R_k*1000, L))} laps, gaining {num(passes)} laps on the slower runner."))
    # HARD time head-start dead heat
    for D, vq, S in [(400, 2, 2), (500, 4, 5), (600, 5, 10), (800, 8, 10), (300, 3, 5), (1000, 10, 8), (450, 6, 5)]:
        tq = Fraction(D, vq)
        tp = tq - S
        if tp <= 0 or not clean(tp):
            continue
        idx += 1
        if idx % 3:
            continue
        n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 37) % len(NAMES)]
        city = CITIES[idx % len(CITIES)]
        vp = Fraction(D) / tp
        if idx % 2:
            out.append(("race", "HARD", f"In a {D} m race in {city}, {n1.split()[0]} gives {n2.split()[0]} a head start of {S} seconds, yet both finish together. If {n2.split()[0]} runs at {vq} m/s, {n1.split()[0]}'s finishing time is:", u(tp, "seconds"), [u(tq, "seconds"), u(tp + S, "seconds"), u(tp + 5, "seconds")], f"{n2.split()[0]} takes {D}/{vq} = {num(tq)} s; {n1.split()[0]} takes {num(tq)}-{S} = {num(tp)} seconds."))
        else:
            if not clean(vp):
                continue
            out.append(("race", "HARD", f"{n1.split()[0]} gives {n2.split()[0]} a {S}-second head start in a {D} m race in {city} and they dead-heat. {n2.split()[0]}'s speed is {vq} m/s; {n1.split()[0]}'s speed (m/s) is:", u(vp, "m/s"), [u(vq, "m/s"), u(vp + 1, "m/s"), u(Fraction(vq * D, D - vq * S) if D != vq * S else vp + 2, "m/s")], f"{n1.split()[0]} time = {D}/{vq}-{S} = {num(tp)} s; speed = {D}/{num(tp)} = {num(vp)} m/s."))
    # HARD two-condition starts -> winner time (construct from speeds)
    for va, vb, x2 in [(25, 16, 150), (20, 15, 100), (30, 22, 200), (18, 12, 90), (35, 25, 250)]:
        for D in (1000, 1200, 1500, 800, 2000):
            # dead heat start x validates vb = va*(D-x)/D -> recompute vb from D,x2 instead; choose D,x2 giving clean vb with given va? Use constructed vb:
            vb2 = Fraction(va * (D - x2), D)
            if vb2.denominator != 1 or vb2 <= 0 or vb2 >= va:
                continue
            for x1 in (x2 // 2, x2 // 4, 50, 80):
                if x1 >= x2 or x1 <= 0:
                    continue
                t_diff = Fraction(D - x1, vb2) - Fraction(D, va)
                if not clean(t_diff) or t_diff <= 0 or t_diff.denominator != 1:
                    continue
                idx += 1
                if idx % 3:
                    continue
                n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 43) % len(NAMES)]
                city = CITIES[idx % len(CITIES)]
                out.append(("race", "HARD", f"In a {D} m race in {city}, giving {n2.split()[0]} a start of {x1} m lets {n1.split()[0]} win by {num(t_diff)} seconds; a start of {x2} m produces a dead heat. Time taken by {n1.split()[0]} over {D} m is:", u(Fraction(D, va), "seconds"), [u(Fraction(D, vb2), "seconds"), u(Fraction(D, va) + t_diff, "seconds"), u(Fraction(D, va) + 5, "seconds")], f"Dead-heat start gives speed ratio; with {x1} m start the margin is {num(t_diff)} s; {n1.split()[0]} time = {D}/{va} = {num(Fraction(D,va))} seconds."))
    return out


def main():
    existing = json.loads((OUT / "existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    registry = Registry(existing, semantic_threshold=0.93)
    print(f"existing registry rows: {len(existing)}")
    cands = train_candidates() + boat_candidates() + di_candidates() + race_candidates()
    print(f"total candidates: {len(cands)}")
    rng = random.Random("batch4-2026")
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
        issues = validate_question(ch, diff, r["question_text"], r["options"][r["correct_option"]], [r["options"][k] for k in "ABCD"], r["explanation"], registry)
        if issues:
            for iss in issues:
                rej[iss.code] += 1
            continue
        registry.add(r["question_text"])
        accepted.append(r)
        counts[(ch, diff)] += 1
    accepted.sort(key=lambda r: (CHAPTERS.index(r["chapter_slug"]), DIFFS.index(r["difficulty"]), r["question_text"]))
    (OUT / "generated_batch4.json").write_text(json.dumps(accepted, ensure_ascii=False, indent=2), encoding="utf-8")
    print("accepted", len(accepted))
    for ch in CHAPTERS:
        for d in DIFFS:
            print(ch, d, counts[(ch, d)], "/", TARGETS[(ch, d)])
    print("rejections", dict(rej.most_common(12)))


if __name__ == "__main__":
    main()
