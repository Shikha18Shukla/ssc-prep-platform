"""Fill candidates for deficits: Coordinate M/H, Mensuration M/H, Statistics all, Probability M/H."""
from __future__ import annotations

import itertools
import math
import random
from fractions import Fraction

from adv_completion_common import NAMES, fmt, frac_str, pt, add

PI7 = Fraction(22, 7)


def _opts(v, unit="", offs=(2, -2, 4)):
    out = []
    for o in offs:
        nv = Fraction(v) + o
        if nv <= 0:
            continue
        s = f"{frac_str(nv) if nv.denominator != 1 else str(nv.numerator)} ({unit})".replace(" (", " ").replace(")", "") if unit else (frac_str(nv) if nv.denominator != 1 else str(nv.numerator))
        # simpler for non-unit numeric answers
        s = (frac_str(nv) if nv.denominator != 1 else str(nv.numerator)) + (f" {unit}" if unit else "")
        if s not in out:
            out.append(s)
    k = 3
    while len(out) < 3:
        nv = Fraction(v) + k
        s = frac_str(nv) if nv.denominator != 1 else str(nv.numerator)
        s = s + (f" {unit}" if unit else "")
        if s not in out:
            out.append(s)
        k += 2
    return out[:3]


def _cm_opts(v, offs=(10, -10, 20)):
    out = []
    for o in offs:
        nv = Fraction(v) + o
        if nv > 0 and (nv * 100).denominator == 1:
            s = f"{fmt(nv)} cm²" if False else f"{fmt(nv)} cm³"
            out.append(s)
    return out[:3]


