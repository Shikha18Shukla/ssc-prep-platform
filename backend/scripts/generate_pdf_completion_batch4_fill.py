"""Batch 4 fill: Train MEDIUM/HARD, Boat HARD, DI HARD, Race EASY/HARD gaps."""
from __future__ import annotations
import json, random, sys
from collections import Counter
from fractions import Fraction
from math import gcd
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import generate_pdf_completion_batch4 as G  # noqa: E402
from arithmetic_completion_validate import Registry, validate_question  # noqa: E402

OUT = G.OUT; TARGETS = G.TARGETS
num, money, clean, frac_str, u, rec = G.num, G.money, G.clean, G.frac_str, G.u, G.rec
NAMES, CITIES = G.NAMES, G.CITIES
kmh_to_ms, ms_to_kmh = G.kmh_to_ms, G.ms_to_kmh


def train_fill():
    out = []
    idx = 50000
    ttypes = ["Express train", "Passenger train", "Superfast train", "Freight train", "Intercity train", "Mail train", "Local train", "Rajdhani-type express"]
    # MEDIUM/HARD: two bridges -> length/speed
    for v in (54, 72, 90, 63, 81, 108, 45, 84):
        vms = kmh_to_ms(v)
        for L in (180, 200, 240, 300, 360, 225, 270, 450):
            for B1, B2 in [(300, 600), (400, 900), (250, 750), (500, 1000), (350, 850), (600, 1200), (450, 750)]:
                t1 = Fraction(L + B1) / vms
                t2 = Fraction(L + B2) / vms
                if not (clean(t1) and clean(t2)):
                    continue
                idx += 1
                if idx % 3:
                    continue
                tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
                diff = "HARD" if idx % 2 else "MEDIUM"
                if idx % 4 == 0:
                    out.append(("train", diff, f"A {tt.lower()} near {city} crosses a {B1} m bridge in {num(t1)} seconds and a {B2} m bridge in {num(t2)} seconds. Train length (m) is:", u(L, "m"), [u(B1, "m"), u(L + 40, "m"), u(L - 40, "m")], f"Speed = ({B2}-{B1})/({num(t2)}-{num(t1)}) = {num(vms)} m/s; length = {num(vms)}x{num(t1)}-{B1} = {L} m."))
                else:
                    out.append(("train", diff, f"In {city}, a {tt.lower()} takes {num(t1)} s over a {B1} m bridge and {num(t2)} s over a {B2} m bridge. Its speed (km/h) is:", u(v, "km/h"), [u(v - 18, "km/h"), u(v + 18, "km/h"), u(Fraction(B2 - B1, t2 - t1) * Fraction(18, 5) if t2 != t1 else v + 9, "km/h")], f"Speed = ({B2}-{B1})/({num(t2)}-{num(t1)}) m/s = {v} km/h."))
    # HARD pole + same-direction man -> speed/length given man speed
    for v, um in [(72, 6), (90, 9), (54, 5), (108, 12), (63, 7), (81, 10), (96, 8)]:
        vms, ums = kmh_to_ms(v), Fraction(um) * Fraction(5, 18)
        for L in (240, 300, 360, 200, 270, 450, 225):
            tp = Fraction(L) / vms
            ts = Fraction(L) / (vms - ums)
            if not (clean(tp) and clean(ts)):
                continue
            idx += 1
            if idx % 2:
                continue
            tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
            n1 = NAMES[idx % len(NAMES)].split()[0]
            if idx % 4 == 0:
                out.append(("train", "HARD", f"Near {city}, {n1} watches a {tt.lower()} pass a pole in {num(tp)} seconds; walking in the train's direction at {um} km/h, the train passes {n1} in {num(ts)} seconds. Train speed (km/h) is:", u(v, "km/h"), [u(v - 12, "km/h"), u(v + 12, "km/h"), u(Fraction(L) / ts * Fraction(18, 5) if ts else v, "km/h")], f"From the two times and man speed {um} km/h, train speed solves to {v} km/h."))
            else:
                out.append(("train", "HARD", f"A {L} m {tt.lower()} near {city} passes a pole in {num(tp)} s. A man walking with the train at {um} km/h is passed in {num(ts)} s. Man's speed check aside, train length in metres is:", u(L, "m"), [u(L + 30, "m"), u(L - 30, "m"), u(int(vms * ts) if False else L + 60, "m")], f"Length = speed x pole time = {num(vms)} x {num(tp)} = {L} m."))
    # MEDIUM/HARD stations meeting time + speed ratio -> individual speeds
    for D in (240, 300, 360, 420, 480, 540, 600, 720, 900):
        for ratio in ((1, 1), (2, 3), (3, 5), (5, 3), (4, 5), (3, 2)):
            p, q = ratio
            for T in (3, 4, 5, 6):
                ssum = Fraction(D, T)
                if ssum.denominator != 1:
                    continue
                v1 = ssum * p / (p + q)
                v2 = ssum - v1
                if v1.denominator != 1 or v2.denominator != 1:
                    continue
                idx += 1
                if idx % 3:
                    continue
                c1, c2 = CITIES[idx % len(CITIES)], CITIES[(idx + 4) % len(CITIES)]
                diff = "HARD" if p != q else "MEDIUM"
                if idx % 2:
                    out.append(("train", diff, f"Trains from {c1} and {c2} ({D} km apart) meet after {T} hours when leaving simultaneously towards each other. If their speeds are in the ratio {p}:{q}, the speed from {c1} (km/h) is:", u(v1, "km/h"), [u(v2, "km/h"), u(v1 + 10, "km/h"), u(Fraction(D, 2 * T), "km/h")], f"Combined speed = {D}/{T} = {num(ssum)} km/h split {p}:{q} gives {num(v1)} km/h."))
                else:
                    out.append(("train", diff, f"Two stations {c1} and {c2} are {D} km apart; trains starting towards each other meet in {T} hours with speeds in ratio {p}:{q}. The slower train's speed (km/h) is:", u(min(v1, v2), "km/h"), [u(max(v1, v2), "km/h"), u(min(v1, v2) + 8, "km/h"), u(Fraction(D, T) / 2, "km/h")], f"Speeds sum to {num(ssum)} km/h in ratio {p}:{q}; slower = {num(min(v1,v2))} km/h."))
    # MEDIUM opposite trains: crossing time + lengths -> one speed given other
    for v2 in (54, 63, 72, 81, 45, 90):
        for L1, L2 in [(200, 300), (240, 360), (180, 270), (300, 300), (225, 375), (160, 240)]:
            for v1 in (72, 90, 108, 63, 81, 54, 96):
                t = Fraction(L1 + L2) / kmh_to_ms(v1 + v2)
                if not clean(t):
                    continue
                idx += 1
                if idx % 4:
                    continue
                tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
                out.append(("train", "MEDIUM", f"Near {city}, a {L1} m train completely crosses an oncoming {L2} m train (at {v2} km/h) in {num(t)} seconds. The first train's speed (km/h) is:", u(v1, "km/h"), [u(v2, "km/h"), u(v1 - 12, "km/h"), u(v1 + 12, "km/h")], f"Relative speed = ({L1}+{L2})/{num(t)} m/s = {num(kmh_to_ms(v1+v2))} m/s, so first train = {v1} km/h."))
    # HARD crossing time changes with speed (same platform, two speeds -> length) wider params
    for B in (350, 450, 550, 650, 750, 850, 950, 1100):
        for v1, v2 in [(90, 60), (108, 72), (84, 56), (96, 64), (120, 80)]:
            for t1 in (18, 20, 22, 24, 26, 28, 30, 33, 36, 44):
                dtot = kmh_to_ms(v1) * t1
                t2 = Fraction(dtot) / kmh_to_ms(v2)
                L = dtot - B
                if L <= 60 or L.denominator != 1 or not clean(t2):
                    continue
                idx += 1
                if idx % 3:
                    continue
                tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
                out.append(("train", "HARD", f"A {tt.lower()} crosses a {B} m platform at {city} in {t1} seconds at {v1} km/h and in {num(t2)} seconds at {v2} km/h. Train length (m) is:", u(L, "m"), [u(B, "m"), u(int(dtot), "m"), u(L + 50, "m")], f"Same total distance {num(dtot)} m at both speeds; length = {num(dtot)}-{B} = {num(L)} m."))
    # MEDIUM train crosses pole then platform immediately (two-stage total time)
    for v in (54, 72, 90, 63, 45):
        vms = kmh_to_ms(v)
        for L in (200, 240, 300):
            for B in (400, 600, 800):
                if not clean(Fraction(L) / vms):
                    continue
                idx += 1
                if idx % 4:
                    continue
                tt = ttypes[idx % len(ttypes)]; city = CITIES[idx % len(CITIES)]
                t_pole = Fraction(L) / vms
                t_plat = Fraction(L + B) / vms
                out.append(("train", "MEDIUM", f"A {L} m {tt.lower()} at {v} km/h near {city} first passes a pole and then completely crosses a {B} m platform. Difference between the platform-crossing and pole-crossing times (seconds) is:", u(t_plat - t_pole, "seconds"), [u(t_pole, "seconds"), u(t_plat, "seconds"), u(Fraction(B) / vms + 2, "seconds")], f"Extra distance {B} m at {num(vms)} m/s takes {num(Fraction(B)/vms)} seconds, which is {num(t_plat-t_pole)} seconds."))
    return out


