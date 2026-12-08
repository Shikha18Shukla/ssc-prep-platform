"""Batch 3 fill: Pipe (especially MEDIUM/HARD) and Speed (MEDIUM/HARD) gaps."""
from __future__ import annotations
import json, random, sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import generate_pdf_completion_batch3 as G  # noqa: E402
from arithmetic_completion_validate import Registry, validate_question  # noqa: E402

OUT = G.OUT
TARGETS = G.TARGETS
num, money, clean, frac_str, u, rec = G.num, G.money, G.clean, G.frac_str, G.u, G.rec
NAMES, CITIES = G.NAMES, G.CITIES


def pipe_fill():
    out = []
    idx = 10000
    # EASY/MEDIUM extra inlet pairs & inlet+outlet with wide loops (clean filter)
    for a in range(3, 61):
        for b in range(3, 61):
            if a == b:
                continue
            idx += 1
            if idx % 5:
                continue
            city = CITIES[idx % len(CITIES)]
            ans = Fraction(a * b, a + b)
            if not clean(ans) or ans <= 1:
                continue
            kind = idx % 5
            diff = "EASY" if idx % 2 else "MEDIUM"
            if kind == 0:
                out.append(("pipe-and-cistern", diff, f"A municipal pump in {city} fills a reservoir in {a} hours through one main; a second main alone needs {b} hours. Both mains opened together fill it in:", u(ans, "hours"), [u(a, "hours"), u(b, "hours"), u(ans + 1, "hours")], f"Rates 1/{a} and 1/{b} together fill in {a}x{b}/({a}+{b}) = {num(ans)} hours."))
            elif kind == 1:
                out.append(("pipe-and-cistern", diff, f"Hoses at a {city} depot fill a tanker in {a} minutes and {b} minutes separately. Jointly they fill it in:", u(ans, "minutes"), [u(a, "minutes"), u(ans + 2, "minutes"), u(b, "minutes")], f"Combined rate 1/{a}+1/{b} fills in {num(ans)} minutes."))
            elif kind == 2:
                out.append(("pipe-and-cistern", diff, f"In {city}, headers P and Q fill a storage tank in {a} hours and {b} hours. With P and Q both flowing, the tank fills in:", u(ans, "hours"), [u(Fraction(a + b, 2), "hours"), u(ans + 1, "hours"), u(a, "hours")], f"Joint time = {a*b}/({a}+{b}) = {num(ans)} hours."))
            elif kind == 3:
                out.append(("pipe-and-cistern", diff, f"Two feeder pipes in {city} can fill a sump in {a} hours and {b} hours. Opened at once they fill it in:", u(ans, "hours"), [u(b, "hours"), u(ans + 1, "hours"), u(a * b, "hours")], f"Together: 1/{a}+1/{b} per hour, i.e. {num(ans)} hours."))
            else:
                out.append(("pipe-and-cistern", diff, f"From empty, a {city} overhead tank is filled by inlet A in {a} hours and inlet B in {b} hours. A and B together take:", u(ans, "hours"), [u(Fraction(a * b, a + b) + 1, "hours"), u(a, "hours"), u(b, "hours")], f"A+B rate = 1/{a}+1/{b}; time = {num(ans)} hours."))
    for a in range(4, 41):
        for b in range(a + 2, 81):
            idx += 1
            if idx % 6:
                continue
            city = CITIES[idx % len(CITIES)]
            ans = Fraction(a * b, b - a)
            if not clean(ans):
                continue
            diff = "MEDIUM" if idx % 3 else "EASY"
            kind = idx % 4
            if kind == 0:
                out.append(("pipe-and-cistern", diff, f"In {city}, a filling main takes {a} hours and a drain takes {b} hours on the same tank. Both open on an empty tank fill it in:", u(ans, "hours"), [u(a, "hours"), u(b, "hours"), u(ans + 1, "hours")], f"Net rate 1/{a}-1/{b} fills in {num(ans)} hours."))
            elif kind == 1:
                out.append(("pipe-and-cistern", diff, f"An inlet in {city} fills in {a} minutes; an outlet empties the same cistern in {b} minutes. Together from empty they fill in:", u(ans, "minutes"), [u(a, "minutes"), u(ans + 2, "minutes"), u(b, "minutes")], f"1/{a}-1/{b} net fills in {num(ans)} minutes."))
            elif kind == 2:
                out.append(("pipe-and-cistern", diff, f"Reservoir in {city}: inlet alone {a} hours, outlet alone {b} hours. Run together from empty, filling time is:", u(ans, "hours"), [u(b, "hours"), u(ans - 1, "hours"), u(a, "hours")], f"Effective rate 1/{a}-1/{b} gives {num(ans)} hours."))
            else:
                out.append(("pipe-and-cistern", diff, f"A supply pipe ({a} h) and a waste pipe ({b} h) act on a {city} tank. Both open, the empty tank fills in:", u(ans, "hours"), [u(a, "hours"), u(ans + 1, "hours"), u(b, "hours")], f"Net filling rate 1/{a}-1/{b}; time = {num(ans)} hours."))
    # MEDIUM extra triples loops
    for a in range(5, 31, 1):
        for b in range(6, 36, 2):
            for c in range(10, 61, 5):
                idx += 1
                if idx % 9:
                    continue
                net = Fraction(1, a) + Fraction(1, b) - Fraction(1, c)
                if net <= 0:
                    continue
                ans = 1 / net
                if not clean(ans):
                    continue
                city = CITIES[idx % len(CITIES)]
                if idx % 2:
                    out.append(("pipe-and-cistern", "MEDIUM", f"In {city}, two inlets fill in {a} and {b} hours with an outlet emptying in {c} hours. All open together on an empty tank, filling time is:", u(ans, "hours"), [u(a, "hours"), u(ans + 1, "hours"), u(c, "hours")], f"Net rate 1/{a}+1/{b}-1/{c} fills in {num(ans)} hours."))
                else:
                    out.append(("pipe-and-cistern", "MEDIUM", f"Three pipes in {city} act on one tank: fill {a} h, fill {b} h, empty {c} h. From empty with all open, the tank fills in:", u(ans, "hours"), [u(b, "hours"), u(ans + 2, "hours"), u(Fraction(a * b, a + b), "hours")], f"Combined signed rate gives filling time {num(ans)} hours."))
    # MEDIUM together+inlet -> outlet alone; together+outlet -> inlet alone
    for a in range(6, 31):
        for T in range(8, 41):
            idx += 1
            if idx % 7:
                continue
            # inlet a alone, inlet+outlet together net T (T>a) -> outlet b: 1/b = 1/a - 1/T
            ob = Fraction(1, a) - Fraction(1, T)
            if ob <= 0:
                continue
            b = 1 / ob
            if b.denominator != 1:
                continue
            city = CITIES[idx % len(CITIES)]
            out.append(("pipe-and-cistern", "MEDIUM", f"In {city} an inlet alone fills a tank in {a} hours. With an outlet also open the net filling time from empty is {T} hours. The outlet alone empties the tank in:", u(b, "hours"), [u(T, "hours"), u(a, "hours"), u(b + 1, "hours")], f"Outlet rate = 1/{a} - 1/{T} = 1/{num(b)}; empties in {num(b)} hours."))
    for T in range(5, 26):
        for b in range(T + 3, 71):
            idx += 1
            if idx % 8:
                continue
            # inlet+outlet net T, outlet b alone -> inlet a: 1/a = 1/T + 1/b
            ia = Fraction(1, T) + Fraction(1, b)
            a = 1 / ia
            if a.denominator != 1:
                continue
            city = CITIES[idx % len(CITIES)]
            out.append(("pipe-and-cistern", "MEDIUM", f"In {city}, an inlet and an outlet together (net) fill a tank in {T} hours; the outlet alone empties it in {b} hours. The inlet alone fills it in:", u(a, "hours"), [u(T, "hours"), u(b, "hours"), u(a + 1, "hours")], f"Inlet rate = 1/{T}+1/{b} = 1/{num(a)}; filling time = {num(a)} hours."))
    # MEDIUM/HARD litres-per-hour triples with minute answers
    for r1 in (60, 75, 90, 120, 150, 180, 200, 240):
        for r2 in (40, 60, 80, 100, 120, 160):
            for r3 in (30, 50, 60, 90, 120):
                net = r1 + r2 - r3
                if net <= 0:
                    continue
                for C in (600, 900, 1200, 1500, 1800, 2400, 3000, 3600):
                    ans_h = Fraction(C, net)
                    if not clean(ans_h):
                        continue
                    idx += 1
                    if idx % 4:
                        continue
                    city = CITIES[idx % len(CITIES)]
                    if idx % 2:
                        out.append(("pipe-and-cistern", "MEDIUM", f"In {city}, inflows of {r1} and {r2} litres/hour with outflow of {r3} litres/hour act on a {C}-litre tank. Filling time from empty is:", u(ans_h, "hours"), [u(Fraction(C, r1 + r2), "hours"), u(ans_h + 1, "hours"), u(Fraction(C, r3), "hours")], f"Net {net} litres/hour fills {C} litres in {num(ans_h)} hours."))
                    else:
                        out.append(("pipe-and-cistern", "HARD", f"A {C}-litre reservoir in {city} receives {r1} L/h and {r2} L/h while {r3} L/h drains away. Time to fill from empty is:", u(ans_h, "hours"), [u(ans_h + 1, "hours"), u(Fraction(C, r1), "hours"), u(Fraction(C, net + r3), "hours")], f"Net inflow {net} litres/hour; time = {C}/{net} = {num(ans_h)} hours."))
    # HARD cycle of three pipes (A, B, outlet repeating) simulate
    for a, b, c in [(10, 20, 30), (8, 16, 24), (12, 18, 36), (15, 30, 20), (9, 18, 27), (20, 30, 40)]:
        rates = [Fraction(1, a), Fraction(1, b), Fraction(-1, c)]
        done = Fraction(0); hour = 0; ans = None
        while hour < 600:
            r = rates[hour % 3]
            if r > 0 and done + r >= 1:
                ans = Fraction(hour) + (1 - done) / r
                break
            done += r
            if done < 0:
                done = Fraction(0)
            hour += 1
        if ans is None or not clean(ans):
            continue
        idx += 1
        city = CITIES[idx % len(CITIES)]
        out.append(("pipe-and-cistern", "HARD", f"In {city}, three pipes operate in rotation, one hour each: inlet A (alone {a} h), inlet B (alone {b} h), outlet C (alone {c} h emptying). Starting with A, the empty tank fills in:", u(ans, "hours"), [u(ans + 1, "hours"), u(Fraction(a), "hours"), u(ans - 1, "hours")], f"Hourly rotation rates 1/{a}, 1/{b}, -1/{c} fill the tank in {num(ans)} hours."))
    # HARD leak develops midway
    for fill, leak_empty, t1 in [(10, 30, 3), (12, 36, 4), (8, 24, 2), (15, 45, 5), (20, 60, 4), (9, 27, 3)]:
        filled = Fraction(t1, fill)
        net2 = Fraction(1, fill) - Fraction(1, leak_empty)
        rem = (1 - filled) / net2
        total = t1 + rem
        if not clean(total):
            continue
        idx += 1
        city = CITIES[idx % len(CITIES)]
        out.append(("pipe-and-cistern", "HARD", f"In {city}, a pipe fills a tank in {fill} hours. After {t1} hours a leak appears that alone would empty the full tank in {leak_empty} hours. Total filling time from empty is:", u(total, "hours"), [u(rem, "hours"), u(fill, "hours"), u(total + 1, "hours")], f"First fills {frac_str(filled)}; then net rate 1/{fill}-1/{leak_empty} needs {num(rem)} h more; total {num(total)} hours."))
    # HARD stage: A alone, then A+B, outlet throughout (two-stage)
    for a, b, c, t1 in [(12, 24, 36, 3), (10, 20, 30, 2), (15, 30, 60, 4), (9, 18, 27, 3), (20, 40, 60, 5)]:
        filled = Fraction(t1, a) - Fraction(t1, c) if t1 < c else None
        if filled is None or filled <= 0 or filled >= 1:
            continue
        net2 = Fraction(1, a) + Fraction(1, b) - Fraction(1, c)
        if net2 <= 0:
            continue
        rem = (1 - filled) / net2
        total = t1 + rem
        if not clean(rem) or not clean(total):
            continue
        idx += 1
        city = CITIES[idx % len(CITIES)]
        out.append(("pipe-and-cistern", "HARD", f"In {city}, inlet A (alone {a} h) and outlet C (alone {c} h) run first for {t1} hours; then inlet B (alone {b} h) joins, all three continuing. Total filling time from empty is:", u(total, "hours"), [u(fill if False else rem, "hours"), u(a, "hours"), u(total + 1, "hours")], f"Stage 1 net fills {frac_str(filled)}; stage 2 net rate 1/{a}+1/{b}-1/{c} needs {num(rem)} h; total {num(total)} hours."))
    # HARD half-tank rate change: pipe fills at rate r1 until half, then r2 (litres)
    for r1, r2, C in [(100, 150, 1000), (120, 80, 1200), (90, 135, 900), (200, 100, 2000), (75, 125, 1000)]:
        half = Fraction(C, 2)
        t = half / r1 + half / r2
        if not clean(t):
            continue
        idx += 1
        city = CITIES[idx % len(CITIES)]
        out.append(("pipe-and-cistern", "HARD", f"In {city}, a {C}-litre tank fills at {r1} litres/hour until half full, then at {r2} litres/hour. Total filling time is:", u(t, "hours"), [u(Fraction(C, r1), "hours"), u(t + 1, "hours"), u(Fraction(C, r2), "hours")], f"Halves take {num(half/r1)} h and {num(half/r2)} h; total = {num(t)} hours."))
    return out


