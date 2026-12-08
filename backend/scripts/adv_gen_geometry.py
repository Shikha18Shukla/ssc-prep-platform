"""Geometry candidates: lines/angles, triangles, similarity, polygons, circles."""
from __future__ import annotations

import math
import random
from fractions import Fraction

from adv_completion_common import NAMES, F, fmt, frac_str, surd, sqrt_frac, add, triples

CH = "geometry"
LAB = [("A", "B", "C"), ("P", "Q", "R"), ("X", "Y", "Z"), ("M", "N", "O"), ("D", "E", "F"), ("U", "V", "W")]


def dego(v):
    return f"{fmt(Fraction(v))}°"


def cm(v):
    return f"{fmt(Fraction(v))} cm"


def opts_deg(v, offs=(-10, 10, 20)):
    out = []
    for o in offs:
        nv = Fraction(v) + o
        if nv > 0 and nv != Fraction(v):
            out.append(dego(nv))
    k = 5
    while len(out) < 3:
        nv = Fraction(v) + k
        if nv > 0 and nv != Fraction(v) and dego(nv) not in out:
            out.append(dego(nv))
        k += 7
    return out[:3]


def opts_cm(v, offs=(2, -2, 4)):
    out = []
    for o in offs:
        nv = Fraction(v) + o
        if nv > 0 and nv != Fraction(v):
            out.append(cm(nv))
    k = 3
    while len(out) < 3:
        nv = Fraction(v) + k
        if nv > 0 and nv != Fraction(v) and cm(nv) not in out:
            out.append(cm(nv))
        k += 4
    return out[:3]


