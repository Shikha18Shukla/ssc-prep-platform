"""Coordinate Geometry candidates."""
from __future__ import annotations

import math
import random
from fractions import Fraction

from adv_completion_common import NAMES, F, fmt, frac_str, surd, sqrt_frac, add, pt

CH = "coordinate-geometry"
GRIDS = ["On squared paper", "On a classroom coordinate grid", "On a surveying map", "On graph paper in a laboratory notebook", "On a computer plotting screen", "On a chart pinned in a corridor"]


def P(x, y):
    return pt(Fraction(x), Fraction(y))


def dist_opts(ans_int):
    return [str(ans_int + 2), str(ans_int - 1) if ans_int > 1 else str(ans_int + 3), str(ans_int + 4)]


def coordinate_candidates():
    cands = []
    rng = random.Random(23)

    # ---- EASY distance (integer triples, varied wording) ----
    cases = []
    for dx, dy in [(3, 4), (6, 8), (5, 12), (9, 12), (8, 15), (12, 16), (7, 24), (20, 21), (4, 3), (10, 24), (9, 40)]:
        cases.append((dx, dy))
    for i, (dx, dy) in enumerate(cases * 2):
        x1 = (i * 3) % 7 - 5
        y1 = (i * 2) % 9 - 4
        x2, y2 = x1 + dx, y1 + dy
        if i % 2:
            y2 = y1 - dy
        d = int(math.isqrt(dx * dx + dy * dy))
        nm = NAMES[(i + 2) % len(NAMES)]
        g = GRIDS[i % len(GRIDS)]
        L = ("P", "Q") if i % 3 == 0 else (("A", "B") if i % 3 == 1 else ("M", "N"))
        ts = [
            f"{g}, {nm} marks {L[0]}{P(x1,y1)} and {L[1]}{P(x2,y2)}. How far apart are the two marked points?",
            f"{nm} plots points {P(x1,y1)} and {P(x2,y2)} on a coordinate grid. Find the straight-line distance between them.",
            f"Two garden markers placed by {nm} have grid positions {P(x1,y1)} and {P(x2,y2)}. What is the distance between the markers?",
            f"On {nm}'s seating-plan grid, seats are labelled by the coordinates {P(x1,y1)} and {P(x2,y2)}. Determine the separation of the seats.",
        ]
        add(cands, CH, "EASY", ts[i % 4], str(d), dist_opts(d), f"Distance=√(({x2}−{x1})²+({y2}−{y1})²)=√{dx*dx+dy*dy}={d}, i.e. {d}.", "coord_distance", {"x1": x1, "y1": y1, "x2": x2, "y2": y2}, expr="sqrt((x2-x1)**2+(y2-y1)**2)", vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2}, rng=rng)
    # midpoint easy
    for i in range(18):
        x1 = (i * 2) % 9 - 6; y1 = (i * 3) % 11 - 5
        x2 = x1 + 2 * ((i % 5) - 2); y2 = y1 + 2 * ((i % 4) - 1)
        mx, my = (x1 + x2) // 2, (y1 + y2) // 2
        nm = NAMES[(i + 6) % len(NAMES)]; g = GRIDS[(i + 1) % len(GRIDS)]
        ts = [
            f"{g}, {nm} joins {P(x1,y1)} to {P(x2,y2)} with a thread. Where is the midpoint of the thread?",
            f"Find the centre point halfway between {P(x1,y1)} and {P(x2,y2)} on {nm}'s coordinate chart.",
            f"{nm} needs the halfway grid position between landmarks at {P(x1,y1)} and {P(x2,y2)}. What are its coordinates?",
        ]
        add(cands, CH, "EASY", ts[i % 3], P(mx, my), [P(mx + 2, my), P(mx, my + 2), P(mx - 2, my - 1)], f"Midpoint averages coordinates: (({x1}+{x2})/2,({y1}+{y2})/2)={P(mx,my)}, i.e. {P(mx,my)}.", "coord_midpoint", {"x1": x1, "y1": y1, "x2": x2, "y2": y2}, point_expr=["(x1+x2)/2", "(y1+y2)/2"], vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2}, audit_kind="point", rng=rng)
    # distance from origin, axis distances, quadrants, reflections, translations, slopes simple
    for i, (x, y) in enumerate([(3, 4), (-6, 8), (5, -12), (-9, 12), (8, -15), (0, 7), (-11, 0), (7, -24)]):
        d = int(math.isqrt(x * x + y * y))
        nm = NAMES[(i + 10) % len(NAMES)]
        add(cands, CH, "EASY", f"{nm} measures from the origin to the plotted point {P(x,y)}. How long is that straight distance?",
            str(d), dist_opts(d), f"Distance from origin=√({x}²+({y})²)={d}, i.e. {d}.", "coord_origin_dist", {"x": x, "y": y}, expr="sqrt(x*x+y*y)", vars_={"x": x, "y": y}, rng=rng)
    for i, (x, y) in enumerate([(4, 9), (-3, 7), (6, -2), (-8, -5), (2, 11), (-1, -13), (9, 4), (-7, 3)]):
        q = "I" if x > 0 and y > 0 else ("II" if x < 0 and y > 0 else ("III" if x < 0 and y < 0 else "IV"))
        nm = NAMES[(i + 14) % len(NAMES)]
        others = [r for r in ["I", "II", "III", "IV"] if r != q][:3]
        ts = [
            f"{nm} plots a beacon at {P(x,y)} on a four-quadrant grid. In which quadrant does the beacon lie?",
            f"A sensor positioned by {nm} reads coordinates {P(x,y)}. Which quadrant of the grid contains the sensor?",
        ]
        add(cands, CH, "EASY", ts[i % 2], q, others, f"Signs of ({x}, {y}) place the point in Quadrant {q}, i.e. {q}.", "coord_quadrant", {"x": x, "y": y, "q": q}, audit_kind="quadrant", vars_={"x": x, "y": y}, rng=rng)
    for i, (x, y) in enumerate([(3, -5), (-4, 6), (7, 2), (-2, -9), (5, 8), (-6, -1), (1, -7), (-8, 4)]):
        nm = NAMES[(i + 18) % len(NAMES)]
        mode = i % 3
        if mode == 0:
            ans = P(x, -y); ds = [P(-x, y), P(-x, -y), P(y, x)]
            text = f"{nm} flips the plotted point {P(x,y)} over the horizontal axis. Where does the flipped point land?"
            expl = f"Reflection in the x-axis keeps x and changes the sign of y: {P(x,-y)}, i.e. {P(x,-y)}."
            pexpr = ["x", "-y"]
        elif mode == 1:
            ans = P(-x, y); ds = [P(x, -y), P(-x, -y), P(y, x)]
            text = f"A mirror placed along the vertical axis on {nm}'s chart reflects {P(x,y)}. What is the image point?"
            expl = f"Reflection in the y-axis keeps y and negates x: {P(-x,y)}, i.e. {P(-x,y)}."
            pexpr = ["-x", "y"]
        else:
            ans = P(-x, -y); ds = [P(x, -y), P(-x, y), P(-y, -x)]
            text = f"{nm} rotates the grid point {P(x,y)} through half a turn about the origin. Find its new position."
            expl = f"Half-turn about the origin maps (x,y) to (−x,−y): {P(-x,-y)}, i.e. {P(-x,-y)}."
            pexpr = ["-x", "-y"]
        add(cands, CH, "EASY", text, ans, ds, expl, "coord_reflect", {"x": x, "y": y}, point_expr=pexpr, vars_={"x": x, "y": y}, audit_kind="point", rng=rng)
    for i, (x, y, dx, dy) in enumerate([(2, 3, 4, -1), (-1, 5, -3, 2), (6, -2, -5, 4), (0, 4, 3, 3), (-4, -1, 6, -2)]):
        nm = NAMES[(i + 22) % len(NAMES)]
        ans = P(x + dx, y + dy)
        add(cands, CH, "EASY", f"{nm} slides a token from {P(x,y)} by a shift of ({dx}, {dy}) on the grid. Where does the token finish?",
            ans, [P(x + dx + 1, y + dy), P(x + dx, y + dy - 2), P(x - dx, y - dy)], f"Add the shift: ({x}+{dx}, {y}+{dy})={ans}, i.e. {ans}.", "coord_translate", {"x": x, "y": y, "dx": dx, "dy": dy}, point_expr=["x+dx", "y+dy"], vars_={"x": x, "y": y, "dx": dx, "dy": dy}, audit_kind="point", rng=rng)
    for i, (x1, y1, x2, y2) in enumerate([(1, 1, 5, 9), (2, -1, 2, 8), (-3, 4, 5, 4), (0, 2, 6, 8), (-2, -3, 4, 3), (3, 7, 3, -2)]):
        nm = NAMES[(i + 26) % len(NAMES)]
        if x2 == x1:
            ans = "undefined"; ds = ["0", "1", "-1"]
            expl = f"Both points share x={x1}, so the line is vertical and its slope is undefined, i.e. undefined."
            ak = "slope_text"; pexpr = None
        elif y2 == y1:
            ans = "0"; ds = ["1", "-1", "undefined"]
            expl = f"Both points share y={y1}, so the line is horizontal and its slope is 0, i.e. 0."
            ak = "slope_text"; pexpr = None
        else:
            m = Fraction(y2 - y1, x2 - x1)
            ans = frac_str(m); ds = [frac_str(-m), frac_str(Fraction(1, 1) / m) if m != 0 else "1", frac_str(m + 1)]
            expl = f"Slope=({y2}−{y1})/({x2}−{x1})={frac_str(m)}, i.e. {frac_str(m)}."
            ak = "expr"; pexpr = None
        add(cands, CH, "EASY", f"{nm} draws a straight lane through {P(x1,y1)} and {P(x2,y2)}. What is the lane's gradient (slope)?",
            ans, ds, expl, "coord_slope_easy", {"x1": x1, "y1": y1, "x2": x2, "y2": y2}, expr="(y2-y1)/(x2-x1)" if x2 != x1 else None, vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2}, audit_kind=ak, rng=rng)
    for i, (x, y) in enumerate([(7, 3), (-4, 9), (0, -6), (5, 0), (-2, -8), (11, -4)]):
        nm = NAMES[(i + 30) % len(NAMES)]
        part = "abscissa" if i % 2 == 0 else "ordinate"
        val = x if i % 2 == 0 else y
        add(cands, CH, "EASY", f"For the point {P(x,y)} plotted by {nm}, what is its {part}?",
            str(val), [str(val + 2), str(val - 3), str(-val) if val != 0 else "1"], f"The {part} of {P(x,y)} is {val}, i.e. {val}.", "coord_coordinate_value", {"x": x, "y": y, "which": part}, expr="x" if part == "abscissa" else "y", vars_={"x": x, "y": y}, rng=rng)
    # distance along axis (easy)
    for i, (a, b) in enumerate([(-6, 4), (2, 11), (-3, -10), (5, -4), (-8, 0), (1, 9)]):
        nm = NAMES[(i + 34) % len(NAMES)]
        d = abs(b - a)
        add(cands, CH, "EASY", f"Two markers on {nm}'s horizontal axis sit at x={a} and x={b}. How many units separate them?",
            str(d), dist_opts(d), f"Separation=|{b}−({a})|={d}, i.e. {d}.", "coord_axis_dist", {"a": a, "b": b}, expr="abs(b-a)", vars_={"a": a, "b": b}, rng=rng)

    # ---- MEDIUM ----
    # section formula internal (choose divisible)
    for i, (x1, y1, x2, y2, m, n) in enumerate([(-3, 2, 9, 8, 1, 2), (2, -4, 8, 5, 2, 1), (0, 1, 9, 10, 2, 1), (-4, 3, 8, -6, 1, 2), (1, -3, 7, 9, 2, 1), (-6, 4, 6, -8, 1, 3), (3, 0, 12, 9, 1, 2), (-2, 5, 10, -7, 3, 1)]):
        px = Fraction(m * x2 + n * x1, m + n); py = Fraction(m * y2 + n * y1, m + n)
        if px.denominator not in (1,) and (px * 2).denominator != 1:
            pass
        nm = NAMES[(i + 38) % len(NAMES)]; g = GRIDS[(i + 2) % len(GRIDS)]
        ans = P(px, py)
        ts = [
            f"{g}, {nm} places a junction dividing the route from {P(x1,y1)} to {P(x2,y2)} internally in the ratio {m} : {n}. Find the junction's coordinates.",
            f"A point chosen by {nm} splits the segment joining {P(x1,y1)} and {P(x2,y2)} internally as {m} : {n}. What are its coordinates?",
        ]
        add(cands, CH, "MEDIUM", ts[i % 2], ans, [P(px + 2, py), P(px, py - 2), P(px - 1, py + 1)], f"Section formula gives ({m}×{x2}+{n}×{x1})/{m+n} and ({m}×{y2}+{n}×{y1})/{m+n}, i.e. {ans}.", "coord_section_internal", {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "m": m, "n": n}, point_expr=["(m*x2+n*x1)/(m+n)", "(m*y2+n*y1)/(m+n)"], vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2, "m": m, "n": n}, audit_kind="point", rng=rng)
    # centroid medium
    for i, (a, b, c) in enumerate([((1, 2), (4, 5), (7, 3)), ((0, 0), (6, 3), (3, 9)), ((-2, 1), (5, 4), (2, 10)), ((3, -1), (8, 2), (4, 8))]):
        gx = Fraction(a[0] + b[0] + c[0], 3); gy = Fraction(a[1] + b[1] + c[1], 3)
        nm = NAMES[(i + 42) % len(NAMES)]
        ans = P(gx, gy)
        add(cands, CH, "MEDIUM", f"{nm} hangs a triangular mobile with corners {P(a[0],a[1])}, {P(b[0],b[1])} and {P(c[0],c[1])}. At which grid point is its centre of gravity (centroid)?",
            ans, [P(gx + 1, gy), P(gx, gy - 1), P(gx - 1, gy + 1)], f"Centroid averages the three vertices, giving {ans}, i.e. {ans}.", "coord_centroid", {"x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "x3": c[0], "y3": c[1]}, point_expr=["(x1+x2+x3)/3", "(y1+y2+y3)/3"], vars_={"x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "x3": c[0], "y3": c[1]}, audit_kind="point", rng=rng)
    # triangle area shoelace medium
    for i, (a, b, c) in enumerate([((0, 0), (6, 0), (2, 4)), ((1, 1), (7, 2), (3, 6)), ((-2, 0), (4, 0), (1, 5)), ((0, 3), (5, 3), (2, -2)), ((2, 2), (8, 5), (4, 9))]):
        area2 = abs(a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
        area = Fraction(area2, 2)
        nm = NAMES[(i + 46) % len(NAMES)]
        ans = fmt(area)
        add(cands, CH, "MEDIUM", f"{nm} stretches a triangular tarp with corners {P(a[0],a[1])}, {P(b[0],b[1])} and {P(c[0],c[1])}. What is the tarp's area in square units?",
            ans, [fmt(area + 2), fmt(area - 1) if area > 1 else fmt(area + 3), fmt(area * 2)], f"Shoelace formula gives area={ans} square units, i.e. {ans}.", "coord_tri_area", {"x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "x3": c[0], "y3": c[1]}, expr="abs(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2))/2", vars_={"x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "x3": c[0], "y3": c[1]}, rng=rng)
    # slope / parallel / perpendicular medium
    for i, (x1, y1, x2, y2) in enumerate([(-4, 7, 2, 3), (1, -2, 7, 10), (-5, 2, 3, 14), (4, 9, -2, -3), (0, 5, 8, -7)]):
        m = Fraction(y2 - y1, x2 - x1)
        nm = NAMES[(i + 50) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"A ramp drawn by {nm} rises through grid points {P(x1,y1)} and {P(x2,y2)}. Calculate the ramp's slope.",
            frac_str(m), [frac_str(-m), frac_str(Fraction(1, 1) / m) if m else "1", frac_str(m + 1)], f"Slope=({y2}−{y1})/({x2}−{x1})={frac_str(m)}, i.e. {frac_str(m)}.", "coord_slope_med", {"x1": x1, "y1": y1, "x2": x2, "y2": y2}, expr="(y2-y1)/(x2-x1)", vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2}, rng=rng)
    for i, m in enumerate([Fraction(1, 4), Fraction(2, 3), Fraction(-3, 5), Fraction(5, 2), Fraction(-1, 6), Fraction(4, 3)]):
        nm = NAMES[(i + 54) % len(NAMES)]
        perp = -1 / m
        add(cands, CH, "MEDIUM", f"A guide line used by {nm} has slope {frac_str(m)}. A second line must be perpendicular to it. What slope must the second line have?",
            frac_str(perp), [frac_str(-m), frac_str(1 / m), frac_str(m)], f"Perpendicular slopes have product −1, so slope=−1/({frac_str(m)})={frac_str(perp)}, i.e. {frac_str(perp)}.", "coord_perp_slope", {"m": str(m)}, expr="-1/m", vars_={"m": float(m)}, rng=rng)
    # intercepts medium
    for i, (a, b, c_) in enumerate([(2, 3, 12), (4, 5, 20), (3, -2, 6), (5, 4, 20), (2, -3, -6), (6, 3, 18)]):
        nm = NAMES[(i + 58) % len(NAMES)]
        ask_x = i % 2 == 0
        if ask_x:
            v = Fraction(c_, a); ans = frac_str(v)
            text = f"The straight boundary {a}x+{b}y={c_} on {nm}'s map meets the horizontal axis. At what x-value is that meeting point?"
            expl = f"Set y=0: {a}x={c_}, so x={ans}, i.e. {ans}."
            expr = "c/a"; vars_ = {"a": a, "c": c_}
        else:
            v = Fraction(c_, b); ans = frac_str(v)
            text = f"Boundary line {a}x+{b}y={c_} in {nm}'s plan crosses the vertical axis. What is the y-coordinate there?"
            expl = f"Set x=0: {b}y={c_}, so y={ans}, i.e. {ans}."
            expr = "c/b"; vars_ = {"b": b, "c": c_}
        ds = [frac_str(v + 2), frac_str(v - 1) if v > 0 else frac_str(v + 3), frac_str(-v) if v else "1"]
        add(cands, CH, "MEDIUM", text, ans, ds, expl, "coord_intercept", {"a": a, "b": b, "c": c_}, expr=expr, vars_=vars_, rng=rng)
    # equation y-intercept given slope+point medium (numeric answer avoids string-format audit)
    for i, (m, x0, y0) in enumerate([(2, 1, 3), (-3, 2, 5), (Fraction(1, 2), 4, 1), (4, -1, 2), (-2, 3, -4), (3, 0, -5)]):
        c_ = Fraction(y0) - Fraction(m) * x0
        nm = NAMES[(i + 1) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"{nm}'s lane has slope {frac_str(Fraction(m))} and passes through {P(x0,y0)}. Where does it cross the vertical axis (what is its y-intercept)?",
            frac_str(c_), [frac_str(c_ + 3), frac_str(c_ - 2), frac_str(-c_) if c_ else "2"], f"y-intercept c=y0−m·x0={y0}−({frac_str(Fraction(m))})×{x0}={frac_str(c_)}, i.e. {frac_str(c_)}.", "coord_y_intercept", {"m": str(m), "x0": x0, "y0": y0}, expr="y0-m*x0", vars_={"m": float(m), "x0": x0, "y0": y0}, rng=rng)
    # collinear k medium (third y from line through first two)
    for i, (x1, y1, x2, y2, x3) in enumerate([(1, 2, 4, 8, 7), (0, 3, 3, 9, 5), (2, 1, 5, 7, 8), (-1, 4, 2, 10, 5), (3, -2, 6, 4, 9)]):
        m = Fraction(y2 - y1, x2 - x1)
        y3 = y1 + m * (x3 - x1)
        nm = NAMES[(i + 5) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"{nm} suspects the three lamps at {P(x1,y1)}, {P(x2,y2)} and ({x3}, k) lie on one straight line. What must k be?",
            frac_str(y3), [frac_str(y3 + 2), frac_str(y3 - 2), frac_str(y3 + 4)], f"Slope of the first two is {frac_str(m)}; hence k={y1}+{frac_str(m)}×({x3}−{x1})={frac_str(y3)}, i.e. {frac_str(y3)}.", "coord_collinear_y", {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "x3": x3}, expr="y1+(y2-y1)/(x2-x1)*(x3-x1)", vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2, "x3": x3}, rng=rng)
    # intersection point medium
    for i, (a1, b1, c1, a2, b2, c2) in enumerate([(1, 1, 7, 1, -1, 1), (2, 3, 12, 1, 1, 5), (3, -1, 5, 1, 2, 7), (1, 2, 8, 2, -1, 4)]):
        det = a1 * b2 - a2 * b1
        if det == 0:
            continue
        X = Fraction(c1 * b2 - c2 * b1, det); Y = Fraction(a1 * c2 - a2 * c1, det)
        nm = NAMES[(i + 9) % len(NAMES)]
        ans = P(X, Y)
        add(cands, CH, "MEDIUM", f"Two boundary lines {a1}x+{b1}y={c1} and {a2}x+{b2}y={c2} are used by {nm}. Where do they intersect?",
            ans, [P(X + 1, Y), P(X, Y - 1), P(Y, X)], f"Solving the pair gives x={frac_str(X)}, y={frac_str(Y)}, i.e. {ans}.", "coord_intersection", {"a1": a1, "b1": b1, "c1": c1, "a2": a2, "b2": b2, "c2": c2}, point_expr=["(c1*b2-c2*b1)/(a1*b2-a2*b1)", "(a1*c2-a2*c1)/(a1*b2-a2*b1)"], vars_={"a1": a1, "b1": b1, "c1": c1, "a2": a2, "b2": b2, "c2": c2}, audit_kind="point", rng=rng)
    # external section medium
    for i, (x1, y1, x2, y2, m, n) in enumerate([(1, 2, 7, 8, 3, 1), (-3, 2, 9, 8, 2, 1), (0, 0, 6, 9, 4, 1)]):
        px = Fraction(m * x2 - n * x1, m - n); py = Fraction(m * y2 - n * y1, m - n)
        nm = NAMES[(i + 13) % len(NAMES)]
        ans = P(px, py)
        add(cands, CH, "MEDIUM", f"Outside the segment from {P(x1,y1)} to {P(x2,y2)}, {nm} needs the point dividing it externally in the ratio {m} : {n}. What are its coordinates?",
            ans, [P(px + 2, py), P(px, py - 3), P(px - 2, py + 2)], f"External section formula gives ({m}×{x2}−{n}×{x1})/{m-n} and ({m}×{y2}−{n}×{y1})/{m-n}, i.e. {ans}.", "coord_section_external", {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "m": m, "n": n}, point_expr=["(m*x2-n*x1)/(m-n)", "(m*y2-n*y1)/(m-n)"], vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2, "m": m, "n": n}, audit_kind="point", rng=rng)
    # ratio divided by axis medium (ratio text audit via _audit_kind ratio_axis params)
    for i, (x1, y1, x2, y2) in enumerate([(3, -5, 5, 4), (1, 6, 5, -2), (-2, -4, 6, 4)]):
        # y=0 division ratio m:n with my+n weights: (m*y2+n*y1)/(m+n)=0 => m:n = -y1:y2 absolute handling positive y signs opposite
        m_, n_ = abs(y1), abs(y2)
        g = math.gcd(m_, n_); m_, n_ = m_ // g, n_ // g
        if m_ == 0 or n_ == 0:
            continue
        nm = NAMES[(i + 17) % len(NAMES)]
        ans = f"{m_}:{n_}"
        swapped = f"{n_}:{m_}"
        add(cands, CH, "MEDIUM", f"The segment joining {P(x1,y1)} and {P(x2,y2)} is cut by the horizontal axis in {nm}'s diagram. In what ratio (from the first point) does the axis divide it?",
            ans, [swapped, f"{m_+1}:{n_}", f"{m_}:{n_+1}"], f"At y=0 the section weights satisfy {m_}×{y2}+{n_}×{y1}=0 up to the stated order, giving ratio {ans}, i.e. {ans}.", "coord_axis_ratio", {"y1": y1, "y2": y2}, audit_kind="axis_ratio", vars_={"y1": y1, "y2": y2}, rng=rng)
    # perpendicular bisector midpoint-based numeric: find midpoint (easy-medium filler with different wording)
    for i, (x1, y1, x2, y2) in enumerate([(-2, 1, 4, 5), (3, -4, 7, 2), (-5, 6, 1, -2)]):
        mx, my = (x1 + x2) // 2, (y1 + y2) // 2
        if (x1 + x2) % 2 or (y1 + y2) % 2:
            continue
        nm = NAMES[(i + 21) % len(NAMES)]
        ans = P(mx, my)
        add(cands, CH, "MEDIUM", f"A perpendicular bisector used by {nm} for the segment {P(x1,y1)}–{P(x2,y2)} must pass through the segment's midpoint. What is that midpoint?",
            ans, [P(mx + 3, my), P(mx, my + 3), P(mx - 2, my - 2)], f"Midpoint averages endpoints: {ans}, i.e. {ans}.", "coord_perpbis_midpoint", {"x1": x1, "y1": y1, "x2": x2, "y2": y2}, point_expr=["(x1+x2)/2", "(y1+y2)/2"], vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2}, audit_kind="point", rng=rng)

    # ---- HARD ----
    # parallelogram fourth vertex
    for i, (a, b, c) in enumerate([((1, 2), (6, 2), (8, 6)), ((0, 0), (5, 1), (7, 6)), ((-2, 3), (4, 3), (6, 8)), ((2, -1), (7, 3), (5, 9))]):
        dx, dy = a[0] + c[0] - b[0], a[1] + c[1] - b[1]
        nm = NAMES[(i + 25) % len(NAMES)]
        ans = P(dx, dy)
        ts = [
            f"Three consecutive corners of a parallelogram pegged by {nm} are {P(a[0],a[1])}, {P(b[0],b[1])} and {P(c[0],c[1])}. Where is the fourth corner?",
            f"{nm} has three vertices of a parallelogram plot at {P(a[0],a[1])}, {P(b[0],b[1])} and {P(c[0],c[1])} in order. Find the remaining vertex.",
        ]
        add(cands, CH, "HARD", ts[i % 2], ans, [P(dx + 2, dy), P(dx, dy - 2), P(dx - 1, dy + 3)], f"Diagonals of a parallelogram share a midpoint, so fourth=first+third−second={ans}, i.e. {ans}.", "coord_parallelogram_fourth", {"x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "x3": c[0], "y3": c[1]}, point_expr=["x1+x3-x2", "y1+y3-y2"], vars_={"x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "x3": c[0], "y3": c[1]}, audit_kind="point", rng=rng)
    # equidistant point on x-axis
    for i, (a, b) in enumerate([((-2, 3), (4, 3)), ((-1, 5), (7, 5)), ((0, 4), (8, 4)), ((-4, 2), (4, 6))]):
        # point (x,0) equidistant: (x-xa)^2+ya^2=(x-xb)^2+yb^2
        # solve linear: x = ((xb^2+yb^2)-(xa^2+ya^2))/(2(xb-xa))
        X = Fraction((b[0]**2 + b[1]**2) - (a[0]**2 + a[1]**2), 2 * (b[0] - a[0]))
        nm = NAMES[(i + 29) % len(NAMES)]
        ans = P(X, 0)
        add(cands, CH, "HARD", f"{nm} must place a marker on the horizontal axis at equal distances from {P(a[0],a[1])} and {P(b[0],b[1])}. Where should the marker go?",
            ans, [P(X + 2, 0), P(X, 1), P(X - 2, 0)], f"Equating squared distances on y=0 gives x={frac_str(X)}, i.e. {ans}.", "coord_equidistant_axis", {"xa": a[0], "ya": a[1], "xb": b[0], "yb": b[1]}, point_expr=["((xb*xb+yb*yb)-(xa*xa+ya*ya))/(2*(xb-xa))", "0"], vars_={"xa": a[0], "ya": a[1], "xb": b[0], "yb": b[1]}, audit_kind="point", rng=rng)
    # distance to line (triples denominators)
    for i, (x, y, a_, b_, c_) in enumerate([(2, -1, 6, -8, 3), (-3, 4, 3, 4, -5), (1, 5, 4, -3, 2), (5, 2, 3, 4, 11)]):
        num = abs(a_ * x + b_ * y + c_)
        den = int(math.isqrt(a_ * a_ + b_ * b_))
        v = Fraction(num, den)
        nm = NAMES[(i + 33) % len(NAMES)]
        add(cands, CH, "HARD", f"{nm} needs the shortest distance from grid point {P(x,y)} to the straight boundary {a_}x+{b_}y+{c_}=0 (with the sign of the constant shown). What is that distance?",
            frac_str(v), [frac_str(v + 1), frac_str(v - Fraction(1, 2)) if v > Fraction(1, 2) else frac_str(v + 2), frac_str(v * 2)], f"Distance=|{a_}({x})+{b_}({y})+{c_}|/√({a_}²+{b_}²)={num}/{den}={frac_str(v)}, i.e. {frac_str(v)}.", "coord_dist_line", {"x": x, "y": y, "a": a_, "b": b_, "c": c_}, expr="abs(a*x+b*y+c)/sqrt(a*a+b*b)", vars_={"x": x, "y": y, "a": a_, "b": b_, "c": c_}, rng=rng)
    # intercept triangle area
    for i, (a_, b_, c_) in enumerate([(2, 5, 20), (3, 4, 12), (1, 2, 10), (4, 3, 24)]):
        v = Fraction(c_ * c_, 2 * a_ * b_)
        nm = NAMES[(i + 37) % len(NAMES)]
        add(cands, CH, "HARD", f"The line {a_}x+{b_}y={c_} used by {nm} cuts both axes. What area (square units) does it enclose with the axes?",
            frac_str(v), [frac_str(v + 4), frac_str(v - 2) if v > 2 else frac_str(v + 6), frac_str(v * 2)], f"Intercepts are {frac_str(Fraction(c_,a_))} and {frac_str(Fraction(c_,b_))}; area=½×product={frac_str(v)}, i.e. {frac_str(v)}.", "coord_axis_triangle_area", {"a": a_, "b": b_, "c": c_}, expr="c*c/(2*a*b)", vars_={"a": a_, "b": b_, "c": c_}, rng=rng)
    # area with ratio intercepts find sum
    for i, (p, q, area) in enumerate([(3, 4, 24), (5, 3, 30), (2, 5, 20), (4, 3, 48)]):
        # ab/2=area, a=p u, b=q u => pq u^2=2area
        u2 = Fraction(2 * area, p * q)
        u = int(math.isqrt(u2.numerator))
        if u * u != u2 or u2.denominator != 1:
            continue
        ssum = (p + q) * u
        nm = NAMES[(i + 41) % len(NAMES)]
        add(cands, CH, "HARD", f"A line cutting positive intercepts a and b encloses area {area} with the axes in {nm}'s design, and a : b = {p} : {q}. Find a+b.",
            str(ssum), [str(ssum + 2), str(ssum - 2), str(ssum + 5)], f"ab/2={area} with a={p}u, b={q}u gives u={u}; a+b=({p}+{q})×{u}={ssum}, i.e. {ssum}.", "coord_intercept_ratio_sum", {"p": p, "q": q, "area": area}, expr="(p+q)*sqrt(2*area/(p*q))", vars_={"p": p, "q": q, "area": area}, rng=rng)
    # quadrilateral shoelace hard
    for i, pts in enumerate([((0, 0), (6, 0), (5, 4), (1, 3)), ((-4, 5), (0, 7), (5, -5), (-4, -2)), ((1, 1), (6, 2), (7, 7), (2, 6)), ((0, 2), (5, 0), (8, 5), (3, 8))]):
        s1 = sum(pts[k][0] * pts[(k + 1) % 4][1] for k in range(4))
        s2 = sum(pts[k][1] * pts[(k + 1) % 4][0] for k in range(4))
        area = Fraction(abs(s1 - s2), 2)
        nm = NAMES[(i + 45) % len(NAMES)]
        plist = ", ".join(P(x, y) for x, y in pts)
        add(cands, CH, "HARD", f"{nm} fences a four-corner plot with corners {plist} in order. What is the plot's area in square units?",
            frac_str(area), [frac_str(area + 3), frac_str(area - 2) if area > 2 else frac_str(area + 5), frac_str(area * 2)], f"Shoelace difference is {abs(s1-s2)}; area={abs(s1-s2)}/2={frac_str(area)}, i.e. {frac_str(area)}.", "coord_quad_area", {"x1": pts[0][0], "y1": pts[0][1], "x2": pts[1][0], "y2": pts[1][1], "x3": pts[2][0], "y3": pts[2][1], "x4": pts[3][0], "y4": pts[3][1]}, expr="abs((x1*y2+x2*y3+x3*y4+x4*y1)-(y1*x2+y2*x3+y3*x4+y4*x1))/2", vars_={"x1": pts[0][0], "y1": pts[0][1], "x2": pts[1][0], "y2": pts[1][1], "x3": pts[2][0], "y3": pts[2][1], "x4": pts[3][0], "y4": pts[3][1]}, rng=rng)
    # right angle at C find k (A(0,0) B(2t,0) C(t,k) -> k=t for right angle at C)
    for i, t in enumerate([3, 4, 5, 6, 7]):
        nm = NAMES[(i + 49) % len(NAMES)]
        add(cands, CH, "HARD", f"Points A(0,0), B({2*t},0) and C({t},k) in {nm}'s figure form a right angle at C, with k>0. Find k.",
            str(t), [str(t + 2), str(t - 1), str(2 * t)], f"Vectors from C are (−{t},−k) and ({t},−k); perpendicularity gives k²={t*t}, so k={t}, i.e. {t}.", "coord_right_angle_k", {"t": t}, expr="t", vars_={"t": t}, rng=rng)
    # circumcentre of right triangle (origin legs)
    for i, (bx, cy) in enumerate([(6, 8), (10, 24), (8, 6), (12, 16), (20, 21)]):
        nm = NAMES[(i + 53) % len(NAMES)]
        ans = P(Fraction(bx, 2), Fraction(cy, 2))
        add(cands, CH, "HARD", f"{nm} needs the centre of the circumscribed circle of the right-angled triangle with vertices (0,0), ({bx},0) and (0,{cy}). Where is that centre?",
            ans, [P(bx // 2 + 1, cy // 2), P(bx // 2, cy // 2 + 1), P(bx, cy)], f"Circumcentre is the hypotenuse midpoint {ans}, i.e. {ans}.", "coord_circumcentre_right", {"bx": bx, "cy": cy}, point_expr=["bx/2", "cy/2"], vars_={"bx": bx, "cy": cy}, audit_kind="point", rng=rng)
    # distance between parallel lines hard (normalized triples)
    for i, (a_, b_, c1, c2) in enumerate([(3, -4, 8, -5), (6, 8, 3, -7), (5, 12, 4, 17)]):
        # lines a x + b y + c1=0 and (scaled) second: use given second coeffs proportional: factor f
        f = 2
        v = Fraction(abs(c1 * f - c2), f * int(math.isqrt(a_ * a_ + b_ * b_))) if False else Fraction(abs(c1 - Fraction(c2, f)), int(math.isqrt(a_ * a_ + b_ * b_)))
        nm = NAMES[(i + 57) % len(NAMES)]
        add(cands, CH, "HARD", f"{nm} measures between the parallel boundary lines {a_}x+{b_}y+{c1}=0 and {a_*f}x+{b_*f}y+{c2}=0. What is the perpendicular distance between them?",
            frac_str(v), [frac_str(v + 1), frac_str(v - Fraction(1, 2)) if v > 1 else frac_str(v + 2), frac_str(v * 2)], f"Normalize the second line by dividing by {f}; distance=|{c1}−({frac_str(Fraction(c2,f))})|/{int(math.isqrt(a_*a_+b_*b_))}={frac_str(v)}, i.e. {frac_str(v)}.", "coord_parallel_dist", {"a": a_, "b": b_, "c1": c1, "c2": c2, "f": f}, expr="abs(c1-c2/f)/sqrt(a*a+b*b)", vars_={"a": a_, "b": b_, "c1": c1, "c2": c2, "f": f}, rng=rng)
    # line through intersection slope -> y-intercept numeric (two-step)
    for i, (a1, b1, c1, a2, b2, c2, m) in enumerate([(1, 1, 5, 2, -1, 1, 3), (1, 2, 7, 2, 1, 8, -2), (3, 1, 8, 1, -2, 2, 4)]):
        det = a1 * b2 - a2 * b1
        if det == 0:
            continue
        X = Fraction(c1 * b2 - c2 * b1, det); Y = Fraction(a1 * c2 - a2 * c1, det)
        cint = Y - m * X
        nm = NAMES[(i + 59) % len(NAMES)]
        add(cands, CH, "HARD", f"Lines {a1}x+{b1}y={c1} and {a2}x+{b2}y={c2} meet in {nm}'s plan. A new line through their meeting point has slope {m}. What is the new line's y-intercept?",
            frac_str(cint), [frac_str(cint + 2), frac_str(cint - 3), frac_str(-cint) if cint else "3"], f"The lines meet at ({frac_str(X)},{frac_str(Y)}); y-intercept={frac_str(Y)}−{m}×{frac_str(X)}={frac_str(cint)}, i.e. {frac_str(cint)}.", "coord_through_intersection", {"a1": a1, "b1": b1, "c1": c1, "a2": a2, "b2": b2, "c2": c2, "m": m}, expr="(a1*c2-a2*c1)/(a1*b2-a2*b1)-m*(c1*b2-c2*b1)/(a1*b2-a2*b1)", vars_={"a1": a1, "b1": b1, "c1": c1, "a2": a2, "b2": b2, "c2": c2, "m": m}, rng=rng)
    # k collinear hard variant (find x)
    for i, (x1, y1, x2, y2, y3) in enumerate([(2, 3, 6, 11, 15), (1, 2, 4, 6, 10), (3, -1, 7, 7, 11)]):
        m = Fraction(y2 - y1, x2 - x1)
        x3 = x1 + Fraction(y3 - y1, 1) / m
        nm = NAMES[(i + 2) % len(NAMES)]
        add(cands, CH, "HARD", f"For what x-value does the point (x, {y3}) lie on the line through {P(x1,y1)} and {P(x2,y2)} in {nm}'s chart?",
            frac_str(x3), [frac_str(x3 + 2), frac_str(x3 - 1), frac_str(x3 + 4)], f"Slope is {frac_str(m)}; solving {y3}={y1}+{frac_str(m)}(x−{x1}) gives x={frac_str(x3)}, i.e. {frac_str(x3)}.", "coord_collinear_x", {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "y3": y3}, expr="x1+(y3-y1)*(x2-x1)/(y2-y1)", vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2, "y3": y3}, rng=rng)
    # perpendicular slope point value m find (line through points perp to given) hard numeric
    for i, (x1, y1, x3, y3, gm) in enumerate([(-1, 4, 0, -2, Fraction(-2, 3)), (2, 5, 0, -1, Fraction(1, 2)), (0, 3, 0, -3, Fraction(-3, 4))]):
        # line through (x1,y1),(m,y3) perpendicular to slope gm => perp slope = -1/gm; (y3-y1)/(m-x1) = perp => m = x1+(y3-y1)/perp
        perp = -1 / gm
        mv = Fraction(x1) + Fraction(y3 - y1, 1) / perp
        nm = NAMES[(i + 6) % len(NAMES)]
        add(cands, CH, "HARD", f"Find m if the line through ({x1},{y1}) and (m,{y3}) is perpendicular to a line of slope {frac_str(gm)} in {nm}'s sketch.",
            frac_str(mv), [frac_str(mv + 2), frac_str(mv - 3), frac_str(-mv) if mv else "4"], f"Perpendicular slope is {frac_str(perp)}; solving ({y3}−{y1})/(m−{x1})={frac_str(perp)} gives m={frac_str(mv)}, i.e. {frac_str(mv)}.", "coord_perp_m", {"x1": x1, "y1": y1, "y3": y3, "gm": str(gm)}, expr="x1+(y3-y1)/(-1/gm)", vars_={"x1": x1, "y1": y1, "y3": y3, "gm": float(gm)}, rng=rng)
    return cands