def speed_fill():
    out = []
    idx = 20000
    vehicles = ["car", "bus", "motorcycle", "truck", "auto-rickshaw", "cyclist", "van", "taxi", "tempo", "scooter"]
    # MEDIUM relative speed same-direction + meeting variants wide loops
    for v1 in range(25, 96, 1):
        for v2 in range(20, 91, 1):
            if abs(v1 - v2) < 5:
                continue
            idx += 1
            if idx % 11:
                continue
            veh1, veh2 = vehicles[idx % 10], vehicles[(idx + 4) % 10]
            c1, c2 = CITIES[idx % len(CITIES)], CITIES[(idx + 6) % len(CITIES)]
            hi, lo = max(v1, v2), min(v1, v2)
            kind = idx % 3
            if kind == 0:
                out.append(("speed-time-and-distance", "MEDIUM", f"On a {c1} road, a {veh1} at {hi} km/h and a {veh2} at {lo} km/h travel in the same direction. Their relative speed is:", u(hi - lo, "km/h"), [u(hi + lo, "km/h"), u(hi, "km/h"), u(hi - lo + 2, "km/h")], f"Same-direction relative speed = {hi}-{lo} = {hi-lo} km/h."))
            elif kind == 1:
                out.append(("speed-time-and-distance", "MEDIUM", f"A {veh1} ({v1} km/h) and a {veh2} ({v2} km/h) approach each other between {c1} and {c2}. Closing (relative) speed is:", u(v1 + v2, "km/h"), [u(abs(v1 - v2), "km/h"), u(v1 + v2 + 5, "km/h"), u(max(v1, v2), "km/h")], f"Opposite-direction relative speed = {v1}+{v2} = {v1+v2} km/h."))
            else:
                out.append(("speed-time-and-distance", "MEDIUM", f"Near {c1}, a {veh1} at {hi} km/h overtakes a {veh2} at {lo} km/h going the same way. Relative speed is:", u(hi - lo, "km/h"), [u(hi + lo, "km/h"), u(lo, "km/h"), u(hi - lo - 1, "km/h")], f"Relative speed = {hi}-{lo} = {hi-lo} km/h."))
    # MEDIUM avg speed three legs (distances)
    for _ in range(4000):
        idx += 1
        v1 = random.Random(idx * 7 + 1).choice([30, 36, 40, 45, 48, 50, 54, 60, 72, 80, 90])
        rr = random.Random(idx * 13 + 5)
        v2 = rr.choice([30, 36, 40, 45, 48, 50, 54, 60, 72, 80])
        v3 = rr.choice([35, 42, 55, 65, 70, 75, 85, 95])
        d1 = rr.choice([60, 80, 90, 100, 120, 150, 180, 200])
        d2 = rr.choice([50, 75, 100, 120, 150])
        d3 = rr.choice([40, 60, 80, 100, 140])
        T = Fraction(d1, v1) + Fraction(d2, v2) + Fraction(d3, v3)
        D = d1 + d2 + d3
        avg = Fraction(D) / T
        if not clean(T) or not clean(avg):
            continue
        veh = vehicles[idx % 10]; city = CITIES[idx % len(CITIES)]
        name = NAMES[idx % 400].split()[0]
        if idx % 2:
            out.append(("speed-time-and-distance", "MEDIUM", f"{name}'s {veh} covers {d1} km at {v1} km/h, then {d2} km at {v2} km/h, then {d3} km at {v3} km/h from {city}. Average speed for the whole trip is:", u(avg, "km/h"), [u(Fraction(v1 + v2 + v3, 3), "km/h"), u(avg + 3, "km/h"), u(v2, "km/h")], f"Total {D} km in {num(T)} hours; average = {num(avg)} km/h."))
        else:
            out.append(("speed-time-and-distance", "MEDIUM", f"A {veh} route from {city} has legs {d1} km @ {v1} km/h, {d2} km @ {v2} km/h and {d3} km @ {v3} km/h. Overall average speed is:", u(avg, "km/h"), [u(v1, "km/h"), u(avg - 2, "km/h"), u(Fraction(v1 + v2 + v3, 3), "km/h")], f"{D} km in {num(T)} hours gives average {num(avg)} km/h."))
    # MEDIUM delayed second starter meeting
    for v1, v2, D, delay in [(40, 60, 300, 1), (50, 70, 360, 1), (45, 65, 275, 1), (60, 80, 500, 2), (36, 60, 264, Fraction(1, 2)), (72, 88, 640, 1), (55, 75, 390, 1)]:
        # A starts at t=0 from c1 at v1; B starts delay later from c2 at v2 toward. When B starts, A has covered v1*delay; remaining gap; meet time after B start:
        gap = D - v1 * delay
        if gap <= 0:
            continue
        tm = Fraction(gap, v1 + v2)
        if not clean(tm):
            continue
        idx += 1
        veh1, veh2 = vehicles[idx % 10], vehicles[(idx + 3) % 10]
        c1, c2 = CITIES[idx % len(CITIES)], CITIES[(idx + 9) % len(CITIES)]
        out.append(("speed-time-and-distance", "MEDIUM", f"A {veh1} leaves {c1} at {v1} km/h towards {c2} ({D} km away). {num(delay)} hours later a {veh2} leaves {c2} at {v2} km/h towards {c1}. The {veh2} meets the first after:", u(tm, "hours"), [u(tm + 1, "hours"), u(Fraction(D, v1 + v2), "hours"), u(tm + delay, "hours")], f"Gap when second starts = {D}-{num(v1*delay)} = {num(gap)} km; closing speed {v1+v2}; time = {num(tm)} hours."))
    # MEDIUM two-stage: first leg time given, remainder distance/time
    for v1, t1, v2 in [(50, 2, 75), (40, 3, 60), (60, 2, 45), (72, 1, 54), (45, 2, 90), (36, 3, 48)]:
        for d2 in (90, 120, 150, 180, 210, 240):
            t2 = Fraction(d2, v2)
            if not clean(t2):
                continue
            idx += 1
            veh = vehicles[idx % 10]; city = CITIES[idx % len(CITIES)]
            d1 = v1 * t1
            if idx % 2:
                out.append(("speed-time-and-distance", "MEDIUM", f"A {veh} from {city} drives {t1} hours at {v1} km/h, then {d2} km at {v2} km/h. Total journey time is:", u(Fraction(t1) + t2, "hours"), [u(t2, "hours"), u(Fraction(t1) + t2 + 1, "hours"), u(Fraction(d1 + d2, v1), "hours")], f"Second leg takes {d2}/{v2} = {num(t2)} hours; total = {num(Fraction(t1)+t2)} hours."))
            else:
                out.append(("speed-time-and-distance", "MEDIUM", f"From {city}, a {veh} travels {t1} h at {v1} km/h then covers {d2} km at {v2} km/h. Total distance is:", u(d1 + d2, "km"), [u(d1, "km"), u(d1 + d2 + v2, "km"), u(d2, "km")], f"First leg {v1}x{t1} = {d1} km; total = {d1}+{d2} = {d1+d2} km."))
    # HARD time-difference between two speeds -> distance
    for v1, v2 in [(40, 50), (45, 60), (36, 48), (50, 75), (60, 80), (30, 50), (55, 66), (42, 63)]:
        for D in (120, 150, 180, 200, 240, 300, 360, 400):
            diff_h = Fraction(D, v1) - Fraction(D, v2)
            if diff_h <= 0 or not clean(diff_h):
                continue
            idx += 1
            veh = vehicles[idx % 10]; city = CITIES[idx % len(CITIES)]
            name = NAMES[idx % 400].split()[0]
            if idx % 2:
                out.append(("speed-time-and-distance", "HARD", f"{name}'s {veh} takes {num(diff_h)} hours longer over a {city} route at {v1} km/h than at {v2} km/h. Route length is:", u(D, "km"), [u(D + 20, "km"), u(D - 10, "km"), u(Fraction(D * v1, v2), "km")], f"D/{v1}-D/{v2} = {num(diff_h)} hours gives D = {D} km."))
            else:
                out.append(("speed-time-and-distance", "HARD", f"A {veh} journey from {city} differs by {num(diff_h)} hours between speeds {v1} and {v2} km/h. Distance is:", u(D, "km"), [u(D + 15, "km"), u(v2 * diff_h if diff_h.denominator == 1 else D - 5, "km"), u(D + 1, "km")], f"Time difference {num(diff_h)} hours between {v1} and {v2} km/h implies {D} km."))
    # HARD speed increase % + minutes saved -> distance / normal speed
    for pct in (10, 20, 25, 50, 33):
        for v in (40, 45, 50, 60, 72, 36):
            for t0 in (3, 4, 5, 6, 8, 10):
                t1 = Fraction(t0 * 100, 100 + pct)
                saved = (t0 - t1) * 60
                if not clean(saved) or saved <= 0:
                    continue
                D = v * t0
                idx += 1
                veh = vehicles[idx % 10]; city = CITIES[idx % len(CITIES)]
                name = NAMES[idx % 400].split()[0]
                if idx % 2:
                    out.append(("speed-time-and-distance", "HARD", f"Driving {pct}% faster, {name}'s {veh} from {city} saves {num(saved)} minutes on a trip normally taken at {v} km/h. Trip distance is:", u(D, "km"), [u(D + v, "km"), u(D - 10, "km"), u(Fraction(D * 100, 100 + pct), "km")], f"Normal time {t0} h; faster time {num(t1)} h; distance = {v} x {t0} = {D} km."))
                else:
                    out.append(("speed-time-and-distance", "HARD", f"A {veh} near {city} normally takes {t0} hours for its route. Going {pct}% faster saves {num(saved)} minutes. Normal speed (route {D} km) is:", u(v, "km/h"), [u(Fraction(v * (100 + pct), 100), "km/h"), u(v - 5, "km/h"), u(D, "km/h")], f"Distance = {v} x {t0} = {D} km, so normal speed = {v} km/h."))
    # HARD given average & one leg speed (equal distance) -> other speed (more params)
    for v1 in (36, 40, 45, 48, 50, 55, 60, 64, 72, 75, 80, 90, 100):
        for avg in (30, 32, 36, 40, 42, 45, 48, 50, 54, 56, 60, 64, 66, 70, 72, 75, 80):
            if avg >= 2 * v1 or avg <= 0:
                continue
            v2 = Fraction(avg * v1, 2 * v1 - avg)
            if v2.denominator != 1 or v2 == v1 or v2 < 10 or v2 > 160:
                continue
            idx += 1
            if idx % 3:
                continue
            veh = vehicles[idx % 10]; city = CITIES[idx % len(CITIES)]
            name = NAMES[idx % 400].split()[0]
            out.append(("speed-time-and-distance", "HARD", f"Over equal outward and return distances from {city}, {name}'s {veh} averages {avg} km/h; outward speed is {v1} km/h. Return speed is:", u(v2, "km/h"), [u(v1, "km/h"), u(avg, "km/h"), u(v2 + 4, "km/h")], f"2/{avg} = 1/{v1}+1/v2 gives return speed {num(v2)} km/h."))
    # HARD halt in journey -> total time / average
    for v, D, halt in [(60, 300, 1), (50, 250, Fraction(1, 2)), (72, 360, Fraction(3, 2)), (45, 270, 2), (80, 400, 1), (54, 270, Fraction(1, 2))]:
        run = Fraction(D, v)
        total = run + Fraction(halt)
        avg = Fraction(D) / total
        if not clean(total) or not clean(avg):
            continue
        idx += 1
        veh = vehicles[idx % 10]; city = CITIES[idx % len(CITIES)]
        if idx % 2:
            out.append(("speed-time-and-distance", "HARD", f"A {veh} covers {D} km from {city} at {v} km/h but halts for {num(Fraction(halt))} hours en route. Total journey time is:", u(total, "hours"), [u(run, "hours"), u(total + 1, "hours"), u(run + 2, "hours")], f"Running {D}/{v} = {num(run)} h plus halt {num(Fraction(halt))} h = {num(total)} hours."))
        else:
            out.append(("speed-time-and-distance", "HARD", f"{D} km are driven from {city} at {v} km/h with a {num(Fraction(halt))}-hour halt. Average speed including the halt is:", u(avg, "km/h"), [u(v, "km/h"), u(avg + 4, "km/h"), u(Fraction(D, run) if run else v, "km/h")], f"Total time {num(total)} hours for {D} km gives average {num(avg)} km/h."))
    # HARD head-start chase
    for vf, vs, head in [(65, 50, 1), (70, 55, 1), (60, 45, 2), (80, 60, Fraction(1, 2)), (56, 42, 1), (75, 60, 2)]:
        gap = vs * Fraction(head)
        tcatch = gap / (vf - vs)
        if not clean(tcatch):
            continue
        idx += 1
        veh1, veh2 = vehicles[idx % 10], vehicles[(idx + 5) % 10]
        city = CITIES[idx % len(CITIES)]
        out.append(("speed-time-and-distance", "HARD", f"Near {city}, a {veh2} at {vs} km/h gets a {num(Fraction(head))}-hour head start over a {veh1} at {vf} km/h going the same way. The faster catches up in:", u(tcatch, "hours"), [u(tcatch + 1, "hours"), u(Fraction(gap, vf), "hours"), u(Fraction(gap, vs), "hours")], f"Lead = {num(gap)} km; relative speed {vf-vs} km/h; catch-up in {num(tcatch)} hours."))
    # HARD half at v1, total time given, avg speed given consistency -> ask v2 via total time & distance (construct)
    for v1, v2, D in [(50, 75, 250), (40, 60, 240), (60, 90, 300), (45, 60, 210), (36, 72, 216), (55, 77, 264)]:
        T = Fraction(D, 2 * v1) + Fraction(D, 2 * v2)
        if not clean(T):
            continue
        idx += 1
        veh = vehicles[idx % 10]; city = CITIES[idx % len(CITIES)]
        out.append(("speed-time-and-distance", "HARD", f"Half of a {D} km {veh} journey from {city} is driven at {v1} km/h; the whole {D} km takes {num(T)} hours. Speed on the second half is:", u(v2, "km/h"), [u(v1, "km/h"), u(v2 + 5, "km/h"), u(Fraction(2 * D, 1) / T, "km/h")], f"Second half {D/2} km takes {num(T - Fraction(D, 2*v1))} hours; speed = {v2} km/h."))
    return out