def boat_fill():
    out = []
    idx = 80000
    boats = ["rowboat", "motorboat", "ferry", "canoe", "launch", "speedboat", "houseboat"]
    # HARD two different distances up/down -> still/stream
    for vd, vu in [(20, 12), (18, 10), (24, 16), (15, 9), (28, 20), (16, 12), (22, 14), (26, 18), (30, 22)]:
        still = Fraction(vd + vu, 2); stream = Fraction(vd - vu, 2)
        for d1, d2 in [(120, 80), (100, 60), (150, 90), (80, 48), (200, 120), (90, 54), (160, 96)]:
            td = Fraction(d1, vd); tu = Fraction(d2, vu)
            if not (clean(td) and clean(tu)):
                continue
            idx += 1
            if idx % 2:
                continue
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            n1 = NAMES[idx % len(NAMES)].split()[0]
            if idx % 4 == 0:
                out.append(("boat-and-stream", "HARD", f"{n1}'s {bt} near {city} goes {d1} km downstream in {num(td)} hours and {d2} km upstream in {num(tu)} hours. Still-water speed (km/h) is:", u(still, "km/h"), [u(vd, "km/h"), u(stream, "km/h"), u(still + 2, "km/h")], f"Effective speeds {vd} and {vu} km/h; still = ({vd}+{vu})/2 = {num(still)} km/h."))
            else:
                out.append(("boat-and-stream", "HARD", f"A {bt} near {city} rows {d1} km with the stream in {num(td)} hours and {d2} km against it in {num(tu)} hours. Stream speed (km/h) is:", u(stream, "km/h"), [u(still, "km/h"), u(vu, "km/h"), u(stream + 2, "km/h")], f"Speeds {vd} and {vu} km/h give stream = ({vd}-{vu})/2 = {num(stream)} km/h."))
    # HARD two-statement systems wider (integer times by construction)
    for vd, vu in [(24, 16), (20, 10), (27, 18), (32, 24), (21, 14), (30, 18)]:
        still = Fraction(vd + vu, 2); stream = Fraction(vd - vu, 2)
        for (a, b, cc, d) in [(48, 32, 72, 48), (60, 30, 80, 40), (81, 54, 54, 36), (64, 48, 96, 72), (63, 42, 84, 56), (90, 54, 60, 36)]:
            T1 = Fraction(a, vd) + Fraction(b, vu)
            T2 = Fraction(cc, vd) + Fraction(d, vu)
            if not (T1.denominator == 1 and T2.denominator == 1):
                continue
            idx += 1
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            if idx % 2:
                out.append(("boat-and-stream", "HARD", f"A {bt} at {city} goes {a} km downstream and {b} km upstream in {num(T1)} hours total, and {cc} km downstream with {d} km upstream in {num(T2)} hours. Boat speed in still water (km/h) is:", u(still, "km/h"), [u(vd, "km/h"), u(stream, "km/h"), u(still + 3, "km/h")], f"Solving gives {vd} and {vu} km/h effective; still = {num(still)} km/h."))
            else:
                out.append(("boat-and-stream", "HARD", f"Near {city}, a {bt} covers {a} km downstream + {b} km upstream in {num(T1)} hours, and {cc} km downstream + {d} km upstream in {num(T2)} hours. Current speed (km/h) is:", u(stream, "km/h"), [u(still, "km/h"), u(vd, "km/h"), u(stream + 2, "km/h")], f"Effective speeds {vd}/{vu} km/h; current = {num(stream)} km/h."))
    # HARD round-trip average formula
    for s, c in [(20, 5), (25, 5), (24, 8), (30, 10), (18, 6), (40, 8), (15, 3)]:
        avg = Fraction(s * s - c * c, s)
        if not clean(avg):
            continue
        for D in (100, 150, 200, 250, 300):
            T = Fraction(D, s + c) + Fraction(D, s - c)
            if not clean(T):
                continue
            idx += 1
            if idx % 3:
                continue
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            out.append(("boat-and-stream", "HARD", f"A {bt} (still-water {s} km/h) travels {D} km downstream from {city} and returns upstream against a {c} km/h current. Average speed for the round trip (km/h) is:", u(avg, "km/h"), [u(s, "km/h"), u(avg + 1, "km/h"), u(s - c, "km/h")], f"Round-trip average = (({s}^2-{c}^2)/{s}) = {num(avg)} km/h."))
    # HARD downstream time + upstream time different distances -> times for new distance
    for vd, vu in [(22, 14), (26, 18), (19, 11), (34, 22)]:
        still = Fraction(vd + vu, 2); stream = Fraction(vd - vu, 2)
        for D in (110, 130, 170, 190, 210):
            idx += 1
            if idx % 3:
                continue
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            td = Fraction(D, vd)
            if not clean(td):
                continue
            out.append(("boat-and-stream", "HARD", f"Effective speeds of a {bt} near {city} are {vd} km/h downstream and {vu} km/h upstream. Time to cover {D} km downstream is:", u(td, "hours"), [u(Fraction(D, vu), "hours"), u(td + 1, "hours"), u(Fraction(D, still), "hours")], f"Time = {D}/{vd} = {num(td)} hours."))
    # HARD % conditions wider
    for s, p in [(28, 140), (36, 150), (44, 125), (52, 125), (18, 150), (60, 120)]:
        down = Fraction(s * p, 100); c = down - s; up = s - c
        if up <= 0:
            continue
        for D in (down * 2, down * 4, up * 3 if up.denominator == 1 else down * 3):
            if Fraction(D).denominator != 1:
                continue
            idx += 1
            if idx % 3:
                continue
            bt = boats[idx % len(boats)]; city = CITIES[idx % len(CITIES)]
            tu = Fraction(D) / up
            if not clean(tu):
                continue
            out.append(("boat-and-stream", "HARD", f"Downstream speed of a {bt} near {city} is {p}% of its still-water speed {s} km/h. Time for {num(Fraction(D))} km upstream is:", u(tu, "hours"), [u(Fraction(D) / down, "hours"), u(tu + 1, "hours"), u(Fraction(D) / s, "hours")], f"Stream = {num(down)}-{s} = {num(c)} km/h; upstream {num(up)} km/h gives {num(tu)} hours."))
    return out