def fill_candidates():
    cands = []
    rng = random.Random(97)
    # ================= COORDINATE MEDIUM =================
    ratios = [(1, 1), (1, 2), (2, 1), (2, 3), (3, 2), (1, 3), (3, 1), (3, 4)]
    for i in range(36):
        x1 = (i % 7) - 5; y1 = ((i * 2) % 9) - 4
        dx = 3 + (i % 6); dy = 2 + (i % 5)
        if i % 3 == 0:
            dy = -dy
        x2, y2 = x1 + dx, y1 + dy
        m, n = ratios[i % len(ratios)]
        px = Fraction(m * x2 + n * x1, m + n); py = Fraction(m * y2 + n * y1, m + n)
        nm = NAMES[(i + 17) % len(NAMES)]
        ans = pt(px, py)
        ts = [
            f"{nm} plants a flag on the journey from ({x1}, {y1}) to ({x2}, {y2}), splitting it internally in the ratio {m} : {n}. Where is the flag?",
            f"A checkpoint chosen by {nm} divides the segment ({x1}, {y1})–({x2}, {y2}) internally as {m} : {n}. Give the checkpoint's coordinates.",
            f"{nm} marks a point between depots at ({x1}, {y1}) and ({x2}, {y2}) in the internal ratio {m} : {n}. What coordinates should be recorded?",
        ]
        add(cands, "coordinate-geometry", "MEDIUM", ts[i % 3], ans, [pt(px + 2, py), pt(px, py - 2), pt(px - 1, py + 1)],
            f"Section formula: x=({m}×{x2}+{n}×{x1})/{m+n}, y=({m}×{y2}+{n}×{y1})/{m+n}, giving {ans}, i.e. {ans}.",
            "fill_coord_section", {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "m": m, "n": n},
            point_expr=["(m*x2+n*x1)/(m+n)", "(m*y2+n*y1)/(m+n)"], vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2, "m": m, "n": n}, audit_kind="point", rng=rng)
    for i in range(26):
        dx = 2 + (i % 8); dy = ((i * 3) % 13) - 6
        if dy == 0:
            dy = 3
        x1 = (i % 5) - 3; y1 = ((i * 2) % 7) - 3
        x2, y2 = x1 + dx, y1 + dy
        slope = Fraction(dy, dx)
        nm = NAMES[(i + 23) % len(NAMES)]
        ts = [
            f"A staircase edge surveyed by {nm} passes through ({x1}, {y1}) and ({x2}, {y2}). What is its gradient?",
            f"{nm} measures a ramp joining grid points ({x1}, {y1}) and ({x2}, {y2}). Calculate its slope.",
            f"The roof line marked by {nm} runs through ({x1}, {y1}) and ({x2}, {y2}). Find the line's gradient.",
        ]
        add(cands, "coordinate-geometry", "MEDIUM", ts[i % 3], frac_str(slope), _opts(slope, "", (Fraction(1, 2), Fraction(-1, 2), 1) if False else (1, -1, 2)),
            f"Slope=({y2}−{y1})/({x2}−{x1})={frac_str(slope)}, i.e. {frac_str(slope)}.", "fill_coord_slope",
            {"x1": x1, "y1": y1, "x2": x2, "y2": y2}, expr="(y2-y1)/(x2-x1)", vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2}, rng=rng)
    for i in range(22):
        x1 = (i % 5) - 2; y1 = (i % 4) - 1
        x2, y2 = x1 + 4 + (i % 5), y1 + (i % 3)
        x3, y3 = x1 + 1 + (i % 3), y1 - 3 - (i % 4)
        area2 = abs(x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
        area = Fraction(area2, 2)
        nm = NAMES[(i + 29) % len(NAMES)]
        ans = pt(area, area)  # placeholder replaced below
        ans_txt = fmt(area)
        add(cands, "coordinate-geometry", "MEDIUM",
            f"{nm} stretches a sail with corners ({x1}, {y1}), ({x2}, {y2}) and ({x3}, {y3}). What area (square units) does the sail cover?",
            ans_txt, _opts(area, "", (2, -2, 4)),
            f"Half the absolute shoelace sum {area2} is {ans_txt} square units, i.e. {ans_txt}.", "fill_coord_tri_area",
            {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "x3": x3, "y3": y3},
            expr="abs(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2))/2", vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2, "x3": x3, "y3": y3}, rng=rng)
    for i in range(20):
        a = ((i % 5) - 2, (i % 4) - 1)
        u, v = (i % 3) + 1, (i % 4) - 1
        s_, t_ = (i % 4), ((i * 2) % 5) - 2
        b = (a[0] + 3 * u, a[1] + 3 * v)
        c = (a[0] + 3 * s_, a[1] + 3 * t_)
        gx, gy = a[0] + u + s_, a[1] + v + t_
        nm = NAMES[(i + 31) % len(NAMES)]
        ans = pt(gx, gy)
        add(cands, "coordinate-geometry", "MEDIUM",
            f"A triangular hoarding installed by {nm} has corners ({a[0]}, {a[1]}), ({b[0]}, {b[1]}) and ({c[0]}, {c[1]}). Where is its centroid?",
            ans, [pt(gx + 2, gy), pt(gx, gy - 2), pt(gx - 1, gy + 1)],
            f"Centroid averages the vertices, giving {ans}, i.e. {ans}.", "fill_coord_centroid",
            {"x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "x3": c[0], "y3": c[1]},
            point_expr=["(x1+x2+x3)/3", "(y1+y2+y3)/3"], vars_={"x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "x3": c[0], "y3": c[1]}, audit_kind="point", rng=rng)
    for i in range(20):
        a_, b_ = 2 + (i % 5), 2 + ((i * 2) % 5)
        ask_x = i % 2 == 0
        if ask_x:
            c_ = a_ * (3 + (i % 6)); v = Fraction(c_, a_)
            text = f"The boundary line {a_}x+{b_}y={c_} on {nm_wrap(i)}'s estate plan meets the horizontal axis. At what x does it meet?"
            expl = f"y=0 gives x={c_}/{a_}={fmt(v)}, i.e. {fmt(v)}."
            expr, vars_ = "c/a", {"a": a_, "c": c_}
        else:
            c_ = b_ * (3 + (i % 6)); v = Fraction(c_, b_)
            text = f"Estate boundary {a_}x+{b_}y={c_} (marked by {nm_wrap(i)}) crosses the vertical axis. What is the crossing y-value?"
            expl = f"x=0 gives y={c_}/{b_}={fmt(v)}, i.e. {fmt(v)}."
            expr, vars_ = "c/b", {"b": b_, "c": c_}
        add(cands, "coordinate-geometry", "MEDIUM", text, fmt(v), _opts(v, "", (2, -2, 4)), expl, "fill_coord_intercept",
            {"a": a_, "b": b_, "c": c_}, expr=expr, vars_=vars_, rng=rng)

    # ================= COORDINATE HARD =================
    for i in range(24):
        a = ((i % 5) - 2, (i % 4) - 1)
        b = (a[0] + 4 + (i % 3), a[1] + (i % 3))
        c = (b[0] + 2 - (i % 3), b[1] + 3 + (i % 2))
        dx, dy = a[0] + c[0] - b[0], a[1] + c[1] - b[1]
        nm = NAMES[(i + 37) % len(NAMES)]
        ans = pt(dx, dy)
        ts = [
            f"Pegs at ({a[0]}, {a[1]}), ({b[0]}, {b[1]}) and ({c[0]}, {c[1]}) are three consecutive corners of a parallelogram staked out by {nm}. Find the fourth peg position.",
            f"{nm} has marked three successive vertices ({a[0]}, {a[1]}), ({b[0]}, {b[1]}), ({c[0]}, {c[1]}) of a parallelogram field. Where is the last vertex?",
        ]
        add(cands, "coordinate-geometry", "HARD", ts[i % 2], ans, [pt(dx + 2, dy), pt(dx, dy - 3), pt(dx - 2, dy + 2)],
            f"Fourth vertex = first + third − second = {ans}, i.e. {ans}.", "fill_coord_parallelogram",
            {"x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "x3": c[0], "y3": c[1]},
            point_expr=["x1+x3-x2", "y1+y3-y2"], vars_={"x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "x3": c[0], "y3": c[1]}, audit_kind="point", rng=rng)
    for i in range(22):
        x1 = (i % 4) - 1; y1 = (i % 3)
        x2 = x1 + 5 + (i % 4); y2 = y1 + (i % 2)
        x3 = x2 - 1; y3 = y2 + 3 + (i % 3)
        x4 = x1 + (i % 2) + 1; y4 = y1 + 2 + (i % 3)
        s1 = x1 * y2 + x2 * y3 + x3 * y4 + x4 * y1
        s2 = y1 * x2 + y2 * x3 + y3 * x4 + y4 * x1
        area = Fraction(abs(s1 - s2), 2)
        nm = NAMES[(i + 41) % len(NAMES)]
        add(cands, "coordinate-geometry", "HARD",
            f"A quadrilateral kite frame laid out by {nm} has corners ({x1}, {y1}), ({x2}, {y2}), ({x3}, {y3}) and ({x4}, {y4}) in order. Find its area in square units.",
            fmt(area), _opts(area, "", (3, -3, 6)),
            f"Shoelace: |{s1}−{s2}|/2={fmt(area)} square units, i.e. {fmt(area)}.", "fill_coord_quad_area",
            {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "x3": x3, "y3": y3, "x4": x4, "y4": y4},
            expr="abs((x1*y2+x2*y3+x3*y4+x4*y1)-(y1*x2+y2*x3+y3*x4+y4*x1))/2",
            vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2, "x3": x3, "y3": y3, "x4": x4, "y4": y4}, rng=rng)
    for i in range(20):
        x1 = (i % 4) - 1; y1 = (i % 5) - 1
        m = Fraction(1 + (i % 3), 1 + (i % 2))
        if i % 2:
            m = -m
        x3 = x1 + 2 + (i % 4)
        y3 = Fraction(y1) + m * (x3 - x1)
        nm = NAMES[(i + 43) % len(NAMES)]
        if i % 2 == 0:
            add(cands, "coordinate-geometry", "HARD",
                f"The lamp at ({x3}, k) must lie on the straight cable through ({x1}, {y1}) and ({x1+3}, {fmt(Fraction(y1)+m*3)}) marked by {nm}. Find k.",
                fmt(y3), _opts(y3, "", (2, -2, 4)),
                f"Slope={frac_str(m)}; hence k={fmt(y3)}, i.e. {fmt(y3)}.", "fill_coord_collinear_hard",
                {"x1": x1, "y1": y1, "x2": x1 + 3, "y2": str(Fraction(y1) + m * 3), "x3": x3},
                expr="y1+(float(y2)-y1)/(x2-x1)*(x3-x1)" if False else "y1+(y2-y1)/(x2-x1)*(x3-x1)",
                vars_={"x1": x1, "y1": y1, "x2": x1 + 3, "y2": float(Fraction(y1) + m * 3), "x3": x3}, rng=rng)
        else:
            y3v = y1 + 4
            xv = Fraction(x1) + Fraction(y3v - y1, 1) / m
            add(cands, "coordinate-geometry", "HARD",
                f"For what x does the point (x, {y3v}) sit on the line through ({x1}, {y1}) and ({x1+3}, {fmt(Fraction(y1)+m*3)}) surveyed by {nm}?",
                frac_str(xv), _opts(xv, "", (2, -2, 4)),
                f"Slope={frac_str(m)}; solving gives x={frac_str(xv)}, i.e. {frac_str(xv)}.", "fill_coord_collinear_hard_x",
                {"x1": x1, "y1": y1, "x2": x1 + 3, "y2": float(Fraction(y1) + m * 3), "y3": y3v},
                expr="x1+(y3-y1)*(x2-x1)/(y2-y1)", vars_={"x1": x1, "y1": y1, "x2": x1 + 3, "y2": float(Fraction(y1) + m * 3), "y3": y3v}, rng=rng)
    for i in range(18):
        xa = (i % 5) - 3; ya = 2 + (i % 4)
        xb = xa + 4 + (i % 4); yb = ya if i % 3 else ya + 2
        X = Fraction((xb * xb + yb * yb) - (xa * xa + ya * ya), 2 * (xb - xa))
        nm = NAMES[(i + 47) % len(NAMES)]
        ans = pt(X, 0)
        add(cands, "coordinate-geometry", "HARD",
            f"{nm} needs a point on the x-axis equidistant from the depots ({xa}, {ya}) and ({xb}, {yb}). State the point.",
            ans, [pt(X + 2, 0), pt(X, 2), pt(X - 2, 0)],
            f"Equating squared distances with y=0 gives x={fmt(X)}, i.e. {ans}.", "fill_coord_equidistant",
            {"xa": xa, "ya": ya, "xb": xb, "yb": yb},
            point_expr=["((xb*xb+yb*yb)-(xa*xa+ya*ya))/(2*(xb-xa))", "0"], vars_={"xa": xa, "ya": ya, "xb": xb, "yb": yb}, audit_kind="point", rng=rng)
    for i, (a_, b_) in enumerate([(3, 4), (4, 3), (6, 8), (5, 12), (8, 6), (12, 5), (9, 12)]):
        den = int(math.isqrt(a_ * a_ + b_ * b_))
        for j in range(3):
            x = (i + j) % 5 - 2; y = (i * 2 + j) % 7 - 3
            c_ = (i % 5) - 2
            if i % 2:
                a_, b_ = b_, a_
            v = Fraction(abs(a_ * x + b_ * y + c_), den)
            nm = NAMES[(i * 3 + j + 3) % len(NAMES)]
            add(cands, "coordinate-geometry", "HARD",
                f"Find the perpendicular distance from ({x}, {y}) to the line {a_}x+{b_}y+{c_}=0 in {nm}'s layout plan.",
                frac_str(v), [(frac_str(v + 1)), (frac_str(v - Fraction(1, 2)) if v > Fraction(1, 2) else frac_str(v + 2)), frac_str(v * 2)],
                f"Distance=|{a_}×{x}+{b_}×{y}+{c_}|/{den}={frac_str(v)}, i.e. {frac_str(v)}.", "fill_coord_distline",
                {"x": x, "y": y, "a": a_, "b": b_, "c": c_}, expr="abs(a*x+b*y+c)/sqrt(a*a+b*b)", vars_={"x": x, "y": y, "a": a_, "b": b_, "c": c_}, rng=rng)
    for i in range(16):
        x1 = (i % 4) - 3; y1 = (i % 3) - 1
        x2, y2 = x1 + 6 + (i % 3), y1 + 3 + (i % 3)
        m, n = [(2, 1), (3, 1), (3, 2), (4, 1)][i % 4]
        px = Fraction(m * x2 - n * x1, m - n); py = Fraction(m * y2 - n * y1, m - n)
        nm = NAMES[(i + 51) % len(NAMES)]
        ans = pt(px, py)
        add(cands, "coordinate-geometry", "HARD",
            f"Beyond the segment ({x1}, {y1})–({x2}, {y2}), {nm} marks the point dividing it externally in the ratio {m} : {n}. What are its coordinates?",
            ans, [pt(px + 3, py), pt(px, py - 3), pt(px - 2, py + 2)],
            f"External section formula gives {ans}, i.e. {ans}.", "fill_coord_external",
            {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "m": m, "n": n},
            point_expr=["(m*x2-n*x1)/(m-n)", "(m*y2-n*y1)/(m-n)"], vars_={"x1": x1, "y1": y1, "x2": x2, "y2": y2, "m": m, "n": n}, audit_kind="point", rng=rng)

    # ================= MENSURATION MEDIUM/HARD FILL =================
    for i in range(24):
        l, w, h = 8 + (i % 6), 5 + (i % 4), 3 + (i % 5)
        lsa = 2 * h * (l + w)
        nm = NAMES[(i + 7) % len(NAMES)]
        add(cands, "mensuration", "MEDIUM",
            f"{nm} pastes coloured paper around the four side faces (not top or bottom) of a cuboidal gift box {l} cm long, {w} cm wide and {h} cm high. How much paper is used?",
            f"{fmt(Fraction(lsa))} cm²", [f"{fmt(Fraction(lsa + 16))} cm²", f"{fmt(Fraction(lsa - 12))} cm²", f"{fmt(Fraction(lsa * 2))} cm²"],
            f"Lateral area=2h(l+b)=2×{h}×({l}+{w})={lsa} cm², i.e. {lsa} cm².", "fill_mens_cuboid_lsa",
            {"l": l, "w": w, "h": h}, expr="2*h*(l+w)", vars_={"l": l, "w": w, "h": h}, rng=rng)
    for i, r in enumerate([7, 14, 21, 28, 35, 42]):
        for h in [6, 9, 15]:
            tsa = 2 * PI7 * r * (r + h)
            nm = NAMES[(i * 3 + h) % len(NAMES)]
            add(cands, "mensuration", "MEDIUM",
                f"A sealed cylindrical canister handled by {nm} has radius {r} cm and height {h} cm. Using π=22/7, find its total surface area.",
                f"{fmt(tsa)} cm²", [f"{fmt(tsa + 120)} cm²", f"{fmt(tsa - 80)} cm²", f"{fmt(tsa * 2)} cm²"],
                f"Total surface=2πr(r+h)={fmt(tsa)} cm², i.e. {fmt(tsa)} cm².", "fill_mens_cyl_tsa",
                {"r": r, "h": h}, expr="2*(22/7)*r*(r+h)", vars_={"r": r, "h": h}, rng=rng)
    for i, (R, r) in enumerate([(35, 14), (42, 21), (28, 7), (49, 28), (21, 7)]):
        area = PI7 * (R * R - r * r)
        nm = NAMES[(i + 13) % len(NAMES)]
        add(cands, "mensuration", "MEDIUM",
            f"The annular face of {nm}'s washer has outer radius {R} cm and inner radius {r} cm. With π=22/7, what is the face area?",
            f"{fmt(area)} cm²", [f"{fmt(area + 100)} cm²", f"{fmt(area - 100)} cm²", f"{fmt(area * 2)} cm²"],
            f"Annulus area=π(R²−r²)={fmt(area)} cm², i.e. {fmt(area)} cm².", "fill_mens_annulus",
            {"R": R, "r": r}, expr="(22/7)*(R*R-r*r)", vars_={"R": R, "r": r}, rng=rng)
    # hard fills
    for i, (R, r, h) in enumerate([(21, 7, 12), (28, 14, 9), (35, 21, 6), (42, 14, 15), (21, 14, 18), (49, 28, 12)]):
        vol = PI7 * h * (R * R + R * r + r * r) / 3
        if (vol * 100).denominator != 1:
            continue
        nm = NAMES[(i + 17) % len(NAMES)]
        add(cands, "mensuration", "HARD",
            f"A frustum-shaped planter used by {nm} has radii {R} cm (top) and {r} cm (bottom) and height {h} cm. Using π=22/7, find its capacity.",
            f"{fmt(vol)} cm³", [f"{fmt(vol + 200)} cm³", f"{fmt(vol - 200)} cm³", f"{fmt(vol * 2)} cm³"],
            f"Frustum volume=(πh/3)(R²+Rr+r²)={fmt(vol)} cm³, i.e. {fmt(vol)} cm³.", "fill_mens_frustum_vol",
            {"R": R, "r": r, "h": h}, expr="(22/7)*h*(R*R+R*r+r*r)/3", vars_={"R": R, "r": r, "h": h}, rng=rng)
    for i, (r, h) in enumerate([(7, 15), (14, 12), (21, 10), (7, 24), (14, 21), (21, 14), (28, 9)]):
        vol = PI7 * r * r * h + Fraction(2, 3) * PI7 * r ** 3
        if (vol * 100).denominator != 1:
            continue
        nm = NAMES[(i + 19) % len(NAMES)]
        add(cands, "mensuration", "HARD",
            f"A jar formed by {nm} is a cylinder of radius {r} cm and height {h} cm topped by a hemisphere of the same radius. With π=22/7, find the jar's volume.",
            f"{fmt(vol)} cm³", [f"{fmt(vol + 250)} cm³", f"{fmt(vol - 250)} cm³", f"{fmt(vol * 2)} cm³"],
            f"Volume=cylinder+hemisphere={fmt(vol)} cm³, i.e. {fmt(vol)} cm³.", "fill_mens_capsule",
            {"r": r, "h": h}, expr="(22/7)*r*r*h+2*(22/7)*r**3/3", vars_={"r": r, "h": h}, rng=rng)
    for i, (R, r) in enumerate([(21, 7), (42, 14), (28, 7), (35, 7)]):
        cnt = (R // r) ** 3
        if R % r:
            continue
        nm = NAMES[(i + 23) % len(NAMES)]
        add(cands, "mensuration", "HARD",
            f"{nm} melts a solid sphere of radius {R} cm into small solid spheres of radius {r} cm. How many small spheres are obtained?",
            str(cnt), [str(cnt + 9), str(cnt - 8) if cnt > 8 else str(cnt + 20), str((R // r) ** 2)],
            f"Count=volume ratio=({R}/{r})³={cnt}, i.e. {cnt}.", "fill_mens_melt_spheres",
            {"R": R, "r": r}, expr="(R/r)**3", vars_={"R": R, "r": r}, rng=rng)
    for i, (r, h) in enumerate([(7, 12), (14, 10), (21, 8), (7, 20), (14, 16)]):
        tsa = 2 * PI7 * r * h + 3 * PI7 * r * r
        nm = NAMES[(i + 27) % len(NAMES)]
        add(cands, "mensuration", "HARD",
            f"A container made by {nm} is a cylinder of radius {r} cm and height {h} cm closed at the bottom and topped by a hemisphere of the same radius. Using π=22/7, find its total exposed surface area.",
            f"{fmt(tsa)} cm²", [f"{fmt(tsa + 100)} cm²", f"{fmt(tsa - 100)} cm²", f"{fmt(tsa * 2)} cm²"],
            f"Exposed area=cylinder side + hemisphere curved + base={fmt(tsa)} cm², i.e. {fmt(tsa)} cm².", "fill_mens_hemi_cyl_tsa",
            {"r": r, "h": h}, expr="2*(22/7)*r*h+3*(22/7)*r*r", vars_={"r": r, "h": h}, rng=rng)
    for i, (r, h) in enumerate([(7, 18), (14, 11), (21, 7), (35, 6), (7, 9), (14, 15)]):
        vol = PI7 * r * r * h
        nm = NAMES[(i + 31) % len(NAMES)]
        add(cands, "mensuration", "HARD",
            f"{nm}'s cylindrical silo of radius {r} cm contains {fmt(vol)} cm³ of grain (π=22/7). How deep is the grain?",
            f"{fmt(Fraction(h))} cm", [f"{fmt(Fraction(h + 3))} cm", f"{fmt(Fraction(h - 2))} cm", f"{fmt(Fraction(h * 2))} cm"],
            f"Depth=volume/(πr²)={fmt(vol)}/({fmt(PI7*r*r)})={h} cm, i.e. {h} cm.", "fill_mens_cyl_height",
            {"vol": str(vol), "r": r}, expr="vol/((22/7)*r*r)", vars_={"vol": float(vol), "r": r}, rng=rng)
    for i, (R, r, h) in enumerate([(21, 7, 12), (28, 14, 9), (35, 21, 8), (14, 7, 15), (42, 21, 6)]):
        vol = PI7 * h * (R * R - r * r)
        if (vol * 100).denominator != 1:
            continue
        nm = NAMES[(i + 35) % len(NAMES)]
        add(cands, "mensuration", "HARD",
            f"A hollow pipe section in {nm}'s plumbing has outer radius {R} cm, inner radius {r} cm and length {h} cm. With π=22/7, find the metal volume.",
            f"{fmt(vol)} cm³", [f"{fmt(vol + 200)} cm³", f"{fmt(vol - 200)} cm³", f"{fmt(vol * 2)} cm³"],
            f"Metal volume=πh(R²−r²)={fmt(vol)} cm³, i.e. {fmt(vol)} cm³.", "fill_mens_hollow_cyl",
            {"R": R, "r": r, "h": h}, expr="(22/7)*h*(R*R-r*r)", vars_={"R": R, "r": r, "h": h}, rng=rng)
    for i, (R, H) in enumerate([(14, 24), (21, 30), (28, 20), (18, 36), (24, 40)]):
        if H % 2:
            continue
        h = H // 2; r2 = Fraction(R, 2)
        vol = PI7 * h * (Fraction(R) ** 2 + Fraction(R) * r2 + r2 ** 2) / 3
        if (vol * 100).denominator != 1:
            continue
        nm = NAMES[(i + 39) % len(NAMES)]
        add(cands, "mensuration", "HARD",
            f"A cone of radius {R} cm and height {H} cm in {nm}'s demonstration model is sliced parallel to its base at half height. Using π=22/7, find the lower frustum's volume.",
            f"{fmt(vol)} cm³", [f"{fmt(vol + 150)} cm³", f"{fmt(vol - 150)} cm³", f"{fmt(vol * 2)} cm³"],
            f"Frustum radii {R} and {fmt(r2)} cm, height {h} cm; volume={fmt(vol)} cm³, i.e. {fmt(vol)} cm³.", "fill_mens_cone_cut",
            {"R": R, "h": h}, expr="(22/7)*h*(R*R+R*(R/2)+(R/2)**2)/3", vars_={"R": R, "h": h}, rng=rng)

    # ================= STATISTICS FILL =================
    srng = random.Random(97)
    # easy mean lists generated
    for i in range(34):
        n = [5, 6, 7][i % 3]
        mean_t = 16 + (i * 3) % 29
        vals = [srng.randint(mean_t - 9, mean_t + 8) for _ in range(n - 1)]
        last = n * mean_t - sum(vals)
        if last <= 0 or last > 90:
            continue
        data = vals + [last]
        nm = NAMES[(i + 11) % len(NAMES)]
        ctxs = [f"quiz scores recorded by {nm}", f"temperatures noted by {nm}", f"package weights logged by {nm}", f"lap times listed by {nm}"]
        text = f"Find the mean of {ctxs[i % 4]}: {', '.join(map(str, data))}."
        add(cands, "statistics", "EASY", text, str(mean_t), _opts(mean_t, "", (2, -2, 4)),
            f"Sum={sum(data)} over {n} values gives mean {mean_t}, i.e. {mean_t}.", "fill_stats_mean",
            {"kind": "mean", "data": data}, audit_kind="stats", rng=rng)
    for i in range(26):
        n = [5, 6, 7, 8][i % 4]
        start = 4 + (i * 2) % 15
        step = 2 + (i % 4)
        data = [start + k * step + (k % 2) for k in range(n)]
        s = sorted(data)
        med = Fraction(s[n // 2]) if n % 2 else Fraction(s[n // 2 - 1] + s[n // 2], 2)
        nm = NAMES[(i + 17) % len(NAMES)]
        add(cands, "statistics", "EASY",
            f"Determine the median of {nm}'s ordered readings {', '.join(map(str, s))}.",
            fmt(med), _opts(med, "", (2, -2, 4)),
            f"Median of the ordered list is {fmt(med)}, i.e. {fmt(med)}.", "fill_stats_median",
            {"kind": "median", "data": data}, audit_kind="stats", rng=rng)
    for i in range(22):
        mode_v = 6 + i * 2
        others = [mode_v - 3, mode_v + 4, mode_v + 9, mode_v - 1]
        data = [others[0], mode_v, others[1], mode_v, others[2], mode_v, others[3]]
        nm = NAMES[(i + 19) % len(NAMES)]
        add(cands, "statistics", "EASY",
            f"What value occurs most often in {nm}'s tally {', '.join(map(str, data))}?",
            str(mode_v), _opts(mode_v, "", (3, -3, 5)),
            f"{mode_v} appears three times, more than any other value, so mode={mode_v}, i.e. {mode_v}.", "fill_stats_mode",
            {"kind": "mode", "data": data}, audit_kind="stats", rng=rng)
    for i in range(20):
        n, mean_t = [(9, 14), (10, 17), (12, 13), (7, 21), (14, 15), (11, 19), (8, 26), (13, 16)][i % 8]
        nm = NAMES[(i + 23) % len(NAMES)]
        total = n * mean_t
        words = ["scores", "readings", "weights", "yields", "times"]
        add(cands, "statistics", "EASY",
            f"{nm} reports a mean of {mean_t} across {n} {words[i % 5]}. What is their combined total?",
            str(total), _opts(total, "", (5, -5, 10)),
            f"Total={mean_t}×{n}={total}, i.e. {total}.", "fill_stats_total",
            {"kind": "total", "n": n, "mean": mean_t}, audit_kind="stats", rng=rng)
    for i in range(18):
        data = [6 + i, 11 + i, 17 + i, 24 + i, 31 + i]
        r = max(data) - min(data)
        nm = NAMES[(i + 27) % len(NAMES)]
        add(cands, "statistics", "EASY",
            f"{nm} lists heights {', '.join(map(str, data))} cm. Find the range of these heights.",
            str(r), _opts(r, "", (2, -2, 4)),
            f"Range={max(data)}−{min(data)}={r}, i.e. {r}.", "fill_stats_range",
            {"kind": "range", "data": data}, audit_kind="stats", rng=rng)
    # medium grouped/combined/corrected sweeps
    for i in range(30):
        base = [0, 5, 10, 15, 20][i % 5]
        width = [5, 10, 10, 20][i % 4]
        classes = [(base + k * width, base + (k + 1) * width) for k in range(3)]
        freqs = [2 + ((i + k) % 5) for k in range(3)]
        marks = [Fraction(a + b, 2) for a, b in classes]
        mean = sum(m * f for m, f in zip(marks, freqs)) / sum(freqs)
        if (mean * 100).denominator != 1:
            continue
        nm = NAMES[(i + 29) % len(NAMES)]
        cl = ", ".join(f"{a}–{b}" for a, b in classes)
        add(cands, "statistics", "MEDIUM",
            f"Grouped measurements collected by {nm} fall in classes {cl} with frequencies {', '.join(map(str, freqs))}. Estimate the mean using class marks.",
            fmt(mean), _opts(mean, "", (1, -1, 3)),
            f"Class-mark weighted mean={fmt(mean)}, i.e. {fmt(mean)}.", "fill_stats_grouped_mean",
            {"kind": "grouped_mean", "classes": classes, "freqs": freqs}, audit_kind="stats", rng=rng)
    for i in range(24):
        n1, m1 = 12 + (i % 8), 40 + (i * 2) % 25
        n2, m2 = 14 + ((i * 3) % 12), m1 + 4 + (i % 9)
        mean = Fraction(n1 * m1 + n2 * m2, n1 + n2)
        if (mean * 100).denominator != 1:
            continue
        nm = NAMES[(i + 31) % len(NAMES)]
        add(cands, "statistics", "MEDIUM",
            f"Section A of {nm}'s survey has {n1} responses averaging {m1}; section B has {n2} responses averaging {m2}. Find the overall average.",
            fmt(mean), _opts(mean, "", (1, -1, 2)),
            f"Overall mean=({n1}×{m1}+{n2}×{m2})/{n1+n2}={fmt(mean)}, i.e. {fmt(mean)}.", "fill_stats_combined",
            {"kind": "combined_mean", "n1": n1, "m1": m1, "n2": n2, "m2": m2}, audit_kind="stats", rng=rng)
    for i in range(22):
        n = 14 + (i % 9); mean_t = 22 + (i % 18); wrong = mean_t + 8 + (i % 6); correct = wrong - 7 - (i % 4)
        newmean = Fraction(n * mean_t - wrong + correct, n)
        if (newmean * 100).denominator != 1:
            continue
        nm = NAMES[(i + 33) % len(NAMES)]
        add(cands, "statistics", "MEDIUM",
            f"A clerk working for {nm} entered {wrong} instead of {correct} among {n} readings averaging {mean_t}. What is the corrected average?",
            fmt(newmean), _opts(newmean, "", (1, -1, 2)),
            f"Corrected mean={fmt(newmean)}, i.e. {fmt(newmean)}.", "fill_stats_corrected",
            {"kind": "corrected_mean", "n": n, "mean": mean_t, "wrong": wrong, "correct": correct}, audit_kind="stats", rng=rng)
    for i in range(24):
        classes = [(k * 10, (k + 1) * 10) for k in range(3)]
        freqs = [3 + (i % 4), 6 + ((i * 2) % 6), 4 + (i % 5)]
        N = sum(freqs); cf = 0; med = None
        for (lo, hi), f in zip(classes, freqs):
            if cf + f >= Fraction(N, 2):
                med = Fraction(lo) + (Fraction(N, 2) - cf) / f * (hi - lo); break
            cf += f
        if med is None or (med * 100).denominator != 1:
            continue
        nm = NAMES[(i + 35) % len(NAMES)]
        add(cands, "statistics", "MEDIUM",
            f"Estimate the median for {nm}'s distribution: classes 0–10, 10–20, 20–30 with frequencies {', '.join(map(str, freqs))}.",
            fmt(med), _opts(med, "", (1, -1, 2)),
            f"Grouped median interpolation gives {fmt(med)}, i.e. {fmt(med)}.", "fill_stats_grouped_median",
            {"kind": "grouped_median", "classes": classes, "freqs": freqs}, audit_kind="stats", rng=rng)
    # hard stats fills
    for i in range(28):
        vals = [8 + (i % 4) * 2, 16 + (i % 5) * 2, 24 + (i % 3) * 4, 32 + (i % 4) * 2]
        idx = i % 4
        f0 = 3 + (i % 6)
        freqs = [3 + ((i + k) % 4) for k in range(4)]
        freqs[idx] = f0
        # store template with None at idx for audit; mean computed then check clean
        mean = Fraction(sum(v * f for v, f in zip(vals, freqs)), sum(freqs))
        if mean.denominator not in (1, 2) or mean == vals[idx]:
            continue
        template = [None if k == idx else freqs[k] for k in range(4)]
        nm = NAMES[(i + 37) % len(NAMES)]
        freqs_txt = ", ".join("f" if x is None else str(x) for x in template)
        add(cands, "statistics", "HARD",
            f"Values {', '.join(map(str, vals))} tallied by {nm} have frequencies {freqs_txt} and overall mean {fmt(mean)}. Determine f.",
            str(f0), _opts(f0, "", (2, -2, 3)),
            f"Solving the mean equation gives f={f0}, i.e. {f0}.", "fill_stats_missing_freq_mean",
            {"kind": "missing_freq_mean", "values": vals, "freqs": template, "mean": str(mean)}, audit_kind="stats", rng=rng)
    for i in range(24):
        n1 = 14 + (i % 8); m1 = 34 + (i % 14); m2 = m1 + 5 + (i % 7); n2 = 10 + (i % 12)
        combined = Fraction(n1 * m1 + n2 * m2, n1 + n2)
        if combined.denominator not in (1, 2):
            continue
        nm = NAMES[(i + 39) % len(NAMES)]
        add(cands, "statistics", "HARD",
            f"First group counted by {nm}: {n1} items averaging {m1}. Second group averages {m2}; together they average {fmt(combined)}. How many items are in the second group?",
            str(n2), _opts(n2, "", (2, -2, 4)),
            f"Solving the combined-mean equation gives {n2} items, i.e. {n2}.", "fill_stats_group_size",
            {"kind": "group_size", "n1": n1, "m1": m1, "m2": m2, "combined": str(combined)}, audit_kind="stats", rng=rng)
    for i in range(26):
        step = 1 + (i % 4); start = 8 + (i * 2) % 12
        data = [start + k * step for k in range(7)]
        sd = 2 * step
        nm = NAMES[(i + 41) % len(NAMES)]
        add(cands, "statistics", "HARD",
            f"Compute the population standard deviation of {nm}'s seven equally spaced readings: {', '.join(map(str, data))}.",
            str(sd), _opts(sd, "", (1, -1, 2)),
            f"Mean={start + 3*step}; population variance={4*step*step}; SD={sd}, i.e. {sd}.", "fill_stats_sd_ap",
            {"kind": "sd", "data": data}, audit_kind="stats", rng=rng)
    for i in range(24):
        lo = 10 * (1 + (i % 4)); f0 = 4 + (i % 6); f1 = f0 + 3 + (i % 5); f2 = 3 + ((i * 2) % 7)
        h = 10
        mode = Fraction(lo) + Fraction(f1 - f0, 2 * f1 - f0 - f2) * h
        if (mode * 100).denominator != 1 or 2 * f1 - f0 - f2 == 0:
            continue
        nm = NAMES[(i + 43) % len(NAMES)]
        add(cands, "statistics", "HARD",
            f"In {nm}'s grouped table the modal class is {lo}–{lo+h}; neighbouring frequencies are {f0} (before) and {f2} (after) with modal frequency {f1}. Estimate the mode.",
            fmt(mode), _opts(mode, "", (1, -1, 2)),
            f"Grouped mode formula gives {fmt(mode)}, i.e. {fmt(mode)}.", "fill_stats_grouped_mode_hard",
            {"kind": "grouped_mode", "lo": lo, "h": h, "f0": f0, "f1": f1, "f2": f2}, audit_kind="stats", rng=rng)
    for i in range(22):
        ntot = 20 + (i % 6); mtot = 28 + (i % 15)
        s1n, s1m = 6 + (i % 4), mtot - 3
        s2n, s2m = 5 + (i % 5), mtot + 4
        rem_n = ntot - s1n - s2n
        if rem_n <= 0:
            continue
        rem_mean = Fraction(ntot * mtot - s1n * s1m - s2n * s2m, rem_n)
        if (rem_mean * 100).denominator != 1:
            continue
        nm = NAMES[(i + 45) % len(NAMES)]
        add(cands, "statistics", "HARD",
            f"{nm} pools {ntot} observations averaging {mtot}: a first block of {s1n} averages {s1m} and a second block of {s2n} averages {s2m}. What is the mean of the rest?",
            fmt(rem_mean), _opts(rem_mean, "", (1, -1, 2)),
            f"Remaining mean={fmt(rem_mean)}, i.e. {fmt(rem_mean)}.", "fill_stats_remaining",
            {"kind": "remaining_mean", "ntot": ntot, "mtot": mtot, "secs": [[s1n, s1m], [s2n, s2m]]}, audit_kind="stats", rng=rng)

    # ================= PROBABILITY FILL =================
    def padd(diff, text, fav, total, family, params, detail):
        ans_fr = Fraction(fav, total)
        ans = frac_str(ans_fr)
        out = []
        for cand in [Fraction(ans_fr.numerator + 1, ans_fr.denominator), Fraction(ans_fr.numerator, ans_fr.denominator + 1), Fraction(ans_fr.numerator + 2, ans_fr.denominator + 3), Fraction(1, 2), Fraction(1, 3), Fraction(2, 3), Fraction(1, 4), Fraction(3, 4), Fraction(1, 6), Fraction(5, 6)]:
            if 0 < cand < 1 and cand != ans_fr and frac_str(cand) not in out:
                out.append(frac_str(cand))
            if len(out) >= 3:
                break
        add(cands, "probability", diff, text, ans, out,
            f"{detail} {fav} of {total} equally likely outcomes qualify, so the probability is {fav}/{total} = {ans}.",
            family, params, audit_kind="probability", rng=rng)

    # medium two-dice difference/product divisibility
    for j, (event, arg, desc) in enumerate([("difference", 3, "a difference of 3 between the scores"), ("difference", 4, "a difference of 4 between the scores"), ("product_div6", None, "a product divisible by 6"), ("sum_prime", None, "a prime total")]):
        pairs = [(a, b) for a in range(1, 7) for b in range(1, 7)]
        def is_p(n):
            return n in (2, 3, 5, 7, 11)
        if event == "difference":
            fav = sum(1 for a, b in pairs if abs(a - b) == arg)
        elif event == "product_div6":
            fav = sum(1 for a, b in pairs if (a * b) % 6 == 0)
        else:
            fav = sum(1 for a, b in pairs if is_p(a + b))
        nm = NAMES[(j + 7) % len(NAMES)]
        padd("MEDIUM", f"Two dice are cast by {nm}. What is the probability of obtaining {desc}?", fav, 36, "fill_prob_two_dice",
             {"kind": "two_dice", "event": event, "arg": arg}, "Counting ordered pairs gives")
    # medium conditional range
    for j, (hi, gcode, garg, ecode, earg, gdesc, edesc) in enumerate([
        (30, "even", None, "div3", None, "even", "divisible by 3"),
        (40, "divisible", 4, "even", None, "a multiple of 4", "even"),
        (24, "divisible", 3, "prime", None, "divisible by 3", "prime"),
        (36, "even", None, "div4", None, "even", "divisible by 4"),
    ]):
        def rp(x, code, arg):
            if code == "even":
                return x % 2 == 0
            if code == "divisible":
                return x % arg == 0
            if code == "div3":
                return x % 3 == 0
            if code == "div4":
                return x % 4 == 0
            if code == "prime":
                return x in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
            return False
        space = [x for x in range(1, hi + 1) if rp(x, gcode, garg)]
        fav = sum(1 for x in space if rp(x, ecode, earg))
        nm = NAMES[(j + 11) % len(NAMES)]
        padd("MEDIUM", f"An integer from 1 to {hi} is chosen by {nm} and is known to be {gdesc}. Given this, what is the probability it is {edesc}?",
             fav, len(space), "fill_prob_cond_range", {"kind": "cond_range_one", "lo": 1, "hi": hi, "given_pred": gcode, "given_arg": garg, "event_pred": ecode, "event_arg": earg},
             f"Integers satisfying the condition number {len(space)}.")
    # medium conditional card given colour
    for j, (gcode, ecode, gdesc, edesc) in enumerate([("red", "face", "red", "a face card"), ("black", "king", "black", "a king"), ("face", "king", "a face card", "a king"), ("heart", "ace", "a heart", "the ace of hearts" )]):
        if gcode == "red":
            space_n, fav = 26, 6
        elif gcode == "black":
            space_n, fav = 26, 2
        elif gcode == "face":
            space_n, fav = 12, 4
        else:
            space_n, fav = 13, 1
        nm = NAMES[(j + 13) % len(NAMES)]
        padd("MEDIUM", f"A card drawn by {nm} from a standard deck is known to be {gdesc}. What is the probability it is {edesc}?",
             fav, space_n, "fill_prob_cond_card", {"kind": "cond_card_one", "given": gcode, "event": ecode}, f"Favourable cards number {fav}.")
    # hard conditional dice at least one face
    for j, (face, target_sum) in enumerate([(4, 9), (6, 8), (3, 7), (5, 10)]):
        pairs = [(a, b) for a in range(1, 7) for b in range(1, 7) if a == face or b == face]
        fav = sum(1 for a, b in pairs if a + b == target_sum)
        nm = NAMES[(j + 17) % len(NAMES)]
        padd("HARD", f"Two dice are rolled by {nm}. Given that at least one die shows {face}, what is the probability the total is {target_sum}?",
             fav, len(pairs), "fill_prob_cond_dice_face", {"kind": "cond_two_dice", "given_event": "at_least_one", "given_arg": face, "event": "sum", "event_arg": target_sum},
             f"Pairs with at least one {face} number {len(pairs)}.")
    # hard balls draws=4
    for j, (nred, nblue) in enumerate([(7, 5), (6, 6), (8, 4), (5, 7)]):
        total_n = nred + nblue
        fav = math.comb(nred, 2) * math.comb(nblue, 2)
        nm = NAMES[(j + 21) % len(NAMES)]
        padd("HARD", f"Four balls are drawn without replacement from {nm}'s urn of {nred} red and {nblue} blue balls. What is the probability exactly two are red?",
             fav, math.comb(total_n, 4), "fill_prob_balls4", {"kind": "draws_no_rep", "counts": {"red": nred, "blue": nblue}, "draws": 4, "event": "exactly_k_target", "target": "red", "k": 2},
             f"Favourable selections number {fav}.")
    # hard cards draws=3 additional
    for j, (event, k, desc) in enumerate([("exactly_k_hearts", 2, "exactly two hearts"), ("at_least_k_red", 3, "all three cards red"), ("exactly_k_hearts", 0, "no hearts")]):
        total = math.comb(52, 3)
        if event == "exactly_k_hearts":
            fav = math.comb(13, k) * math.comb(39, 3 - k)
        else:
            fav = math.comb(26, 3)
        nm = NAMES[(j + 23) % len(NAMES)]
        padd("HARD", f"Three cards are drawn by {nm} from a full deck. What is the probability the hand contains {desc}?",
             fav, total, "fill_prob_cards3", {"kind": "cards_draw", "draws": 3, "event": event, "k": k, "suit": "hearts"} if event == "exactly_k_hearts" else {"kind": "cards_draw", "draws": 3, "event": event, "k": k},
             f"Favourable hands number {fav}.")
    # hard bayes additional
    for j, (b1, b2) in enumerate([({"red": 5, "blue": 3}, {"red": 2, "blue": 4}), ({"red": 1, "blue": 3}, {"red": 4, "blue": 2})]):
        pA = Fraction(1, 2) * Fraction(b1["red"], sum(b1.values()))
        pB = Fraction(1, 2) * Fraction(b2["red"], sum(b2.values()))
        ans = pA / (pA + pB)
        nm = NAMES[(j + 27) % len(NAMES)]
        text = f"Box P held by {nm} contains {b1['red']} red and {b1['blue']} blue discs; box Q contains {b2['red']} red and {b2['blue']} blue discs. A box is picked at random and a red disc appears. What is the probability box P was picked?"
        out = []
        for cand in [Fraction(ans.numerator + 1, ans.denominator), Fraction(ans.numerator, ans.denominator + 2), Fraction(1, 2)]:
            if 0 < cand < 1 and cand != ans and frac_str(cand) not in out:
                out.append(frac_str(cand))
        add(cands, "probability", "HARD", text, frac_str(ans), out,
            f"Bayes gives P(P and red)={frac_str(pA)} and P(Q and red)={frac_str(pB)}, so the conditional probability is {frac_str(ans)}, i.e. {frac_str(ans)}.",
            "fill_prob_bayes", {"kind": "bayes_boxes", "boxes": [b1, b2], "observed": "red", "asked": 0}, audit_kind="probability", rng=rng)
    # hard three dice sums additional
    for j, s in enumerate([8, 11, 13, 14, 15]):
        fav = sum(1 for t in itertools.product(range(1, 7), repeat=3) if sum(t) == s)
        nm = NAMES[(j + 29) % len(NAMES)]
        padd("HARD", f"{nm} rolls three dice. What is the probability the three scores total {s}?", fav, 216, "fill_prob_dice3_sum",
             {"kind": "dice_n_sum", "n": 3, "arg": s}, f"Enumeration finds {fav} triples.")
    return cands


def nm_wrap(i):
    return NAMES[i % len(NAMES)]