def main():
    existing = json.loads((OUT / "existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    base = json.loads((OUT / "generated_batch3.json").read_text(encoding="utf-8"))
    registry = Registry(existing, semantic_threshold=0.93)
    for r in base:
        registry.add(r["question_text"])
    counts = Counter((r["chapter_slug"], r["difficulty"]) for r in base)
    accepted = []
    rng = random.Random("batch3-fill")
    cands = pipe_fill() + speed_fill()
    rng.shuffle(cands)
    rej = Counter()
    for ch, diff, text, ans, distract, expl in cands:
        if counts[(ch, diff)] >= TARGETS[(ch, diff)]:
            continue
        r = rec(ch, diff, text, ans, distract, expl, rng)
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
    accepted.sort(key=lambda r: (G.CHAPTERS.index(r["chapter_slug"]), G.DIFFS.index(r["difficulty"]), r["question_text"]))
    (OUT / "generated_batch3_part2.json").write_text(json.dumps(accepted, ensure_ascii=False, indent=2), encoding="utf-8")
    # Combined totals (base+fill) for reporting
    tot = Counter((r["chapter_slug"], r["difficulty"]) for r in base + accepted)
    print("fill added", len(accepted))
    for ch in G.CHAPTERS:
        for d in G.DIFFS:
            print(ch, d, tot[(ch, d)], "/", TARGETS[(ch, d)])
    print("rejections", dict(rej.most_common(12)))


if __name__ == "__main__":
    main()