def geometry_candidates():
    cands = []
    rng = random.Random(11)
    tri = triples(45)
    # ---------------- EASY ----------------
    # complement
    for i, a in enumerate([18, 24, 27, 33, 36, 42, 48, 54, 57, 63, 66, 72, 15, 21, 39, 44]):
        nm = NAMES[i % len(NAMES)]; L = LAB[i % len(LAB)]
        ts = [
            f"{nm} notes that the two acute angles of a right-angled triangle frame are complementary. If one acute angle measures {a}°, what is the other acute angle?",
            f"On {nm}'s geometry chart, an angle of {a}° is paired with its complement. Find the measure of the complementary angle.",
            f"In figure {L[0]}{L[1]}{L[2]}, the right angle at {L[1]} is split by a ray into parts. One part is {a}°, so what is the other part?",
            f"{nm} draws two angles that together make a quarter turn. One of them is {a}°. What is the size of the other angle?",
        ]
        ans = 90 - a
        add(cands, CH, "EASY", ts[i % 4], dego(ans), opts_deg(ans), f"Complementary angles add to 90°, so the other angle is 90−{a}={ans}°, i.e. {dego(ans)}.", "geo_complement", {"a": a}, expr="90-a", vars_={"a": a}, rng=rng)
    # supplement / linear pair
    for i, a in enumerate([22, 35, 48, 56, 64, 71, 83, 97, 104, 118, 126, 133, 142, 151, 29, 44, 58, 77, 89, 112]):
        nm = NAMES[(i + 7) % len(NAMES)]; L = LAB[(i + 2) % len(LAB)]
        ts = [
            f"At point {L[1]} on a straight road marking, {nm} measures one side angle as {a}°. What angle on the straight line is adjacent to it?",
            f"A linear pair in {nm}'s notebook has one angle of {a}°. Find the other angle of the pair.",
            f"Two angles on a straight line at {L[0]} are supplementary. If the first is {a}°, how large is the second?",
            f"{nm} places a protractor on a straight edge and reads {a}° on one side. What reading is on the other side of the edge?",
        ]
        ans = 180 - a
        add(cands, CH, "EASY", ts[i % 4], dego(ans), opts_deg(ans), f"A linear pair sums to 180°, so 180−{a}={ans}°, i.e. {dego(ans)}.", "geo_supplement", {"a": a}, expr="180-a", vars_={"a": a}, rng=rng)
    # triangle third
    pairs = [(32, 48), (41, 67), (29, 53), (56, 38), (63, 27), (44, 71), (35, 82), (51, 46), (24, 39), (68, 44), (37, 59), (58, 73), (26, 64), (49, 31), (72, 36), (43, 52)]
    for i, (a, b) in enumerate(pairs):
        nm = NAMES[(i + 13) % len(NAMES)]; L = LAB[(i + 1) % len(LAB)]
        ts = [
            f"In triangle {L[0]}{L[1]}{L[2]} sketched by {nm}, two interior angles are {a}° and {b}°. What is the third interior angle?",
            f"{nm} records two angles of a triangular tile as {a}° and {b}°. Determine the remaining angle of the tile.",
            f"A triangular paper piece has corner angles {a}° and {b}°. How many degrees is its third corner?",
        ]
        ans = 180 - a - b
        add(cands, CH, "EASY", ts[i % 3], dego(ans), opts_deg(ans, (-8, 8, 16)), f"Angles of a triangle sum to 180°, so 180−{a}−{b}={ans}°, i.e. {dego(ans)}.", "geo_triangle_third", {"a": a, "b": b}, expr="180-a-b", vars_={"a": a, "b": b}, rng=rng)
    # quadrilateral fourth
    for i, (a, b, c) in enumerate([(70, 95, 110), (82, 104, 76), (65, 88, 121), (97, 73, 84), (55, 120, 69), (88, 92, 77), (74, 105, 63), (101, 68, 92), (59, 83, 115), (90, 76, 98)]):
        nm = NAMES[(i + 21) % len(NAMES)]
        ts = [
            f"A four-sided garden frame drawn by {nm} has three angles {a}°, {b}° and {c}°. What is its fourth angle?",
            f"{nm} measures three angles of a quadrilateral marking as {a}°, {b}° and {c}°. Find the fourth angle.",
        ]
        ans = 360 - a - b - c
        add(cands, CH, "EASY", ts[i % 2], dego(ans), opts_deg(ans, (-12, 12, 24)), f"Quadrilateral angles sum to 360°, so 360−{a}−{b}−{c}={ans}°, i.e. {dego(ans)}.", "geo_quad_fourth", {"a": a, "b": b, "c": c}, expr="360-a-b-c", vars_={"a": a, "b": b, "c": c}, rng=rng)
    # isosceles base
    for i, v in enumerate([24, 36, 44, 52, 60, 68, 28, 42, 56, 64, 34, 48, 76, 32, 58, 66]):
        nm = NAMES[(i + 3) % len(NAMES)]; L = LAB[i % len(LAB)]
        ts = [
            f"In isosceles triangle {L[0]}{L[1]}{L[2]} marked by {nm}, the vertex angle at {L[0]} is {v}°. What is each base angle?",
            f"{nm}'s isosceles triangular badge has vertex angle {v}°. Find one base angle of the badge.",
            f"A kite-shaped isosceles triangle has apex angle {v}°. Determine each angle at its base corners.",
        ]
        ans = (180 - v) // 2
        add(cands, CH, "EASY", ts[i % 3], dego(ans), opts_deg(ans, (-6, 6, 12)), f"Base angles are equal: (180−{v})/2={ans}°, i.e. {dego(ans)}.", "geo_iso_base", {"v": v}, expr="(180-v)/2", vars_={"v": v}, rng=rng)
    # exterior sum
    for i, (a, b) in enumerate([(38, 57), (46, 64), (29, 73), (52, 41), (67, 33), (44, 58), (71, 26), (39, 62), (55, 47), (31, 68)]):
        nm = NAMES[(i + 29) % len(NAMES)]
        add(cands, CH, "EASY", f"{nm} extends one side of a triangle whose remote interior angles are {a}° and {b}°. How large is the exterior angle formed?",
            dego(a + b), opts_deg(a + b, (-9, 9, 18)), f"An exterior angle equals the sum of the remote interiors: {a}+{b}={a+b}°, i.e. {dego(a+b)}.", "geo_exterior_sum", {"a": a, "b": b}, expr="a+b", vars_={"a": a, "b": b}, rng=rng)
    # pythag hypotenuse / leg / chord families from triples
    for i, (a, b, c) in enumerate(tri[:18]):
        nm = NAMES[i % len(NAMES)]
        ts = [
            f"A right-angled triangular bracket in {nm}'s workshop has perpendicular sides {a} cm and {b} cm. What is the length of its sloping side?",
            f"{nm} measures the two shorter sides of a right triangle as {a} cm and {b} cm. Find the hypotenuse.",
            f"A ladder-style right triangle has legs {a} cm and {b} cm. Determine the length joining their endpoints.",
        ]
        add(cands, CH, "EASY", ts[i % 3], cm(c), opts_cm(c), f"By Pythagoras, hypotenuse=√({a}²+{b}²)=√{a*a+b*b}={c} cm, i.e. {cm(c)}.", "geo_pyth_hyp", {"a": a, "b": b}, expr="sqrt(a*a+b*b)", vars_={"a": a, "b": b}, rng=rng)
    for i, (a, b, c) in enumerate(tri[6:24]):
        nm = NAMES[(i + 9) % len(NAMES)]
        ts = [
            f"A right triangle has hypotenuse {c} cm and one leg {a} cm. {nm} needs the other leg; how long is it?",
            f"The sloping edge of a right-angled frame is {c} cm and one straight edge is {a} cm. Find the remaining straight edge.",
        ]
        add(cands, CH, "EASY", ts[i % 2], cm(b), opts_cm(b), f"Other leg=√({c}²−{a}²)=√{c*c-a*a}={b} cm, i.e. {cm(b)}.", "geo_pyth_leg", {"hyp": c, "leg": a}, expr="sqrt(hyp*hyp-leg*leg)", vars_={"hyp": c, "leg": a}, rng=rng)
    for i, (d, half, r) in enumerate([(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20), (7, 24, 25), (20, 21, 29), (6, 8, 10), (9, 40, 41)]):
        nm = NAMES[(i + 17) % len(NAMES)]
        ts = [
            f"On a circular design drawn by {nm}, a chord of length {2*half} cm lies in a circle of radius {r} cm. How far is the chord from the centre?",
            f"{nm}'s round tray has radius {r} cm. A straight chord across it measures {2*half} cm. Find its distance from the centre point.",
        ]
        add(cands, CH, "EASY", ts[i % 2], cm(d), opts_cm(d, (1, -1, 3)), f"Half-chord is {half} cm; distance=√({r}²−{half}²)={d} cm, i.e. {cm(d)}.", "geo_chord_dist", {"r": r, "half": half}, expr="sqrt(r*r-half*half)", vars_={"r": r, "half": half}, rng=rng)
    for i, (d, half, r) in enumerate([(6, 8, 10), (12, 5, 13), (9, 12, 15), (15, 8, 17), (16, 12, 20), (24, 7, 25), (40, 9, 41), (8, 15, 17)]):
        nm = NAMES[(i + 25) % len(NAMES)]
        add(cands, CH, "EASY", f"In {nm}'s circular rangoli pattern, a chord is {d} cm from the centre of a circle with radius {r} cm. What is the chord length?",
            cm(2 * half), opts_cm(2 * half, (4, -4, 8)), f"Half-chord=√({r}²−{d}²)={half} cm, so chord={2*half} cm, i.e. {cm(2*half)}.", "geo_chord_len", {"r": r, "d": d}, expr="2*sqrt(r*r-d*d)", vars_={"r": r, "d": d}, rng=rng)
    # polygon sum / regular angles / sides
    for i, n in enumerate([5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18]):
        nm = NAMES[(i + 31) % len(NAMES)]
        names_n = {5: "pentagon", 6: "hexagon", 7: "heptagon", 8: "octagon", 9: "nonagon", 10: "decagon", 11: "hendecagon", 12: "dodecagon"}
        label = names_n.get(n, f"{n}-sided polygon")
        ts = [
            f"{nm} is asked for the sum of interior angles of a {label}. What is that sum in degrees?",
            f"For a {label} in {nm}'s maths worksheet, find the total of all its interior angles.",
        ]
        ans = (n - 2) * 180
        add(cands, CH, "EASY", ts[i % 2], dego(ans), opts_deg(ans, (-20, 20, 40)), f"Interior sum=(n−2)×180°=({n}−2)×180={ans}°, i.e. {dego(ans)}.", "geo_poly_sum", {"n": n}, expr="(n-2)*180", vars_={"n": n}, rng=rng)
    for i, n in enumerate([5, 6, 8, 9, 10, 12, 15, 18, 20]):
        nm = NAMES[(i + 37) % len(NAMES)]
        ans = (n - 2) * 180 // n
        add(cands, CH, "EASY", f"Each interior angle of a regular {n}-sided polygon is the same. {nm} wants that angle; what is it?",
            dego(ans), opts_deg(ans, (-10, 10, 15)), f"(n−2)×180/n=(180×{n-2})/{n}={ans}°, i.e. {dego(ans)}.", "geo_reg_interior", {"n": n}, expr="(n-2)*180/n", vars_={"n": n}, rng=rng)
    for i, n in enumerate([5, 6, 8, 9, 10, 12, 15, 18, 20, 24, 30]):
        nm = NAMES[(i + 41) % len(NAMES)]
        ans = 360 // n
        add(cands, CH, "EASY", f"{nm} studies a regular {n}-sided tile. What is the size of each of its exterior angles?",
            dego(ans), opts_deg(ans, (-6, 6, 12)), f"Exterior angles sum to 360°, each is 360/{n}={ans}°, i.e. {dego(ans)}.", "geo_reg_exterior", {"n": n}, expr="360/n", vars_={"n": n}, rng=rng)
    for i, s in enumerate([540, 720, 900, 1080, 1260, 1440, 1620, 1800, 1980, 2340]):
        nm = NAMES[(i + 43) % len(NAMES)]
        n = s // 180 + 2
        add(cands, CH, "EASY", f"A polygon worksheet by {nm} states that the interior angles total {s}°. How many sides does the polygon have?",
            str(n), [str(n + 2), str(n - 1) if n > 3 else str(n + 3), str(n + 4)], f"(n−2)×180={s} gives n−2={s//180}, so n={n}, i.e. {n}.", "geo_sides_from_sum", {"s": s}, expr="s/180+2", vars_={"s": s}, rng=rng)
    # cyclic opposite easy, varying contexts
    for i, a in enumerate([58, 67, 74, 83, 92, 101, 108, 116, 64, 79, 97, 124]):
        nm = NAMES[(i + 47) % len(NAMES)]
        ts = [
            f"A cyclic quadrilateral on {nm}'s chart has one angle of {a}°. What is the angle opposite to it?",
            f"{nm} draws four points on a circle. One angle of the quadrilateral is {a}°. Find its opposite angle.",
        ]
        ans = 180 - a
        add(cands, CH, "EASY", ts[i % 2], dego(ans), opts_deg(ans, (-8, 8, 16)), f"Opposite cyclic angles are supplementary: 180−{a}={ans}°, i.e. {dego(ans)}.", "geo_cyclic_opp", {"a": a}, expr="180-a", vars_={"a": a}, rng=rng)
    # tangent-radius right angle (textual-numeric)
    for i in range(8):
        nm = NAMES[(i + 51) % len(NAMES)]; L = LAB[i % len(LAB)]
        ts = [
            f"From point {L[0]} outside a circle, {nm} draws a tangent touching at {L[1]} and joins the centre to {L[1]}. What angle do the radius and tangent make?",
            f"{nm} marks a tangent to a round mirror at point {L[2]}. The radius to that point meets the tangent; what is the angle between them?",
        ]
        add(cands, CH, "EASY", ts[i % 2], "90°", ["45°", "60°", "180°"], "A tangent is perpendicular to the radius through its point of contact, so the angle is 90°.", "geo_tangent_radius", {}, expr="90", vars_={}, rng=rng)
    # midpoint theorem
    for i, b in enumerate([10, 14, 18, 22, 26, 30, 12, 16, 20, 24, 34, 36]):
        nm = NAMES[(i + 53) % len(NAMES)]; L = LAB[(i + 3) % len(LAB)]
        fv = Fraction(b, 2)
        ts = [
            f"In triangle {L[0]}{L[1]}{L[2]}, the midpoints of two sides are joined by {nm}. If the third side is {b} cm, how long is the joining segment?",
            f"{nm} joins the midpoints of two sides of a triangular frame. The parallel third side measures {b} cm; find the mid-segment.",
        ]
        add(cands, CH, "EASY", ts[i % 2], cm(fv), opts_cm(fv, (2, -2, 3)), f"Mid-segment is half the third side: {b}/2={fmt(fv)} cm, i.e. {cm(fv)}.", "geo_midseg_half", {"b": b}, expr="b/2", vars_={"b": b}, rng=rng)
    # rhombus side, square side, rectangle diag
    for i, (a, b, c) in enumerate([(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20), (7, 24, 25)]):
        d1, d2 = 2 * a, 2 * b
        nm = NAMES[(i + 57) % len(NAMES)]
        add(cands, CH, "EASY", f"A rhombus-shaped kite frame by {nm} has diagonals {d1} cm and {d2} cm. What is the length of one side of the frame?",
            cm(c), opts_cm(c), f"Half-diagonals are {a} cm and {b} cm; side=√({a}²+{b}²)={c} cm, i.e. {cm(c)}.", "geo_rhombus_side", {"d1": d1, "d2": d2}, expr="sqrt((d1/2)**2+(d2/2)**2)", vars_={"d1": d1, "d2": d2}, rng=rng)
    for i, k in enumerate([4, 6, 7, 8, 9, 11, 12, 14, 15, 17, 19, 21]):
        nm = NAMES[(i + 59) % len(NAMES)]
        add(cands, CH, "EASY", f"A square tile held by {nm} has diagonal {k}√2 cm. How long is each side of the tile?",
            cm(k), opts_cm(k, (2, -1, 3)), f"For a square, diagonal=side×√2, so side={k} cm, i.e. {cm(k)}.", "geo_square_side_from_diag", {"k": k}, expr="k", vars_={"k": k}, rng=rng)
    for i, (a, b, c) in enumerate(tri[2:14]):
        nm = NAMES[(i + 2) % len(NAMES)]
        add(cands, CH, "EASY", f"{nm}'s rectangular photo frame measures {a} cm by {b} cm. What is the diagonal of the frame?",
            cm(c), opts_cm(c, (3, -3, 6)), f"Diagonal=√({a}²+{b}²)={c} cm, i.e. {cm(c)}.", "geo_rect_diag", {"a": a, "b": b}, expr="sqrt(a*a+b*b)", vars_={"a": a, "b": b}, rng=rng)
    # triangle inequality least integer
    for i, (a, b) in enumerate([(6, 10), (4, 9), (7, 12), (5, 11), (8, 13), (3, 8), (9, 15), (6, 14), (10, 17), (4, 12)]):
        nm = NAMES[(i + 5) % len(NAMES)]
        ans = abs(a - b) + 1
        add(cands, CH, "EASY", f"{nm} wants a triangular frame with two sides {a} cm and {b} cm. What is the smallest whole-number length the third side can have?",
            cm(ans), opts_cm(ans, (2, 4, -1)), f"Triangle inequality needs x>|{b}−{a}|={abs(a-b)}, so the least integer is {ans} cm, i.e. {cm(ans)}.", "geo_tri_ineq", {"a": a, "b": b}, expr="abs(a-b)+1", vars_={"a": a, "b": b}, rng=rng)
    # arc length with pi=22/7
    for i, (r, th) in enumerate([(7, 90), (14, 90), (7, 180), (21, 90), (14, 180), (7, 270), (21, 180), (28, 90)]):
        nm = NAMES[(i + 61) % len(NAMES)]
        val = Fraction(22, 7) * 2 * r * th / 360
        if not (val * 100).denominator == 1:
            continue
        add(cands, CH, "EASY", f"A circular walking track of radius {r} cm is marked by {nm}. Using π=22/7, what is the length of an arc spanning {th}° at the centre?",
            cm(val), opts_cm(val, (4, -4, 8)), f"Arc length=2πr×{th}/360 with π=22/7 gives {fmt(val)} cm, i.e. {cm(val)}.", "geo_arc_len", {"r": r, "theta": th}, expr="2*(22/7)*r*theta/360", vars_={"r": r, "theta": th}, rng=rng)
    # diagonals count easy
    for i, n in enumerate([5, 6, 7, 8, 9, 10, 12]):
        nm = NAMES[(i + 63) % len(NAMES)]
        ans = n * (n - 3) // 2
        add(cands, CH, "EASY", f"{nm} counts diagonals in a convex {n}-sided figure. How many diagonals does it have?",
            str(ans), [str(ans + 3), str(ans - 2), str(ans + 5)], f"Diagonals=n(n−3)/2={n}×{n-3}/2={ans}, i.e. {ans}.", "geo_diagonals", {"n": n}, expr="n*(n-3)/2", vars_={"n": n}, rng=rng)

    # ---------------- MEDIUM ----------------
    # co-interior
    for i, a in enumerate([63, 72, 81, 94, 103, 112, 121, 58, 77, 86, 99, 108, 117, 126, 68, 92]):
        nm = NAMES[(i + 4) % len(NAMES)]
        ts = [
            f"Two parallel rails are cut by a sleepers' transversal in {nm}'s diagram. One co-interior angle is {a}°. Find the co-interior angle on the same side at the other rail.",
            f"Parallel lines l and m in {nm}'s figure are cut by a transversal. An interior angle on the left is {a}°. What is the interior angle on the left at the second line?",
        ]
        ans = 180 - a
        add(cands, CH, "MEDIUM", ts[i % 2], dego(ans), opts_deg(ans, (-10, 10, 14)), f"Co-interior angles between parallels are supplementary: 180−{a}={ans}°, i.e. {dego(ans)}.", "geo_cointerior", {"a": a}, expr="180-a", vars_={"a": a}, rng=rng)
    # exterior other remote
    for i, (ext, one) in enumerate([(112, 47), (121, 58), (104, 39), (133, 66), (98, 44), (126, 71), (115, 52), (142, 78), (107, 36), (131, 59)]):
        nm = NAMES[(i + 8) % len(NAMES)]; L = LAB[i % len(LAB)]
        add(cands, CH, "MEDIUM", f"In triangle {L[0]}{L[1]}{L[2]} drawn by {nm}, an exterior angle is {ext}° and one remote interior angle is {one}°. Find the other remote interior angle.",
            dego(ext - one), opts_deg(ext - one, (-8, 8, 16)), f"Exterior angle equals sum of remote interiors, so {ext}−{one}={ext-one}°, i.e. {dego(ext-one)}.", "geo_exterior_other", {"ext": ext, "one": one}, expr="ext-one", vars_={"ext": ext, "one": one}, rng=rng)
    # angle equations: linear pair solve x
    eq_cases = [(2, 3, 10, 20, 30), (3, 2, 15, 25, 28), (1, 4, 20, 10, 30), (4, 1, 5, 35, 28), (2, 5, 18, 2, 22), (3, 4, 8, 12, 20), (5, 2, 10, 20, 20), (1, 3, 25, 15, 35)]
    for i, (p, q, b, d, x0) in enumerate(eq_cases):
        if p * x0 + b + q * x0 + d != 180:
            continue
        nm = NAMES[(i + 12) % len(NAMES)]
        ts = [
            f"{nm}'s angle puzzle places ({p}x+{b})° and ({q}x+{d})° side by side on a straight line. What value of x makes the puzzle consistent?",
            f"Two adjacent angles formed by {nm} are ({p}x+{b})° and ({q}x+{d})° on a straight line. Find x.",
        ]
        add(cands, CH, "MEDIUM", ts[i % 2], str(x0), [str(x0 + 4), str(x0 - 3), str(x0 + 8)], f"({p}x+{b})+({q}x+{d})=180 gives {p+q}x={180-b-d}, so x={x0}, i.e. {x0}.", "geo_linear_eq_x", {"p": p, "q": q, "b": b, "d": d}, expr="(180-b-d)/(p+q)", vars_={"p": p, "q": q, "b": b, "d": d}, rng=rng)
    # vertically opposite equation
    for i, (p, q, b, d) in enumerate([(5, 2, 4, 31), (3, 1, 7, 21), (4, 3, 6, 19), (6, 2, 3, 35), (2, 1, 10, 24), (7, 3, 5, 33)]):
        x0 = Fraction(d - b, p - q)
        if x0.denominator != 1 or x0 <= 0:
            continue
        x0i = int(x0)
        nm = NAMES[(i + 16) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"At an intersection marked by {nm}, vertically opposite angles are ({p}x+{b})° and ({q}x+{d})°. Find x.",
            str(x0i), [str(x0i + 5), str(x0i - 4), str(x0i + 9)], f"Vertically opposite angles are equal: {p}x+{b}={q}x+{d}, so x={x0i}, i.e. {x0i}.", "geo_vertopp_eq_x", {"p": p, "q": q, "b": b, "d": d}, expr="(d-b)/(p-q)", vars_={"p": p, "q": q, "b": b, "d": d}, rng=rng)
    # cyclic equation
    for i, (p, q, b, d, x0) in enumerate([(2, 3, 14, 6, 32), (4, 2, 8, 16, 26), (1, 5, 22, 4, 25), (3, 3, 12, 12, 26), (5, 1, 6, 20, 26)]):
        if p * x0 + b + q * x0 + d != 180:
            continue
        nm = NAMES[(i + 20) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"In a cyclic quadrilateral drawn by {nm}, opposite angles are ({p}x+{b})° and ({q}x+{d})°. What is x?",
            str(x0), [str(x0 + 6), str(x0 - 4), str(x0 + 10)], f"Opposite cyclic angles sum to 180°: {p+q}x+{b+d}=180, so x={x0}, i.e. {x0}.", "geo_cyclic_eq_x", {"p": p, "q": q, "b": b, "d": d}, expr="(180-b-d)/(p+q)", vars_={"p": p, "q": q, "b": b, "d": d}, rng=rng)
    # isosceles vertex from base
    for i, b in enumerate([32, 38, 44, 49, 55, 61, 67, 36, 52, 58, 64, 70]):
        nm = NAMES[(i + 24) % len(NAMES)]
        ans = 180 - 2 * b
        add(cands, CH, "MEDIUM", f"An isosceles triangular flag held by {nm} has base angles of {b}° each. What is the angle at the apex?",
            dego(ans), opts_deg(ans, (-10, 10, 20)), f"Vertex=180−2×{b}={ans}°, i.e. {dego(ans)}.", "geo_iso_vertex", {"b": b}, expr="180-2*b", vars_={"b": b}, rng=rng)
    # triangle ratio largest
    for i, (p, q, r) in enumerate([(2, 3, 4), (1, 2, 3), (3, 4, 5), (2, 5, 3), (4, 3, 2), (1, 3, 5), (5, 2, 2), (3, 3, 4)]):
        if 180 % (p + q + r):
            continue
        nm = NAMES[(i + 28) % len(NAMES)]
        mx = max(p, q, r); unit = 180 // (p + q + r)
        add(cands, CH, "MEDIUM", f"The angles of {nm}'s triangular tile are in the ratio {p} : {q} : {r}. How many degrees is the largest angle?",
            dego(mx * unit), opts_deg(mx * unit, (-10, 10, 20)), f"Total parts={p+q+r}, one part={180}/{p+q+r}={unit}°, largest={mx}×{unit}={mx*unit}°, i.e. {dego(mx*unit)}.", "geo_tri_ratio_largest", {"p": p, "q": q, "r": r}, expr=f"180*{mx}/(p+q+r)", vars_={"p": p, "q": q, "r": r}, rng=rng)
    # similar triangles scale side / perimeter / area
    for i, (num, den, small_side) in enumerate([(3, 5, 18), (4, 7, 28), (5, 8, 25), (2, 5, 14), (3, 7, 21), (5, 6, 35), (4, 9, 36)]):
        if (small_side * den) % num:
            continue
        big = small_side * den // num
        nm = NAMES[(i + 32) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"Two similar triangular frames in {nm}'s workshop have corresponding sides in ratio {num} : {den}. A side of the smaller frame is {small_side} cm; find the corresponding side of the larger frame.",
            cm(big), opts_cm(big, (3, -3, 6)), f"Larger side={small_side}×{den}/{num}={big} cm, i.e. {cm(big)}.", "geo_similar_side", {"num": num, "den": den, "s": small_side}, expr="s*den/num", vars_={"num": num, "den": den, "s": small_side}, rng=rng)
    for i, (num, den, small_per) in enumerate([(3, 4, 30), (5, 7, 40), (2, 3, 24), (4, 5, 36), (6, 7, 42)]):
        if (small_per * den) % num:
            continue
        big = small_per * den // num
        nm = NAMES[(i + 36) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"Similar triangular banners have perimeter ratio {num} : {den} (smaller to larger). If {nm}'s smaller banner perimeter is {small_per} cm, what is the larger perimeter?",
            cm(big), opts_cm(big, (4, -4, 8)), f"Perimeters scale like sides: {small_per}×{den}/{num}={big} cm, i.e. {cm(big)}.", "geo_similar_perim", {"num": num, "den": den, "s": small_per}, expr="s*den/num", vars_={"num": num, "den": den, "s": small_per}, rng=rng)
    for i, (num, den, area) in enumerate([(3, 5, 54), (4, 5, 64), (2, 3, 36), (5, 7, 75), (3, 4, 48), (5, 6, 50)]):
        big = Fraction(area) * Fraction(den, num) ** 2
        if not (big * 100).denominator == 1:
            continue
        nm = NAMES[(i + 40) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"Two similar triangles on {nm}'s chart have side ratio {num} : {den}. The smaller triangle area is {fmt(big) if False else area} cm²; find the larger area.",
            cm(big), opts_cm(big, (10, -10, 20)), f"Areas scale as squares: {area}×({den}/{num})²={fmt(big)} cm², i.e. {cm(big)}.", "geo_similar_area", {"num": num, "den": den, "a": area}, expr="a*(den/num)**2", vars_={"num": num, "den": den, "a": area}, rng=rng)
    # shadow proportion
    for i, (ph, ps, ts_) in enumerate([(Fraction(3, 2), 2, 12), (2, 3, 18), (Fraction(5, 4), 2, 20), (3, 4, 16), (Fraction(9, 4), 3, 12), (1, 2, 15)]):
        h = Fraction(ph) * ts_ / Fraction(ps)
        if not (h * 100).denominator == 1:
            continue
        nm = NAMES[(i + 44) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"At one moment, {nm}'s pole of height {fmt(Fraction(ph))} m casts a {fmt(Fraction(ps))} m shadow while a nearby tree casts a {ts_} m shadow. How tall is the tree?",
            with_unit_m(h), [with_unit_m(h + 2), with_unit_m(h - 1) if h > 1 else with_unit_m(h + 3), with_unit_m(h + 4)], f"Height/shadow stays equal: tree={fmt(Fraction(ph))}×{ts_}/{fmt(Fraction(ps))}={fmt(h)} m, i.e. {with_unit_m(h)}.", "geo_shadow", {"ph": str(ph), "ps": ps, "ts": ts_}, expr="ph*ts/ps", vars_={"ph": float(ph), "ps": ps, "ts": ts_}, rng=rng)
    # angle bisector theorem segment
    for i, (ab, ac, bd) in enumerate([(8, 12, 10), (10, 15, 12), (6, 9, 8), (12, 18, 14), (9, 15, 12), (7, 14, 10)]):
        dc = Fraction(bd * ac, ab)
        if dc.denominator != 1:
            continue
        nm = NAMES[(i + 48) % len(NAMES)]; L = LAB[i % len(LAB)]
        add(cands, CH, "MEDIUM", f"In triangle {L[0]}{L[1]}{L[2]} drawn by {nm}, {L[1]}{L[2]} is split by the angle bisector from {L[0]}: {L[0]}{L[1]}={ab} cm, {L[0]}{L[2]}={ac} cm and the division segment near {L[1]} is {bd} cm. Find the other division segment.",
            cm(dc), opts_cm(dc, (2, -2, 4)), f"Bisector theorem: other segment={bd}×{ac}/{ab}={int(dc)} cm, i.e. {cm(dc)}.", "geo_bisector_seg", {"ab": ab, "ac": ac, "bd": bd}, expr="bd*ac/ab", vars_={"ab": ab, "ac": ac, "bd": bd}, rng=rng)
    # intercept theorem
    for i, (ad, db, ae) in enumerate([(4, 6, 9), (6, 3, 10), (8, 4, 12), (5, 10, 7), (9, 6, 12), (4, 8, 6)]):
        ec = Fraction(ae * db, ad)
        if ec.denominator != 1:
            continue
        nm = NAMES[(i + 52) % len(NAMES)]; L = LAB[(i + 1) % len(LAB)]
        add(cands, CH, "MEDIUM", f"A line parallel to {L[1]}{L[2]} cuts {L[0]}{L[1]} and {L[0]}{L[2]} in {nm}'s figure. Given AD={ad} cm, DB={db} cm and AE={ae} cm, find EC.",
            cm(ec), opts_cm(ec, (3, -3, 6)), f"AD/DB=AE/EC gives EC={ae}×{db}/{ad}={int(ec)} cm, i.e. {cm(ec)}.", "geo_intercept_ec", {"ad": ad, "db": db, "ae": ae}, expr="ae*db/ad", vars_={"ad": ad, "db": db, "ae": ae}, rng=rng)
    # centre/inscribed angle
    for i, a in enumerate([34, 41, 47, 53, 59, 66, 29, 38, 44, 57, 62, 71]):
        nm = NAMES[(i + 56) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"An inscribed angle in {nm}'s circle diagram is {a}°. What is the central angle standing on the same arc?",
            dego(2 * a), opts_deg(2 * a, (-12, 12, 20)), f"Central angle is twice the inscribed angle: 2×{a}={2*a}°, i.e. {dego(2*a)}.", "geo_centre_double", {"a": a}, expr="2*a", vars_={"a": a}, rng=rng)
    for i, c in enumerate([76, 88, 96, 104, 118, 132, 68, 84, 112, 124, 140, 92]):
        nm = NAMES[(i + 58) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"The centre of {nm}'s circular window subtends an angle of {c}° on an arc. What angle does the same arc make at a point on the remaining circumference?",
            dego(c // 2), opts_deg(c // 2, (-8, 8, 16)), f"Inscribed angle is half the central angle: {c}/2={c//2}°, i.e. {dego(c//2)}.", "geo_inscribed_half", {"c": c}, expr="c/2", vars_={"c": c}, rng=rng)
    # trapezium midsegment, centroid segments, incenter, two tangents
    for i, (a, b) in enumerate([(9, 15), (12, 20), (7, 13), (16, 24), (11, 19), (14, 22), (10, 26)]):
        nm = NAMES[(i + 3) % len(NAMES)]
        v = Fraction(a + b, 2)
        add(cands, CH, "MEDIUM", f"{nm} stretches fixing straps from the midpoints of the non-parallel sides of a trapezium with parallel sides {a} cm and {b} cm. How long is the strap joining those midpoints?",
            cm(v), opts_cm(v, (2, -2, 4)), f"Trapezium mid-segment=({a}+{b})/2={fmt(v)} cm, i.e. {cm(v)}.", "geo_trap_midseg", {"a": a, "b": b}, expr="(a+b)/2", vars_={"a": a, "b": b}, rng=rng)
    for i, m in enumerate([12, 15, 18, 24, 27, 30, 21, 33]):
        nm = NAMES[(i + 6) % len(NAMES)]; L = LAB[i % len(LAB)]
        v = Fraction(2 * m, 3)
        add(cands, CH, "MEDIUM", f"{nm} marks centroid G on median {L[0]}{L[1]} of triangle {L[0]}{L[1]}{L[2]}. If the whole median is {m} cm, what is the vertex-to-centroid part?",
            cm(v), opts_cm(v, (2, -2, 5)), f"Centroid divides a median 2:1 from the vertex, so vertex part=2×{m}/3={fmt(v)} cm, i.e. {cm(v)}.", "geo_centroid_vertex_seg", {"m": m}, expr="2*m/3", vars_={"m": m}, rng=rng)
    for i, (A, B) in enumerate([(48, 62), (54, 68), (42, 76), (60, 52), (38, 84), (66, 58), (46, 70)]):
        nm = NAMES[(i + 9) % len(NAMES)]; L = LAB[(i + 2) % len(LAB)]
        ans = 180 - (A + B) // 2
        add(cands, CH, "MEDIUM", f"In triangle {L[0]}{L[1]}{L[2]} inspected by {nm}, angles at {L[0]} and {L[1]} are {A}° and {B}°. Their bisectors meet inside the triangle. What angle forms at that meeting point?",
            dego(ans), opts_deg(ans, (-10, 10, 18)), f"Incentre angle=90°+C/2 where C=180−{A}−{B}={180-A-B}°, giving {ans}°, i.e. {dego(ans)}.", "geo_incenter_angle", {"A": A, "B": B}, expr="180-(A+B)/2", vars_={"A": A, "B": B}, rng=rng)
    for i, cen in enumerate([96, 108, 116, 124, 132, 144, 88, 152]):
        nm = NAMES[(i + 12) % len(NAMES)]
        ans = 180 - cen
        add(cands, CH, "MEDIUM", f"From an external point used by {nm}, two tangents touch a circle at A and B. If the centre angle AOB is {cen}°, what is the angle between the tangents?",
            dego(ans), opts_deg(ans, (-8, 8, 16)), f"Quadrilateral with two right angles gives {ans}°, i.e. {dego(ans)} (180−{cen}={ans}).", "geo_tangent_angle", {"cen": cen}, expr="180-cen", vars_={"cen": cen}, rng=rng)
    # sides from exterior, diagonals reverse
    for i, e in enumerate([36, 24, 30, 20, 18, 15, 12, 40, 45, 60]):
        nm = NAMES[(i + 15) % len(NAMES)]
        ans = 360 // e
        add(cands, CH, "MEDIUM", f"A regular polygon in {nm}'s set has exterior angle {e}°. How many sides has it?",
            str(ans), [str(ans + 2), str(ans - 2), str(ans + 5)], f"Sides=360/{e}={ans}, i.e. {ans}.", "geo_sides_from_exterior", {"e": e}, expr="360/e", vars_={"e": e}, rng=rng)
    for i, n in enumerate([6, 7, 8, 9, 10, 11, 12, 14]):
        d = n * (n - 3) // 2
        nm = NAMES[(i + 18) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"A convex polygon counted by {nm} has {d} diagonals. How many sides does the polygon have?",
            str(n), [str(n + 2), str(n - 1), str(n + 4)], f"n(n−3)/2={d} gives n={n} (positive root), i.e. {n}.", "geo_sides_from_diagonals", {"d": d}, expr="(3+sqrt(9+8*d))/2", vars_={"d": d}, rng=rng)
    # medium chord reverse (radius from chord+dist) with new contexts
    for i, (half, d) in enumerate([(9, 12), (15, 8), (20, 15), (24, 18), (12, 16), (28, 45), (11, 60)]):
        r2 = half * half + d * d
        r = int(math.isqrt(r2))
        if r * r != r2:
            continue
        nm = NAMES[(i + 22) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"{nm} stretches a chord of length {2*half} cm across a round board, {d} cm from its centre. What is the board's radius?",
            cm(r), opts_cm(r, (3, -3, 6)), f"Radius=√({half}²+{d}²)={r} cm, i.e. {cm(r)}.", "geo_radius_chord_dist", {"half": half, "d": d}, expr="sqrt(half*half+d*d)", vars_={"half": half, "d": d}, rng=rng)

    # ---------------- HARD ----------------
    # intersecting chords
    for i, (ap, pb, cp) in enumerate([(3, 8, 4), (5, 12, 6), (4, 15, 5), (6, 10, 8), (9, 4, 6), (8, 12, 16), (5, 18, 9), (7, 12, 14)]):
        pd = Fraction(ap * pb, cp)
        if pd.denominator != 1:
            continue
        nm = NAMES[(i + 26) % len(NAMES)]
        add(cands, CH, "HARD", f"Chords AB and CD of {nm}'s circle meet inside at P. If AP={ap} cm, PB={pb} cm and CP={cp} cm, find PD.",
            cm(pd), opts_cm(pd, (2, -2, 4)), f"Intersecting chords give AP×PB=CP×PD, so PD={ap}×{pb}/{cp}={int(pd)} cm, i.e. {cm(pd)}.", "geo_intersect_chords", {"ap": ap, "pb": pb, "cp": cp}, expr="ap*pb/cp", vars_={"ap": ap, "pb": pb, "cp": cp}, rng=rng)
    # tangent-secant find PA (construct x, PT, AB)
    for i, (x, pt) in enumerate([(4, 12), (6, 18), (8, 24), (9, 15), (12, 24), (5, 20), (10, 30), (16, 24)]):
        total = Fraction(pt * pt, x)
        ab = total - x
        if ab.denominator != 1 or ab <= 0:
            continue
        nm = NAMES[(i + 30) % len(NAMES)]
        add(cands, CH, "HARD", f"From external point P in {nm}'s diagram, tangent PT has length {pt} cm and a secant meets the circle first at A then at B, with AB={int(ab)} cm. Find PA.",
            cm(x), opts_cm(x, (2, -1, 4)), f"PT²=PA×PB gives {pt}²=x(x+{int(ab)}); the positive root is x={x} cm, i.e. {cm(x)}.", "geo_tansec_find_pa", {"pt": pt, "ab": int(ab), "x": x}, expr="(-ab+sqrt(ab*ab+4*pt*pt))/2", vars_={"pt": pt, "ab": int(ab)}, rng=rng)
    # tangent length from PA, AB (perfect square products)
    for i, (pa, pb) in enumerate([(4, 9), (9, 16), (3, 12), (8, 18), (5, 20), (6, 24), (12, 12), (2, 32)]):
        prod = pa * pb
        t = int(math.isqrt(prod))
        if t * t != prod:
            continue
        ab = pb - pa
        nm = NAMES[(i + 34) % len(NAMES)]
        add(cands, CH, "HARD", f"A tangent from P touches {nm}'s circle at T. A secant from P enters the circle at A and exits at B, with PA={pa} cm and AB={ab} cm. How long is PT?",
            cm(t), opts_cm(t, (2, -2, 4)), f"PT²=PA×PB={pa}×{pb}={prod}, so PT={t} cm, i.e. {cm(t)}.", "geo_tansec_len", {"pa": pa, "pb": pb}, expr="sqrt(pa*pb)", vars_={"pa": pa, "pb": pb}, rng=rng)
    # altitude to hypotenuse
    for i, (s1, s2) in enumerate([(4, 9), (9, 16), (16, 25), (2, 8), (3, 12), (25, 36), (5, 20), (8, 18)]):
        prod = s1 * s2
        h = int(math.isqrt(prod))
        if h * h != prod:
            continue
        nm = NAMES[(i + 38) % len(NAMES)]
        add(cands, CH, "HARD", f"In {nm}'s right triangle, the altitude to the hypotenuse divides it into segments of {s1} cm and {s2} cm. Find the altitude.",
            cm(h), opts_cm(h, (2, -2, 5)), f"Altitude is the geometric mean: h²={s1}×{s2}={prod}, so h={h} cm, i.e. {cm(h)}.", "geo_altitude_hyp", {"s1": s1, "s2": s2}, expr="sqrt(s1*s2)", vars_={"s1": s1, "s2": s2}, rng=rng)
    # median to hypotenuse
    for i, (a, b, c) in enumerate(tri[4:16]):
        nm = NAMES[(i + 42) % len(NAMES)]
        v = Fraction(c, 2)
        add(cands, CH, "HARD", f"A right-angled triangular plate with sides {a} cm, {b} cm and {c} cm is held by {nm}. Find the distance from the right-angle corner to the midpoint of the longest side.",
            cm(v), opts_cm(v, (2, -1, 4)), f"Median to hypotenuse is half the hypotenuse: {c}/2={fmt(v)} cm, i.e. {cm(v)}.", "geo_median_hyp", {"hyp": c}, expr="hyp/2", vars_={"hyp": c}, rng=rng)
    # Apollonius median
    for i, (m, halfbc) in enumerate([(10, 5), (13, 12), (15, 9), (17, 8), (20, 12), (11, 6), (14, 10)]):
        ssum = 2 * (m * m + halfbc * halfbc)
        bc = 2 * halfbc
        nm = NAMES[(i + 46) % len(NAMES)]; L = LAB[i % len(LAB)]
        add(cands, CH, "HARD", f"In triangle {L[0]}{L[1]}{L[2]} examined by {nm}, D is the midpoint of {L[1]}{L[2]}. If {L[1]}{L[0]}²+{L[0]}{L[2]}²={ssum} cm² and {L[1]}{L[2]}={bc} cm, find the median {L[0]}D.",
            cm(m), opts_cm(m, (3, -3, 6)), f"Apollonius: {ssum}=2(median²+{halfbc}²), so median²={m*m} and median={m} cm, i.e. {cm(m)}.", "geo_apollonius", {"s": ssum, "bc": bc}, expr="sqrt(s/2-(bc/2)**2)", vars_={"s": ssum, "bc": bc}, rng=rng)
    # Heronian inradius / circumradius
    heronian = [(13, 14, 15, 84), (5, 12, 13, 30), (6, 25, 29, 60), (10, 17, 21, 84), (9, 10, 17, 36), (7, 24, 25, 84), (12, 35, 37, 210), (20, 21, 29, 210)]
    for i, (a, b, c, area) in enumerate(heronian):
        s = (a + b + c) // 2
        if (a + b + c) % 2:
            continue
        if int(math.isqrt(s * (s - a) * (s - b) * (s - c))) ** 2 != s * (s - a) * (s - b) * (s - c):
            continue
        nm = NAMES[(i + 50) % len(NAMES)]
        rfr = Fraction(area, s)
        add(cands, CH, "HARD", f"A triangular metal sheet measured by {nm} has sides {a} cm, {b} cm and {c} cm. Find the radius of its inscribed circle.",
            f"{frac_str(rfr)} cm", [f"{frac_str(rfr+2)} cm", f"{frac_str(rfr-1)} cm" if rfr > 1 else f"{frac_str(rfr+3)} cm", f"{frac_str(rfr+4)} cm"], f"Semiperimeter s={s}; area={area} cm²; inradius=area/s={area}/{s}={frac_str(rfr)} cm, i.e. {frac_str(rfr)} cm.", "geo_inradius_heron", {"a": a, "b": b, "c": c, "s": s}, expr="sqrt(s*(s-a)*(s-b)*(s-c))/s", vars_={"a": a, "b": b, "c": c, "s": s}, rng=rng)
        rfr2 = Fraction(a * b * c, 4 * area)
        add(cands, CH, "HARD", f"{nm} wants the circumradius of a triangular frame with sides {a} cm, {b} cm and {c} cm. What is that radius?",
            f"{frac_str(rfr2)} cm", [f"{frac_str(rfr2+3)} cm", f"{frac_str(rfr2-2)} cm" if rfr2 > 2 else f"{frac_str(rfr2+5)} cm", f"{frac_str(rfr2+6)} cm"], f"Area={area} cm²; circumradius=abc/(4×area)={a*b*c}/{4*area}={frac_str(rfr2)} cm, i.e. {frac_str(rfr2)} cm.", "geo_circumradius_heron", {"a": a, "b": b, "c": c, "s": s}, expr="a*b*c/(4*sqrt(s*(s-a)*(s-b)*(s-c)))", vars_={"a": a, "b": b, "c": c, "s": s}, rng=rng)
    # inradius right triangle
    for i, (a, b, c) in enumerate(tri[8:20]):
        nm = NAMES[(i + 54) % len(NAMES)]
        v = Fraction(a + b - c, 2)
        if v <= 0:
            continue
        add(cands, CH, "HARD", f"A right triangle in {nm}'s model has legs {a} cm and {b} cm with hypotenuse {c} cm. Find its inradius.",
            cm(v), opts_cm(v, (1, -1, 3)), f"For a right triangle, r=(a+b−c)/2=({a}+{b}−{c})/2={fmt(v)} cm, i.e. {cm(v)}.", "geo_inradius_right", {"a": a, "b": b, "c": c}, expr="(a+b-c)/2", vars_={"a": a, "b": b, "c": c}, rng=rng)
    # cyclic consecutive then fourth: construct x0, first and third coefficients
    for i, (p1, b1, p3, b3, p2, b2) in enumerate([(2, 10, 1, 20, 3, -5), (1, 15, 3, 5, 2, 10), (3, 6, 2, 14, 1, 25), (2, 4, 2, 12, 4, -8), (1, 20, 4, 4, 3, 0)]):
        x0 = Fraction(180 - b1 - b3, p1 + p3)
        if x0.denominator != 1:
            continue
        x0i = int(x0)
        second = p2 * x0i + b2
        fourth = 180 - second
        if fourth <= 0 or second <= 0 or second >= 180:
            continue
        nm = NAMES[(i + 58) % len(NAMES)]
        b2s = f"+{b2}" if b2 >= 0 else f"{b2}"
        add(cands, CH, "HARD", f"A cyclic quadrilateral sketched by {nm} has first three consecutive angles ({p1}x+{b1})°, ({p2}x{b2s})° and ({p3}x+{b3})°. What is the fourth angle?",
            dego(fourth), opts_deg(fourth, (-12, 12, 20)), f"First and third are opposite: {p1+p3}x+{b1+b3}=180 so x={x0i}; second angle={second}°, fourth={fourth}°, i.e. {dego(fourth)}.", "geo_cyclic_consec_fourth", {"p1": p1, "b1": b1, "p3": p3, "b3": b3, "p2": p2, "b2": b2}, expr="180-(p2*((180-b1-b3)/(p1+p3))+b2)", vars_={"p1": p1, "b1": b1, "p3": p3, "b3": b3, "p2": p2, "b2": b2}, rng=rng)
    # polygon sum multiple
    for i, k in enumerate([2, 3, 4, 5, 6, 7]):
        nm = NAMES[(i + 60) % len(NAMES)]
        n = 2 * k + 2
        add(cands, CH, "HARD", f"{nm}'s polygon puzzle says its interior-angle sum is {k} times its exterior-angle sum. How many sides has the polygon?",
            str(n), [str(n + 3), str(n - 2), str(n + 6)], f"(n−2)×180={k}×360 gives n−2={2*k}, so n={n}, i.e. {n}.", "geo_poly_multiple", {"k": k}, expr="2*k+2", vars_={"k": k}, rng=rng)
    # interior angle -> sides (hard numbers)
    for i, inter in enumerate([156, 160, 165, 168, 170, 162, 150, 144]):
        if (180 - inter) == 0 or 360 % (180 - inter):
            continue
        n = 360 // (180 - inter)
        nm = NAMES[(i + 1) % len(NAMES)]
        add(cands, CH, "HARD", f"Each interior angle of {nm}'s regular polygon measures {inter}°. How many sides does it have?",
            str(n), [str(n + 4), str(n - 3), str(n + 8)], f"Exterior angle=180−{inter}={180-inter}°, sides=360/{180-inter}={n}, i.e. {n}.", "geo_sides_from_interior_hard", {"inter": inter}, expr="360/(180-inter)", vars_={"inter": inter}, rng=rng)
    # two chords same side / opposite sides radius (constructed)
    for i, (r, d1) in enumerate([(13, 5), (17, 8), (25, 7), (29, 20), (37, 12), (26, 10)]):
        half1sq = r * r - d1 * d1
        half1 = int(math.isqrt(half1sq))
        if half1 * half1 != half1sq:
            continue
        for gap in (3, 4, 6):
            d2 = d1 + gap
            half2sq = r * r - d2 * d2
            half2 = int(math.isqrt(half2sq))
            if half2 * half2 != half2sq or half2 == 0:
                continue
            nm = NAMES[(i + 3 + gap) % len(NAMES)]
            L1, L2 = 2 * half1, 2 * half2
            add(cands, CH, "HARD", f"Two parallel chords of lengths {L1} cm and {L2} cm lie on the same side of the centre in {nm}'s circular board and are {gap} cm apart. Find the diameter of the board.",
                cm(2 * r), opts_cm(2 * r, (4, -4, 8)), f"Distances from centre differ by {gap} cm and satisfy the chord relation, giving radius {r} cm, so diameter is {2*r} cm, i.e. {cm(2*r)}.", "geo_two_chords_same", {"l1": L1, "l2": L2, "g": gap}, expr="2*sqrt(((((l1/2)**2-(l2/2)**2)/g-g)/2)**2+(l1/2)**2)", vars_={"l1": L1, "l2": L2, "g": gap}, rng=rng)
    for i, (rname, d1, half1) in enumerate([(17, 15, 8), (25, 7, 24), (13, 12, 5), (29, 20, 21)]):
        # opposite sides: choose d2 as other triple leg for same r
        for (d2, half2) in [(8, 15), (24, 7), (5, 12), (21, 20)]:
            if d1 * d1 + half1 * half1 != rname * rname or d2 * d2 + half2 * half2 != rname * rname:
                continue
            if (d1, half1) == (d2, half2):
                continue
            gap = d1 + d2
            nm = NAMES[(i + 7) % len(NAMES)]
            L1, L2 = 2 * half1, 2 * half2
            add(cands, CH, "HARD", f"Parallel chords of lengths {L1} cm and {L2} cm in {nm}'s disc lie on opposite sides of its centre and are {gap} cm apart. What is the disc's radius?",
                cm(rname), opts_cm(rname, (3, -3, 6)), f"With centre distances {d1} cm and {d2} cm (sum {gap} cm), each half-chord completes a right triangle giving radius {rname} cm, i.e. {cm(rname)}.", "geo_two_chords_opp", {"l1": L1, "l2": L2, "g": gap}, expr="sqrt(((g+((l2/2)**2-(l1/2)**2)/g)/2)**2+(l1/2)**2)", vars_={"l1": L1, "l2": L2, "g": gap}, rng=rng)
    # equilateral point distances
    for i, (side, d1, d2) in enumerate([(6, 1, 2), (10, 2, 3), (8, 1, 3), (12, 2, 4), (14, 3, 2), (16, 4, 3)]):
        coeff = Fraction(side, 2)
        rest = d1 + d2
        ans_txt = f"{fmt(coeff)}√3−{rest} cm" if coeff != 1 else f"√3−{rest} cm"
        nm = NAMES[(i + 11) % len(NAMES)]
        add(cands, CH, "HARD", f"A point inside {nm}'s equilateral triangular tile of side {side} cm is at perpendicular distances {d1} cm and {d2} cm from two sides. Its distance from the third side is h cm; find h.",
            ans_txt, [f"{fmt(coeff)}√3−{rest+1} cm", f"{fmt(coeff)}√3−{rest-1} cm", f"{fmt(coeff+1)}√3−{rest} cm"], f"Altitude={fmt(coeff)}√3 cm equals {d1}+{d2}+h, so h={ans_txt}, i.e. {ans_txt}.", "geo_equilateral_point", {"side": side, "d1": d1, "d2": d2}, expr="side*sqrt(3)/2-d1-d2", vars_={"side": side, "d1": d1, "d2": d2}, rng=rng)
    # common tangent direct
    for i, (R, r, d, L) in enumerate([(10, 6, 10, None), (9, 5, 10, None), (13, 7, 15, None), (15, 9, 12, None), (17, 8, 20, None)]):
        val = d * d - (R - r) ** 2
        if val <= 0:
            continue
        coeff, rad = sqrt_frac(Fraction(val))
        ans_txt = surd(coeff, rad, "cm")
        nm = NAMES[(i + 14) % len(NAMES)]
        add(cands, CH, "HARD", f"Two circles of radii {R} cm and {r} cm have centres {d} cm apart in {nm}'s model. Find the length of a direct common tangent segment between the points of contact.",
            ans_txt, [surd(coeff + 1, rad, "cm"), surd(coeff, rad + 1, "cm"), cm(d)], f"L²=d²−(R−r)²={d*d}−{(R-r)**2}={val}, so L={ans_txt}, i.e. {ans_txt}.", "geo_common_tangent", {"R": R, "r": r, "d": d}, expr="sqrt(d*d-(R-r)**2)", vars_={"R": R, "r": r, "d": d}, rng=rng)
    # central chord
    for i, (R, th, kind) in enumerate([(8, 60, "int"), (12, 120, "s3"), (10, 90, "s2"), (14, 60, "int"), (9, 120, "s3"), (15, 90, "s2"), (7, 120, "s3")]):
        if kind == "int":
            ans_txt = cm(R)
            ds = [cm(R + 3), cm(R - 2) if R > 2 else cm(R + 5), cm(2 * R)]
        elif kind == "s3":
            ans_txt = surd(Fraction(R), 3, "cm")
            ds = [surd(Fraction(R + 2), 3, "cm"), surd(Fraction(R), 2, "cm"), cm(2 * R)]
        else:
            ans_txt = surd(Fraction(R), 2, "cm")
            ds = [surd(Fraction(R + 2), 2, "cm"), surd(Fraction(R), 3, "cm"), cm(2 * R)]
        nm = NAMES[(i + 17) % len(NAMES)]
        add(cands, CH, "HARD", f"A chord of {nm}'s circle of radius {R} cm subtends a central angle of {th}°. How long is the chord?",
            ans_txt, ds, f"Chord=2R sin({th}/2)°={ans_txt}, i.e. {ans_txt}.", "geo_central_chord", {"R": R, "theta": th}, expr="2*R*sin(theta*pi/180/2)", vars_={"R": R, "theta": th}, rng=rng)
    # major arc inscribed
    for i, arc in enumerate([210, 230, 250, 270, 290, 310, 220, 240, 260, 280]):
        nm = NAMES[(i + 20) % len(NAMES)]
        add(cands, CH, "HARD", f"An inscribed angle in {nm}'s circle intercepts a major arc of {arc}°. Find that inscribed angle.",
            dego(arc // 2), opts_deg(arc // 2, (-10, 10, 18)), f"Inscribed angle is half its arc: {arc}/2={arc//2}°, i.e. {dego(arc//2)}.", "geo_major_arc", {"arc": arc}, expr="arc/2", vars_={"arc": arc}, rng=rng)
    # median general (sides) from search
    cnt = 0
    for a in range(7, 22):
        for b in range(a, 22):
            for c_ in range(8, 24):
                if a + b <= c_ or a + c_ <= b or b + c_ <= a:
                    continue
                val = Fraction(2 * a * a + 2 * b * b - c_ * c_, 4)
                if val <= 0:
                    continue
                coeff, rad = sqrt_frac(val)
                ans_txt = surd(coeff, rad, "cm") if rad != 1 else cm(coeff)
                nm = NAMES[cnt % len(NAMES)]
                add(cands, CH, "HARD", f"A triangular frame measured by {nm} has sides {a} cm, {b} cm and {c_} cm. Find the median drawn to the side of length {c_} cm.",
                    ans_txt, [surd(coeff + 1, rad, "cm") if rad != 1 else cm(coeff + 1), surd(coeff, rad + 2, "cm") if rad != 1 else cm(coeff + 2), cm(c_)], f"Median m satisfies 4m²=2×{a}²+2×{b}²−{c_}²={4*val}, so m={ans_txt}, i.e. {ans_txt}.", "geo_median_general", {"a": a, "b": b, "c": c_}, expr="sqrt((2*a*a+2*b*b-c*c)/4)", vars_={"a": a, "b": b, "c": c_}, rng=rng)
                cnt += 1
                if cnt >= 14:
                    break
            if cnt >= 14:
                break
        if cnt >= 14:
            break
    # angle bisector length search
    cnt = 0
    for a_ in range(10, 26, 2):
        for b_ in range(9, 25, 3):
            c_ = a_ + b_
            # use bisector from A: sides b=AC, c=AB around A; opposite a=BC
            for bc in range(8, 30):
                if bc**2 >= (b_ + c_)**2 or abs(b_ - c_) >= bc:
                    continue
                L2 = Fraction(b_ * c_) * (1 - Fraction(bc * bc, (b_ + c_) ** 2))
                if L2 <= 0:
                    continue
                coeff, rad = sqrt_frac(L2)
                if rad > 60:
                    continue
                ans_txt = surd(coeff, rad, "cm") if rad != 1 else cm(coeff)
                nm = NAMES[(cnt + 5) % len(NAMES)]
                add(cands, CH, "HARD", f"In triangle ABC studied by {nm}, AB={c_} cm, AC={b_} cm and BC={bc} cm. Find the length of the internal bisector from A.",
                    ans_txt, [surd(coeff + 1, rad, "cm") if rad != 1 else cm(coeff + 1), surd(coeff, rad + 1, "cm") if rad != 1 else cm(coeff - 1) if coeff > 1 else cm(coeff + 2), cm(bc)], f"Bisector length squared = AB×AC×[1−(BC/(AB+AC))²] = {fmt(L2)}, so length is {ans_txt}, i.e. {ans_txt}.", "geo_bisector_length", {"a": bc, "b": b_, "c": c_}, expr="sqrt(b*c*(1-a*a/(b+c)**2))", vars_={"a": bc, "b": b_, "c": c_}, rng=rng)
                cnt += 1
                break
            if cnt >= 10:
                break
        if cnt >= 10:
            break
    # tangent segments total = perimeter
    for i, (a, b, c_) in enumerate([(9, 11, 14), (8, 15, 17), (10, 13, 18), (7, 12, 15), (11, 14, 19)]):
        nm = NAMES[(i + 23) % len(NAMES)]
        ans = a + b + c_
        add(cands, CH, "HARD", f"A circle is inscribed in {nm}'s triangular plate of sides {a} cm, {b} cm and {c_} cm. Find the sum of the six tangent segments from the vertices to their contact points.",
            cm(ans), opts_cm(ans, (4, -4, 8)), f"Each vertex contributes two equal tangent segments; over all vertices the total equals the perimeter {a+b+c_} cm, i.e. {cm(ans)}.", "geo_tangent_total", {"a": a, "b": b, "c": c_}, expr="a+b+c", vars_={"a": a, "b": b, "c": c_}, rng=rng)
    # bisector segment BD from sides+BC
    for i, (ab, ac, bc) in enumerate([(10, 14, 16), (12, 18, 20), (9, 15, 20), (14, 21, 25), (8, 12, 15)]):
        bd = Fraction(bc * ab, ab + ac)
        if bd.denominator != 1:
            continue
        nm = NAMES[(i + 27) % len(NAMES)]
        add(cands, CH, "HARD", f"In triangle ABC measured by {nm}, AB={ab} cm, AC={ac} cm and BC={bc} cm. The bisector from A meets BC at D; find BD.",
            cm(bd), opts_cm(bd, (3, -2, 6)), f"BD/BC=AB/(AB+AC), so BD={bc}×{ab}/{ab+ac}={int(bd)} cm, i.e. {cm(bd)}.", "geo_bisector_bd_hard", {"ab": ab, "ac": ac, "bc": bc}, expr="bc*ab/(ab+ac)", vars_={"ab": ab, "ac": ac, "bc": bc}, rng=rng)
    # centroid area partition
    for i, area in enumerate([72, 90, 108, 126, 81, 99, 117]):
        nm = NAMES[(i + 31) % len(NAMES)]
        v = area // 3
        add(cands, CH, "HARD", f"Medians of {nm}'s triangular plot meet at G and the whole plot area is {area} cm². What is the area of triangle ABG formed by side AB and G?",
            cm(v), opts_cm(v, (6, -6, 12)), f"Centroid splits the triangle into three equal areas at the sides; ABG area={area}/3={v} cm², i.e. {cm(v)}.", "geo_centroid_area", {"area": area}, expr="area/3", vars_={"area": area}, rng=rng)
    # parallel cut area scale
    for i, (p, q, small) in enumerate([(3, 2, 81), (2, 3, 32), (3, 1, 45), (4, 3, 64), (2, 1, 36), (5, 3, 50)]):
        whole = Fraction(small) * Fraction(p + q, p) ** 2
        if not (whole * 100).denominator == 1:
            continue
        nm = NAMES[(i + 35) % len(NAMES)]
        add(cands, CH, "HARD", f"A line parallel to one side of {nm}'s triangle cuts the other two sides in the ratio {p} : {q} from the corresponding vertices. If the smaller triangle area is {small} cm², find the whole triangle area.",
            cm(whole), opts_cm(whole, (10, -10, 20)), f"Side scale small:whole={p}:{p+q}; area scale={p*p}:{(p+q)**2}; whole={small}×{(p+q)**2}/{p*p}={fmt(whole)} cm², i.e. {cm(whole)}.", "geo_parallel_area", {"p": p, "q": q, "small": small}, expr="small*((p+q)/p)**2", vars_={"p": p, "q": q, "small": small}, rng=rng)
    # sector area
    for i, (r, th) in enumerate([(7, 90), (14, 60), (21, 90), (7, 180), (14, 120), (28, 45)]):
        val = Fraction(22, 7) * r * r * th / 360
        if not (val * 100).denominator == 1:
            continue
        nm = NAMES[(i + 39) % len(NAMES)]
        add(cands, CH, "HARD", f"{nm} cuts a sector of angle {th}° from a circular sheet of radius {r} cm. Using π=22/7, find the sector area.",
            cm(val), opts_cm(val, (10, -10, 20)), f"Sector area=(θ/360)πr² with π=22/7 gives {fmt(val)} cm², i.e. {cm(val)}.", "geo_sector_area", {"r": r, "theta": th}, expr="(22/7)*r*r*theta/360", vars_={"r": r, "theta": th}, rng=rng)
    # circumcentre angle chase
    for i, (cen, g) in enumerate([(100, 20), (116, 27), (92, 18), (124, 24), (108, 31)]):
        ans = (180 - cen) // 2 + g
        nm = NAMES[(i + 43) % len(NAMES)]
        add(cands, CH, "HARD", f"O is the circumcentre of triangle PQR in {nm}'s figure. If angle QOR is {cen}° and angle OPR is {g}°, find angle PRQ.",
            dego(ans), opts_deg(ans, (-8, 8, 14)), f"In isosceles OQR, angle ORQ=(180−{cen})/2={(180-cen)//2}°; adding OPR part {g}° gives {ans}°, i.e. {dego(ans)}.", "geo_circumcentre_chase", {"cen": cen, "g": g}, expr="(180-cen)/2+g", vars_={"cen": cen, "g": g}, rng=rng)
    return cands


def with_unit_m(v):
    return f"{fmt(Fraction(v))} m"