def di_fill():
    out = []
    idx = 120000
    rnd = random.Random(777)
    domains = [
        ("units produced by two factories", "Factory A", "Factory B", "units"),
        ("books sold by two bookshops", "Shop X", "Shop Y", "books"),
        ("mobile phones sold by two stores", "Store P", "Store Q", "phones"),
        ("students enrolled in two schools", "School M", "School N", "students"),
        ("quintals of wheat harvested by two farms", "Farm R", "Farm S", "quintals"),
        ("patients treated by two clinics", "Clinic U", "Clinic V", "patients"),
        ("buses operated by two depots each day", "Depot C", "Depot D", "buses"),
        ("cars assembled by two plants", "Plant E", "Plant F", "cars"),
        ("loans disbursed by two bank branches", "Branch K", "Branch L", "loans"),
        ("sarees woven by two handloom units", "Unit G", "Unit H", "sarees"),
    ]
    row_sets = [["2019", "2020", "2021", "2022", "2023"], ["2020", "2021", "2022", "2023", "2024"], ["Jan", "Feb", "Mar", "Apr", "May"], ["Sep", "Oct", "Nov", "Dec", "Jan"]]
    openers = [
        "Consider the table showing {dom} ({unit}): {body}.",
        "The data table lists {dom} ({unit}) as follows: {body}.",
        "From the table of {dom} ({unit}) given below: {body}.",
        "Given below is a table of {dom} ({unit}): {body}. Answer the question by reading it carefully.",
        "Figures for {dom} ({unit}) appear in this table: {body}.",
    ]
    attempts = 0
    while attempts < 30000:
        attempts += 1
        idx += 1
        dom, l1, l2, unit = domains[idx % len(domains)]
        labels = row_sets[idx % len(row_sets)]
        vals1 = [rnd.randrange(4, 96) * 10 for _ in labels]
        vals2 = [rnd.randrange(4, 96) * 10 for _ in labels]
        body = " ".join(f"{lab} | {a} | {b}" for lab, a, b in zip(labels, vals1, vals2))
        pre = openers[idx % len(openers)].format(dom=dom, unit=unit, body=body)
        tot1, tot2, comb = sum(vals1), sum(vals2), sum(vals1) + sum(vals2)
        kind = idx % 10
        if kind == 0:
            # growth excess (hard two-step)
            if vals1[0] == 0 or vals2[0] == 0:
                continue
            g1 = Fraction((vals1[-1] - vals1[0]) * 100, vals1[0])
            g2 = Fraction((vals2[-1] - vals2[0]) * 100, vals2[0])
            if not (clean(g1) and clean(g2)):
                continue
            diff = g1 - g2
            out.append(("data-interpretation", "HARD", f"{pre} The percentage growth of {l1} from {labels[0]} to {labels[-1]} exceeds the percentage growth of {l2} over the same span by how many percentage points?", u(diff, "percentage points"), [u(abs(diff) + 4, "percentage points"), u(g1, "percentage points"), u(diff + 6 if (diff + 6) >= 0 else diff + 12, "percentage points")], f"Growths are {num(g1)}% and {num(g2)}%; difference = {num(diff)} percentage points."))
        elif kind == 1:
            # first3 share of combined
            f3 = sum(vals1[:3])
            share = Fraction(f3 * 100, comb)
            if not clean(share):
                continue
            out.append(("data-interpretation", "HARD", f"{pre} {l1}'s total over the first three rows is what percent of the combined five-row total of both series?", u(share, "%"), [u(share + 5, "%"), u(Fraction(f3 * 100, tot1), "%"), u(Fraction(50), "%")], f"First-three {l1} = {f3}; share of {comb} = {num(share)}%."))
        elif kind == 2:
            # max combined row two-step then subset
            combined = [a + b for a, b in zip(vals1, vals2)]
            j = combined.index(max(combined))
            out.append(("data-interpretation", "HARD", f"{pre} In the row with the largest combined total, the {l1} figure is:", u(vals1[j], unit), [u(vals2[j], unit), u(max(combined), unit), u(vals1[j] + 10, unit)], f"Combined row totals peak at {labels[j]}; {l1} there = {vals1[j]} {unit}."))
        elif kind == 3:
            # entity total ratio of averages -> ratio totals
            g = gcd(tot1, tot2); r1, r2 = tot1 // g, tot2 // g
            if r1 == r2:
                continue
            out.append(("data-interpretation", "HARD", f"{pre} Ratio of {l1}'s average per row to {l2}'s average per row, in lowest terms, is:", f"{r1}:{r2}", [f"{r2}:{r1}", f"{r1+1}:{r2}", f"{tot1//50}:{tot2//50}" if tot2 % 50 == 0 else f"{r1}:{r2+1}"], f"Averages keep the totals ratio {tot1}:{tot2} = {r1}:{r2}."))
        elif kind == 4:
            # last row share % of combined
            last_share = Fraction((vals1[-1] + vals2[-1]) * 100, comb)
            if not clean(last_share):
                continue
            out.append(("data-interpretation", "HARD", f"{pre} The combined figure for {labels[-1]} is what percent of the overall combined total?", u(last_share, "%"), [u(last_share + 4, "%"), u(Fraction(vals1[-1] * 100, comb), "%"), u(Fraction(20), "%")], f"Last row combined {vals1[-1]+vals2[-1]} of {comb} = {num(last_share)}%."))
        elif kind == 5:
            # income/exp style embedded in same table? use difference of averages
            diffavg = Fraction(tot1 - tot2, 5)
            out.append(("data-interpretation", "HARD", f"{pre} The average per-row figure of {l1} exceeds that of {l2} by:", u(diffavg, unit), [u(abs(diffavg) + 10, unit), u(Fraction(comb, 5), unit), u(diffavg + 20, unit)], f"Average gap = ({tot1}-{tot2})/5 = {num(diffavg)} {unit}."))
        elif kind == 6:
            # percent decrease first->last for entity2 (negative growth magnitude questions use positive numbers)
            if vals2[-1] >= vals2[0]:
                continue
            dec = Fraction((vals2[0] - vals2[-1]) * 100, vals2[0])
            if not clean(dec):
                continue
            out.append(("data-interpretation", "HARD", f"{pre} By what percent did {l2} fall from {labels[0]} to {labels[-1]}?", u(dec, "%"), [u(dec + 5, "%"), u(Fraction((vals2[0] - vals2[-1]) * 100, vals2[-1]), "%"), u(dec - 5 if dec > 5 else dec + 4, "%")], f"Fall = {vals2[0]-vals2[-1]} on base {vals2[0]} = {num(dec)}%."))
        elif kind == 7:
            # combined growth %
            cfirst = vals1[0] + vals2[0]; clast = vals1[-1] + vals2[-1]
            g = Fraction((clast - cfirst) * 100, cfirst)
            if not clean(g):
                continue
            out.append(("data-interpretation", "HARD", f"{pre} Combined (both series) percentage growth from {labels[0]} to {labels[-1]} is:", u(g, "%"), [u(g + 5, "%"), u(Fraction((vals1[-1]-vals1[0])*100, vals1[0]), "%"), u(g - 4 if g > 4 else g + 6, "%")], f"Combined {cfirst} to {clast} is growth {num(g)}%."))
        elif kind == 8:
            # middle three rows total entity2
            mid = sum(vals2[1:4])
            out.append(("data-interpretation", "HARD", f"{pre} Total for {l2} over the middle three rows ({labels[1]}, {labels[2]}, {labels[3]}) is:", u(mid, unit), [u(sum(vals2), unit), u(mid + 20, "units") if False else u(mid + 20, unit), u(sum(vals1[1:4]), unit)], f"Middle-three {l2} = {vals2[1]}+{vals2[2]}+{vals2[3]} = {mid} {unit}."))
        else:
            # both totals diff as % of smaller total
            small = min(tot1, tot2)
            pct = Fraction(abs(tot1 - tot2) * 100, small)
            if not clean(pct):
                continue
            out.append(("data-interpretation", "HARD", f"{pre} The larger five-row total exceeds the smaller by what percent (of the smaller)?", u(pct, "%"), [u(pct + 5, "%"), u(Fraction(abs(tot1-tot2)*100, max(tot1,tot2)), "%"), u(pct - 4 if pct > 4 else pct + 6, "%")], f"Difference {abs(tot1-tot2)} on smaller total {small} = {num(pct)}%."))
    # Pie missing-share and share-of-share hard variants
    pie_domains = [("monthly expenditure of a household", "Rs"), ("total marks distribution across subjects for a class", "marks")]
    heads_pool = ["Food", "Rent", "Education", "Transport", "Savings", "Entertainment"]
    for _ in range(8000):
        idx += 1
        dom, punit = pie_domains[idx % 2]
        heads = heads_pool[:5]
        cuts = sorted(rnd.sample(range(10, 70, 5), 4))
        pcts = [cuts[0], cuts[1] - cuts[0], cuts[2] - cuts[1], cuts[3] - cuts[2], 100 - cuts[3]]
        if any(p <= 0 for p in pcts):
            continue
        total = rnd.choice([500, 800, 1000, 1200, 2000, 2500, 4000])
        amounts = [Fraction(total * p, 100) for p in pcts]
        if any(a.denominator != 1 for a in amounts):
            continue
        kind = idx % 4
        if kind == 0:
            known = ", ".join(f"{h} {p}%" for h, p in zip(heads[:-1], pcts[:-1]))
            out.append(("data-interpretation", "HARD", f"A pie chart of {dom} (total {num(total)} {punit}) shows {known}, with the rest assigned to {heads[-1]}. The amount for {heads[-1]} is:", u(amounts[-1], punit), [u(amounts[0], punit), u(amounts[-1] + 50, punit), u(Fraction(100 - pcts[-1]) * total / 100, punit)], f"{heads[-1]} share = {pcts[-1]}% of {num(total)} = {num(amounts[-1])} {punit}."))
        elif kind == 1:
            j = idx % 5; k2 = (j + 2) % 5
            share = amounts[j] * 100 / amounts[k2]
            if not clean(share):
                continue
            dist = ", ".join(f"{h} {p}%" for h, p in zip(heads, pcts))
            out.append(("data-interpretation", "HARD", f"The pie chart gives the percentage breakup of {dom} (total {num(total)} {punit}) as {dist}. Amount for {heads[j]} as a percent of amount for {heads[k2]} is:", u(share, "%"), [u(share + 10, "%"), u(pcts[j], "%"), u(Fraction(amounts[k2]*100, amounts[j]), "%")], f"{heads[j]} {num(amounts[j])} is {num(share)}% of {heads[k2]} {num(amounts[k2])}."))
        elif kind == 2:
            dist = ", ".join(f"{h} {p}%" for h, p in zip(heads, pcts))
            comb2 = amounts[0] + amounts[-1]
            out.append(("data-interpretation", "HARD", f"Pie breakup of {dom} (total {num(total)} {punit}): {dist}. Combined amount of {heads[0]} and {heads[-1]} is:", u(comb2, punit), [u(amounts[0], punit), u(comb2 + 50, punit), u(total - comb2, punit)], f"Combined = {num(amounts[0])}+{num(amounts[-1])} = {num(comb2)} {punit}."))
        else:
            dist = ", ".join(f"{h} {p}%" for h, p in zip(heads, pcts))
            mx = max(amounts)
            out.append(("data-interpretation", "HARD", f"A pie chart distributes {dom} (total {num(total)} {punit}) as {dist}. The largest single-head amount is:", u(mx, punit), [u(min(amounts), punit), u(mx + 50, punit), u(Fraction(total, 5), punit)], f"Largest head amount = {num(mx)} {punit}."))
    # Income/expenditure hard: max profit% value
    for _ in range(8000):
        idx += 1
        years = row_sets[idx % len(row_sets)]
        incs = [rnd.randrange(4, 20) * 50 for _ in years]
        exps = [rnd.randrange(2, 15) * 50 for _ in years]
        savs = [i - e for i, e in zip(incs, exps)]
        if any(s <= 0 for s in savs):
            continue
        profs = [Fraction(s * 100, e) for s, e in zip(savs, exps)]
        if any(not clean(p) for p in profs):
            continue
        body = " ".join(f"{y} | {i} | {e}" for y, i, e in zip(years, incs, exps))
        pre = f"Income and expenditure (thousand rupees) of a trading firm — Year | Income | Expenditure: {body}. "
        kind = idx % 3
        if kind == 0:
            out.append(("data-interpretation", "HARD", f"{pre}The highest profit percent among the five years (profit on expenditure) is:", u(max(profs), "%"), [u(min(profs), "%"), u(max(profs) + 5, "%"), u(Fraction(sum(savs) * 100, sum(exps)), "%")], f"Yearly profit percents peak at {num(max(profs))}%."))
        elif kind == 1:
            tot_prof = Fraction(sum(savs) * 100, sum(exps))
            if not clean(tot_prof):
                continue
            out.append(("data-interpretation", "HARD", f"{pre}Overall profit percent over the five years (total savings on total expenditure) is:", u(tot_prof, "%"), [u(max(profs), "%"), u(tot_prof + 4, "%"), u(Fraction(sum(savs) * 100, sum(incs)), "%")], f"Total savings {sum(savs)} on total expenditure {sum(exps)} = {num(tot_prof)}%."))
        else:
            j = idx % 5
            out.append(("data-interpretation", "HARD", f"{pre}Savings in {years[j]} as a percent of that year's income is:", u(Fraction(savs[j] * 100, incs[j]), "%"), [u(Fraction(savs[j] * 100, exps[j]), "%"), u(Fraction(savs[j] * 100, incs[j]) + 5, "%"), u(Fraction(50), "%")], f"{years[j]} savings share = {savs[j]}/{incs[j]} x 100 = {num(Fraction(savs[j]*100, incs[j]))}%."))
    return out


def race_fill():
    out = []
    idx = 200000
    # EASY extra: distance in time at pace; laps distance
    for v in (4, 5, 6, 7, 8, 9, 10, 12, 15, 3):
        for t in (8, 10, 12, 15, 20, 25, 30, 45, 60, 90):
            idx += 1
            if idx % 4:
                continue
            name = NAMES[idx % len(NAMES)].split()[0]; city = CITIES[idx % len(CITIES)]
            mode = ["sprinter", "cyclist", "swimmer", "skater"][idx % 4]
            if idx % 2:
                out.append(("race", "EASY", f"A {mode} in {city} racing at {v} m/s covers how much distance in {t} seconds?", u(v * t, "m"), [u(v * t + 20, "m"), u(v * t - 10, "m"), u(v, "m")], f"Distance = {v} x {t} = {v*t} m."))
            else:
                out.append(("race", "EASY", f"{name} the {mode} covers {v*t} m in {t} seconds in {city}. Average speed (m/s) is:", u(v, "m/s"), [u(v + 1, "m/s"), u(v - 1 if v > 1 else v + 2, "m/s"), u(Fraction(v * t, t + 5) if False else v + 2, "m/s")], f"Speed = {v*t}/{t} = {v} m/s."))
    for lap in (200, 300, 400, 500):
        for laps in (2, 3, 4, 5, 6):
            for t in (60, 75, 90, 100, 120, 150):
                idx += 1
                if idx % 5:
                    continue
                name = NAMES[idx % len(NAMES)].split()[0]; city = CITIES[idx % len(CITIES)]
                D = lap * laps
                v = Fraction(D, t)
                if not clean(v):
                    continue
                out.append(("race", "EASY", f"{name} completes {laps} laps of a {lap} m track in {city} in {t} seconds. Average speed (m/s) is:", u(v, "m/s"), [u(Fraction(lap, t), "m/s"), u(v + 1, "m/s"), u(v * laps, "m/s")], f"Distance {D} m in {t} s gives {num(v)} m/s."))
    # HARD three runners circular: all-meet time
    for L, speeds in [(600, (8, 6, 4)), (800, (10, 8, 6)), (1200, (12, 10, 8)), (1000, (9, 7, 5)), (900, (11, 8, 6))]:
        a, b, c = speeds
        g = gcd(abs(a - b), abs(a - c))
        if g == 0:
            continue
        T = Fraction(L, g)
        if not clean(T):
            continue
        idx += 1
        n1, n2, n3 = NAMES[idx % len(NAMES)], NAMES[(idx + 31) % len(NAMES)], NAMES[(idx + 67) % len(NAMES)]
        city = CITIES[idx % len(CITIES)]
        out.append(("race", "HARD", f"On a {L} m circular track in {city}, {n1.split()[0]} ({a} m/s), {n2.split()[0]} ({b} m/s) and {n3.split()[0]} ({c} m/s) start together the same way. All three are together again after:", u(T, "seconds"), [u(Fraction(L, abs(a - b)), "seconds"), u(T + 10, "seconds"), u(Fraction(L, abs(a - c)), "seconds")], f"All meet when both relative laps complete: {L}/gcd({abs(a-b)},{abs(a-c)}) = {num(T)} seconds."))
    # HARD last meeting (same direction, long race on laps)
    for L, t1, t2, laps_total in [(800, 200, 250, 22), (500, 100, 125, 20), (1000, 200, 250, 18), (400, 80, 100, 25), (600, 120, 150, 30)]:
        v1 = Fraction(L, t1); v2 = Fraction(L, t2)
        if v1 <= v2:
            continue
        raceD = L * laps_total
        t_fast_finish = Fraction(raceD) / v1
        t_meet = Fraction(L) / (v1 - v2)
        # last meeting strictly before faster finish
        k = 1
        last = None
        while k * t_meet < t_fast_finish:
            last = k * t_meet
            k += 1
            if k > 500:
                break
        if last is None:
            continue
        idx += 1
        n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 41) % len(NAMES)]
        city = CITIES[idx % len(CITIES)]
        out.append(("race", "HARD", f"{n1.split()[0]} and {n2.split()[0]} race {raceD} m on an {L} m circular track in {city}, taking {t1} s and {t2} s per lap respectively, same direction. After how long from the start does the faster meet the slower for the last time?", u(last, "seconds"), [u(t_fast_finish, "seconds"), u(last + t_meet if clean(last + t_meet) else last + 50, "seconds"), u(t_meet, "seconds")], f"Meetings every {num(t_meet)} s; the last before the finish is at {num(last)} seconds."))
    # HARD distinct points more speeds
    for v1, v2 in [(6, 9), (8, 12), (12, 20), (15, 35), (18, 30), (21, 35), (25, 40)]:
        g = gcd(v1, v2)
        idx += 1
        n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 43) % len(NAMES)]
        city = CITIES[idx % len(NAMES) % len(CITIES)]
        direction = "opposite directions" if idx % 2 else "the same direction"
        pts = (v1 + v2) // g if idx % 2 else abs(v1 - v2) // g
        if pts <= 0:
            continue
        out.append(("race", "HARD", f"On a circular track in {city}, {n1.split()[0]} ({v1} m/s) and {n2.split()[0]} ({v2} m/s) start together in {direction}. At how many distinct points do they cross each other?", str(pts), [str(pts + 1), str(max(1, pts - 1)), str(pts + 2)], f"Distinct points = {v1+v2 if idx%2 else abs(v1-v2)}/gcd({v1},{v2}) = {pts}."))
    # HARD ratio-lead variants with fractional multiples
    for p, q in [(7, 4), (9, 5), (11, 6), (13, 8), (7, 3), (10, 3)]:
        for lead in (40, 60, 75, 90, 120, 150):
            dist = Fraction(lead * p, p - q)
            if not clean(dist):
                continue
            idx += 1
            if idx % 2:
                continue
            n1, n2 = NAMES[idx % len(NAMES)], NAMES[(idx + 37) % len(NAMES)]
            city = CITIES[idx % len(CITIES)]
            out.append(("race", "HARD", f"{n1.split()[0]} runs {frac_str(Fraction(p,q))} times as fast as {n2.split()[0]} near {city}. Given a lead of {lead} m, the dead-heat race length measured from the faster runner's start is:", u(dist, "m"), [u(Fraction(lead * q, p - q), "m"), u(dist + 15, "m"), u(lead * p, "m")], f"Length = {lead} x {p}/({p}-{q}) = {num(dist)} m."))
    # HARD margin chains different lengths, more combos (construct via fractions)
    for fa, fb, fc in [(Fraction(9, 10), Fraction(9, 10), 1000), (Fraction(4, 5), Fraction(3, 4), 1200), (Fraction(11, 12), Fraction(10, 11), 1500), (Fraction(7, 8), Fraction(6, 7), 800), (Fraction(19, 20), Fraction(18, 19), 2000)]:
        for Dt in (500, 600, 800, 1000, 1200):
            margin = Dt * (1 - fa * fb)
            if not clean(margin):
                continue
            idx += 1
            if idx % 3:
                continue
            n1, n2, n3 = NAMES[idx % len(NAMES)], NAMES[(idx + 41) % len(NAMES)], NAMES[(idx + 79) % len(NAMES)]
            city = CITIES[idx % len(CITIES)]
            # present margins in a 1000m reference race derived from fractions
            Dref = 1000
            x = Dref * (1 - fa); y = Dref * (1 - fb)
            out.append(("race", "HARD", f"In a 1000 m test in {city}, {n1.split()[0]} beats {n2.split()[0]} by {num(x)} m and {n2.split()[0]} beats {n3.split()[0]} by {num(y)} m. Over {Dt} m, {n1.split()[0]} beats {n3.split()[0]} by:", u(margin, "m"), [u(x + y, "m"), u(margin + 5, "m"), u(Fraction(Dt) * (1 - fa), "m")], f"Cover fractions {num(fa)} and {num(fb)} over {Dt} m give margin {num(margin)} m."))
    return out


def main():
    existing = json.loads((OUT / "existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    base = json.loads((OUT / "generated_batch4.json").read_text(encoding="utf-8"))
    registry = Registry(existing, semantic_threshold=0.93)
    for r in base:
        registry.add(r["question_text"])
    counts = Counter((r["chapter_slug"], r["difficulty"]) for r in base)
    accepted = []
    rng = random.Random("batch4-fill")
    cands = train_fill() + boat_fill() + di_fill() + race_fill()
    print("fill candidates:", len(cands))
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
    (OUT / "generated_batch4_part2.json").write_text(json.dumps(accepted, ensure_ascii=False, indent=2), encoding="utf-8")
    print("fill added", len(accepted))
    for ch in G.CHAPTERS:
        for d in G.DIFFS:
            print(ch, d, counts[(ch, d)], "/", TARGETS[(ch, d)])
    print("rejections", dict(rej.most_common(12)))


if __name__ == "__main__":
    main()
