"""Mensuration candidates: 2D, 3D, composites, frustum, recasting."""
from __future__ import annotations

import math
import random
from fractions import Fraction

from adv_completion_common import NAMES, F, fmt, frac_str, surd, sqrt_frac, add

CH = "mensuration"
PI = Fraction(22, 7)


def U(v, unit):
    return f"{fmt(Fraction(v))} {unit}"


def opts(v, unit, offs=(12, -12, 24)):
    out = []
    for o in offs:
        nv = Fraction(v) + o
        if nv > 0 and Fraction(v) != nv and (nv * 100).denominator == 1:
            s = f"{fmt(nv)} {unit}"
            if s not in out:
                out.append(s)
    k = 5
    while len(out) < 3:
        nv = Fraction(v) + k
        if nv > 0 and (nv * 100).denominator == 1:
            s = f"{fmt(nv)} {unit}"
            if s not in out and s != f"{fmt(Fraction(v))} {unit}":
                out.append(s)
        k += 5
    return out[:3]


def mensuration_candidates():
    cands = []
    rng = random.Random(37)

    # ---------- EASY 2D ----------
    for i, (l, w) in enumerate([(14, 9), (18, 7), (21, 5), (16, 11), (24, 8), (13, 10), (19, 6), (22, 12), (15, 13), (17, 9)]):
        nm = NAMES[(i + 2) % len(NAMES)]
        areas = l * w
        ts = [
            f"{nm}'s rectangular table-top measures {l} cm by {w} cm. What is its top area?",
            f"A rectangular garden poster held by {nm} is {l} cm long and {w} cm wide. Find the poster's area.",
        ]
        add(cands, CH, "EASY", ts[i % 2], U(areas, "cm²"), opts(areas, "cm²"), f"Area={l}×{w}={areas} cm², i.e. {U(areas,'cm²')}.", "mens_rect_area", {"l": l, "w": w}, expr="l*w", vars_={"l": l, "w": w}, rng=rng)
        per = 2 * (l + w)
        add(cands, CH, "EASY", f"{nm} runs a ribbon around a rectangular placemat {l} cm by {w} cm. How much ribbon is needed for the boundary?",
            U(per, "cm"), opts(per, "cm", (4, -4, 8)), f"Perimeter=2×({l}+{w})={per} cm, i.e. {U(per,'cm')}.", "mens_rect_perim", {"l": l, "w": w}, expr="2*(l+w)", vars_={"l": l, "w": w}, rng=rng)
    for i, s in enumerate([11, 13, 16, 19, 21, 24, 15, 23, 18, 26]):
        nm = NAMES[(i + 6) % len(NAMES)]
        add(cands, CH, "EASY", f"A square floor tile in {nm}'s hall has side {s} cm. What area does one tile cover?",
            U(s * s, "cm²"), opts(s * s, "cm²", (20, -20, 40)), f"Area={s}²={s*s} cm², i.e. {U(s*s,'cm²')}.", "mens_square_area", {"s": s}, expr="s*s", vars_={"s": s}, rng=rng)
    for i, (b, h) in enumerate([(14, 9), (18, 11), (12, 15), (20, 7), (16, 13), (22, 10)]):
        area = Fraction(b * h, 2)
        nm = NAMES[(i + 10) % len(NAMES)]
        add(cands, CH, "EASY", f"{nm} cuts a triangular pennant with base {b} cm and perpendicular height {h} cm. Find the pennant's area.",
            U(area, "cm²"), opts(area, "cm²"), f"Area=base×height/2={b}×{h}/2={fmt(area)} cm², i.e. {U(area,'cm²')}.", "mens_tri_area", {"b": b, "h": h}, expr="b*h/2", vars_={"b": b, "h": h}, rng=rng)
    for i, (a, b, h) in enumerate([(8, 14, 6), (10, 16, 5), (12, 18, 7), (9, 15, 8), (11, 19, 6)]):
        area = Fraction((a + b) * h, 2)
        nm = NAMES[(i + 14) % len(NAMES)]
        add(cands, CH, "EASY", f"A trapezium-shaped mat used by {nm} has parallel sides {a} cm and {b} cm with distance {h} cm between them. What is its area?",
            U(area, "cm²"), opts(area, "cm²"), f"Area=½×({a}+{b})×{h}={fmt(area)} cm², i.e. {U(area,'cm²')}.", "mens_trap_area", {"a": a, "b": b, "h": h}, expr="(a+b)*h/2", vars_={"a": a, "b": b, "h": h}, rng=rng)
    for i, r in enumerate([7, 14, 21, 28, 35]):
        nm = NAMES[(i + 18) % len(NAMES)]
        circ = 2 * PI * r
        add(cands, CH, "EASY", f"{nm} wraps string once around a circular drum of radius {r} cm. Using π=22/7, how long is the string?",
            U(circ, "cm"), opts(circ, "cm", (6, -6, 12)), f"Circumference=2πr=2×22/7×{r}={fmt(circ)} cm, i.e. {U(circ,'cm')}.", "mens_circle_circ", {"r": r}, expr="2*(22/7)*r", vars_={"r": r}, rng=rng)
        area = PI * r * r
        add(cands, CH, "EASY", f"A circular plate in {nm}'s kitchen has radius {r} cm. Using π=22/7, find its face area.",
            U(area, "cm²"), opts(area, "cm²", (30, -30, 60)), f"Area=πr²=22/7×{r}²={fmt(area)} cm², i.e. {U(area,'cm²')}.", "mens_circle_area", {"r": r}, expr="(22/7)*r*r", vars_={"r": r}, rng=rng)
        semi = area / 2
        add(cands, CH, "EASY", f"{nm} cuts a semicircular doily of radius {r} cm. With π=22/7, what is the doily's area?",
            U(semi, "cm²"), opts(semi, "cm²", (20, -20, 40)), f"Semicircle area=πr²/2={fmt(area)}/2={fmt(semi)} cm², i.e. {U(semi,'cm²')}.", "mens_semicircle_area", {"r": r}, expr="(22/7)*r*r/2", vars_={"r": r}, rng=rng)
    for i, (b, h) in enumerate([(15, 8), (18, 10), (21, 6), (14, 12), (24, 9)]):
        area = b * h
        nm = NAMES[(i + 22) % len(NAMES)]
        add(cands, CH, "EASY", f"A parallelogram banner stretched by {nm} has base {b} cm and vertical altitude {h} cm. What is its area?",
            U(area, "cm²"), opts(area, "cm²"), f"Area=base×altitude={b}×{h}={area} cm², i.e. {U(area,'cm²')}.", "mens_para_area", {"b": b, "h": h}, expr="b*h", vars_={"b": b, "h": h}, rng=rng)
    for i, (d1, d2) in enumerate([(10, 24), (6, 8), (12, 16), (14, 48), (9, 40)]):
        area = Fraction(d1 * d2, 2)
        nm = NAMES[(i + 26) % len(NAMES)]
        add(cands, CH, "EASY", f"{nm}'s rhombus-shaped kite has diagonals {d1} cm and {d2} cm. Find the kite's area.",
            U(area, "cm²"), opts(area, "cm²"), f"Area=½×d1×d2=½×{d1}×{d2}={fmt(area)} cm², i.e. {U(area,'cm²')}.", "mens_rhombus_area", {"d1": d1, "d2": d2}, expr="d1*d2/2", vars_={"d1": d1, "d2": d2}, rng=rng)
    for i, s in enumerate([6, 8, 10, 12, 15, 18]):
        nm = NAMES[(i + 30) % len(NAMES)]
        coeff = Fraction(s * s, 4)
        ans = surd(coeff, 3, "cm²")
        add(cands, CH, "EASY", f"An equilateral triangular sticker used by {nm} has side {s} cm. What is its area?",
            ans, [surd(coeff + 2, 3, "cm²"), surd(coeff, 2, "cm²"), f"{s*s} cm²"], f"Area=(√3/4)×{s}²={ans}, i.e. {ans}.", "mens_equil_area", {"s": s}, expr="sqrt(3)/4*s*s", vars_={"s": s}, rng=rng)
    # ---------- EASY 3D ----------
    for i, a in enumerate([4, 5, 6, 7, 8, 9, 11, 12]):
        nm = NAMES[(i + 34) % len(NAMES)]
        add(cands, CH, "EASY", f"{nm}'s wooden cube block has edge {a} cm. What volume does the block occupy?",
            U(a**3, "cm³"), opts(a**3, "cm³", (20, -20, 40)), f"Volume={a}³={a**3} cm³, i.e. {U(a**3,'cm³')}.", "mens_cube_vol", {"a": a}, expr="a**3", vars_={"a": a}, rng=rng)
        add(cands, CH, "EASY", f"A cubical gift box painted by {nm} has edge {a} cm. Find its total surface area.",
            U(6 * a * a, "cm²"), opts(6 * a * a, "cm²", (24, -24, 48)), f"Total surface=6×{a}²={6*a*a} cm², i.e. {U(6*a*a,'cm²')}.", "mens_cube_surf", {"a": a}, expr="6*a*a", vars_={"a": a}, rng=rng)
    for i, (l, w, h) in enumerate([(8, 5, 3), (12, 6, 4), (10, 7, 5), (9, 4, 6), (14, 5, 4)]):
        nm = NAMES[(i + 38) % len(NAMES)]
        vol = l * w * h
        add(cands, CH, "EASY", f"{nm}'s storage crate measures {l} cm × {w} cm × {h} cm. How much space is inside the crate?",
            U(vol, "cm³"), opts(vol, "cm³", (24, -24, 48)), f"Volume={l}×{w}×{h}={vol} cm³, i.e. {U(vol,'cm³')}.", "mens_cuboid_vol", {"l": l, "w": w, "h": h}, expr="l*w*h", vars_={"l": l, "w": w, "h": h}, rng=rng)
        surf = 2 * (l * w + w * h + h * l)
        add(cands, CH, "EASY", f"A closed cuboid tin held by {nm} is {l} cm long, {w} cm wide and {h} cm high. Find its total surface area.",
            U(surf, "cm²"), opts(surf, "cm²", (20, -20, 40)), f"Surface=2({l}×{w}+{w}×{h}+{h}×{l})={surf} cm², i.e. {U(surf,'cm²')}.", "mens_cuboid_surf", {"l": l, "w": w, "h": h}, expr="2*(l*w+w*h+h*l)", vars_={"l": l, "w": w, "h": h}, rng=rng)
    for i, (r, h) in enumerate([(7, 10), (7, 5), (14, 8), (21, 6), (7, 14), (14, 12)]):
        nm = NAMES[(i + 42) % len(NAMES)]
        vol = PI * r * r * h
        add(cands, CH, "EASY", f"A cylindrical water jar used by {nm} has radius {r} cm and height {h} cm. Using π=22/7, find its capacity.",
            U(vol, "cm³"), opts(vol, "cm³", (100, -100, 200)), f"Volume=πr²h=22/7×{r}²×{h}={fmt(vol)} cm³, i.e. {U(vol,'cm³')}.", "mens_cyl_vol", {"r": r, "h": h}, expr="(22/7)*r*r*h", vars_={"r": r, "h": h}, rng=rng)
        csa = 2 * PI * r * h
        add(cands, CH, "EASY", f"{nm} wraps a label around the curved side of a cylinder of radius {r} cm and height {h} cm. With π=22/7, what area does the label cover?",
            U(csa, "cm²"), opts(csa, "cm²", (40, -40, 80)), f"Curved area=2πrh=2×22/7×{r}×{h}={fmt(csa)} cm², i.e. {U(csa,'cm²')}.", "mens_cyl_csa", {"r": r, "h": h}, expr="2*(22/7)*r*h", vars_={"r": r, "h": h}, rng=rng)
    for i, (r, h) in enumerate([(6, 8), (7, 24), (5, 12), (9, 12), (8, 15)]):
        slant = int(math.isqrt(r * r + h * h))
        if slant * slant != r * r + h * h:
            continue
        nm = NAMES[(i + 46) % len(NAMES)]
        add(cands, CH, "EASY", f"A conical party hat made by {nm} has base radius {r} cm and vertical height {h} cm. How long is the sloping edge from tip to rim?",
            U(slant, "cm"), opts(slant, "cm", (3, -3, 6)), f"Slant=√({r}²+{h}²)={slant} cm, i.e. {U(slant,'cm')}.", "mens_cone_slant", {"r": r, "h": h}, expr="sqrt(r*r+h*h)", vars_={"r": r, "h": h}, rng=rng)
        if r % 7 == 0 or True:
            vol = PI * r * r * h / 3
            if (vol * 100).denominator == 1:
                add(cands, CH, "EASY", f"{nm}'s conical cup has radius {r} cm and height {h} cm. Using π=22/7, what volume can it hold?",
                    U(vol, "cm³"), opts(vol, "cm³", (20, -20, 40)), f"Volume=⅓πr²h={fmt(vol)} cm³, i.e. {U(vol,'cm³')}.", "mens_cone_vol", {"r": r, "h": h}, expr="(22/7)*r*r*h/3", vars_={"r": r, "h": h}, rng=rng)
    for i, r in enumerate([7, 14, 21]):
        nm = NAMES[(i + 50) % len(NAMES)]
        surf = 4 * PI * r * r
        add(cands, CH, "EASY", f"A spherical ball painted by {nm} has radius {r} cm. With π=22/7, find the painted surface area.",
            U(surf, "cm²"), opts(surf, "cm²", (80, -80, 160)), f"Surface=4πr²=4×22/7×{r}²={fmt(surf)} cm², i.e. {U(surf,'cm²')}.", "mens_sphere_surf", {"r": r}, expr="4*(22/7)*r*r", vars_={"r": r}, rng=rng)
        tsa = 3 * PI * r * r
        add(cands, CH, "EASY", f"{nm} has a solid hemisphere of radius {r} cm. Using π=22/7, what is its total surface area including the flat face?",
            U(tsa, "cm²"), opts(tsa, "cm²", (60, -60, 120)), f"Total surface=3πr²={fmt(tsa)} cm², i.e. {U(tsa,'cm²')}.", "mens_hemi_tsa", {"r": r}, expr="3*(22/7)*r*r", vars_={"r": r}, rng=rng)
    # sphere volume r=21 (clean) variants
    for i, r in enumerate([21, 42]):
        nm = NAMES[(i + 54) % len(NAMES)]
        vol = Fraction(4, 3) * PI * r ** 3
        add(cands, CH, "EASY", f"A spherical storage tank inspected by {nm} has radius {r} cm. With π=22/7, find its volume.",
            U(vol, "cm³"), opts(vol, "cm³", (400, -400, 800)), f"Volume=4πr³/3={fmt(vol)} cm³, i.e. {U(vol,'cm³')}.", "mens_sphere_vol", {"r": r}, expr="4*(22/7)*r**3/3", vars_={"r": r}, rng=rng)

    # ---------- MEDIUM ----------
    # annulus
    for i, (R, r) in enumerate([(21, 14), (28, 21), (14, 7), (35, 21), (42, 28)]):
        area = PI * (R * R - r * r)
        nm = NAMES[(i + 3) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"A ring-shaped running track measured by {nm} has outer radius {R} m and inner radius {r} m. Using π=22/7, find the track surface area.",
            U(area, "m²"), opts(area, "m²", (40, -40, 80)), f"Ring area=π(R²−r²)=22/7×({R}²−{r}²)={fmt(area)} m², i.e. {U(area,'m²')}.", "mens_annulus", {"R": R, "r": r}, expr="(22/7)*(R*R-r*r)", vars_={"R": R, "r": r}, rng=rng)
    # hexagon area
    for i, s in enumerate([4, 6, 8, 10, 12, 14]):
        nm = NAMES[(i + 7) % len(NAMES)]
        coeff = Fraction(3 * s * s, 2)
        ans = surd(coeff, 3, "cm²")
        add(cands, CH, "MEDIUM", f"A regular hexagonal tile used by {nm} has side {s} cm. What is the tile's area?",
            ans, [surd(coeff + 4, 3, "cm²"), surd(coeff, 2, "cm²"), f"{6*s*s} cm²"], f"Hexagon area=(3√3/2)s²={ans}, i.e. {ans}.", "mens_hex_area", {"s": s}, expr="3*sqrt(3)/2*s*s", vars_={"s": s}, rng=rng)
    # cylinder TSA, cone CSA
    for i, (r, h) in enumerate([(7, 12), (14, 9), (21, 5), (7, 18)]):
        nm = NAMES[(i + 11) % len(NAMES)]
        tsa = 2 * PI * r * (r + h)
        add(cands, CH, "MEDIUM", f"A closed cylindrical drum painted by {nm} has radius {r} cm and height {h} cm. With π=22/7, find the total painted area.",
            U(tsa, "cm²"), opts(tsa, "cm²", (60, -60, 120)), f"Total surface=2πr(r+h)={fmt(tsa)} cm², i.e. {U(tsa,'cm²')}.", "mens_cyl_tsa", {"r": r, "h": h}, expr="2*(22/7)*r*(r+h)", vars_={"r": r, "h": h}, rng=rng)
    for i, (r, h, l_) in enumerate([(7, 24, 25), (14, 48, 50), (21, 20, 29), (7, 60, 61)]):
        if r * r + h * h != l_ * l_:
            continue
        nm = NAMES[(i + 15) % len(NAMES)]
        csa = PI * r * l_
        add(cands, CH, "MEDIUM", f"A conical tent made by {nm} has base radius {r} cm and slant height {l_} cm. Using π=22/7, find the canvas area on its curved surface.",
            U(csa, "cm²"), opts(csa, "cm²", (40, -40, 80)), f"Curved area=πrl=22/7×{r}×{l_}={fmt(csa)} cm², i.e. {U(csa,'cm²')}.", "mens_cone_csa", {"r": r, "l": l_}, expr="(22/7)*r*l", vars_={"r": r, "l": l_}, rng=rng)
    # composite: rectangle + two semicircles on ends (stadium-ish) area: rect l x w, semicircles radius w/2 at ends
    for i, (l, w) in enumerate([(14, 14), (21, 7), (14, 21), (28, 14)]):
        # diameter = w? Let semicircles radius = w/2 attached to short ends (width w vertical). Area = l*w + pi*(w/2)^2
        rr = Fraction(w, 2)
        area = Fraction(l * w) + PI * rr * rr
        if (area * 100).denominator != 1:
            continue
        nm = NAMES[(i + 19) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"{nm}'s running-lane figure is a {l} cm by {w} cm rectangle with a semicircle of diameter {w} cm attached to each short end. Using π=22/7, find the figure's total area.",
            U(area, "cm²"), opts(area, "cm²", (30, -30, 60)), f"Area=rectangle + one full circle of radius {fmt(rr)} cm = {fmt(area)} cm², i.e. {U(area,'cm²')}.", "mens_comp_rect_semi", {"l": l, "w": w}, expr="l*w+(22/7)*(w/2)*(w/2)", vars_={"l": l, "w": w}, rng=rng)
    # composite: square + equilateral triangle on side
    for i, s in enumerate([8, 10, 12, 14, 16]):
        nm = NAMES[(i + 23) % len(NAMES)]
        # area = s^2 + sqrt3/4 s^2 -> surd mixed: write as (a + b sqrt3) form simplify: coeff of sqrt3 from sqrt_frac(3/4 s^2)
        coeff_tri = Fraction(s * s, 4)
        ans = f"{s*s}+{fmt(coeff_tri)}√3 cm²" if coeff_tri.denominator == 1 else f"{s*s}+{frac_str(coeff_tri)}√3 cm²"
        add(cands, CH, "MEDIUM", f"{nm} joins an equilateral triangle of side {s} cm to one side of a square of the same side. What is the combined figure's area?",
            ans, [U(s * s * 2, "cm²"), U(s * s, "cm²"), ans.replace("+", "−") if "+" in ans else U(s*s+10, "cm²")], f"Square area {s*s} cm² plus triangle (√3/4)s² gives {ans}, i.e. {ans}.", "mens_comp_square_tri", {"s": s}, expr="s*s+sqrt(3)/4*s*s", vars_={"s": s}, rng=rng)
    # frustum volume
    for i, (R, r, h) in enumerate([(14, 7, 9), (21, 14, 6), (28, 14, 12), (21, 7, 15), (14, 7, 21)]):
        vol = PI * h * (R * R + R * r + r * r) / 3
        if (vol * 100).denominator != 1:
            continue
        nm = NAMES[(i + 27) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"A bucket shaped as a frustum held by {nm} has top radius {R} cm, bottom radius {r} cm and height {h} cm. With π=22/7, find its capacity.",
            U(vol, "cm³"), opts(vol, "cm³", (120, -120, 240)), f"Frustum volume=(πh/3)(R²+Rr+r²)={fmt(vol)} cm³, i.e. {U(vol,'cm³')}.", "mens_frustum_vol", {"R": R, "r": r, "h": h}, expr="(22/7)*h*(R*R+R*r+r*r)/3", vars_={"R": R, "r": r, "h": h}, rng=rng)
    # melting cube -> small cubes count
    for i, (big, small) in enumerate([(12, 3), (12, 4), (15, 5), (18, 6), (20, 4), (16, 4)]):
        cnt = (big // small) ** 3
        if big % small:
            continue
        nm = NAMES[(i + 31) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"{nm} melts a cubical block of edge {big} cm and recasts it into small cubes of edge {small} cm. How many small cubes are formed?",
            str(cnt), [str(cnt + 6), str(cnt - 8) if cnt > 8 else str(cnt + 12), str((big // small) ** 2)], f"Count=volume ratio=({big}/{small})³={cnt}, i.e. {cnt}.", "mens_melting_cubes", {"big": big, "small": small}, expr="(big/small)**3", vars_={"big": big, "small": small}, rng=rng)
    # wire bending rectangle -> square / circle
    for i, (l, w) in enumerate([(18, 12), (22, 14), (26, 10), (20, 16)]):
        side = (l + w) // 2
        nm = NAMES[(i + 35) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"{nm} bends a wire that framed a {l} cm by {w} cm rectangle into a square without cutting it. What is the square's side?",
            U(side, "cm"), opts(side, "cm", (3, -3, 6)), f"Wire length stays {2*(l+w)} cm; square side={2*(l+w)}/4={side} cm, i.e. {U(side,'cm')}.", "mens_wire_square", {"l": l, "w": w}, expr="(l+w)/2", vars_={"l": l, "w": w}, rng=rng)
    # cost of painting (rect floor area * rate Rs per m2) use metres
    for i, (l, w, rate) in enumerate([(12, 9, 40), (15, 8, 50), (10, 6, 75), (18, 7, 60)]):
        cost = l * w * rate
        nm = NAMES[(i + 39) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"{nm} gets a rectangular floor {l} m by {w} m polished at Rs {rate} per square metre. What is the total polishing cost?",
            f"Rs {fmt(Fraction(cost))}", [f"Rs {fmt(Fraction(cost+200))}", f"Rs {fmt(Fraction(cost-200))}", f"Rs {fmt(Fraction(cost*2))}"], f"Area={l}×{w}={l*w} m²; cost={l*w}×{rate}=Rs {fmt(Fraction(cost))}, i.e. Rs {fmt(Fraction(cost))}.", "mens_cost_area", {"l": l, "w": w, "rate": rate}, expr="l*w*rate", vars_={"l": l, "w": w, "rate": rate}, rng=rng)
    # hollow cylinder volume
    for i, (R, r, h) in enumerate([(14, 7, 10), (21, 14, 8), (28, 21, 6), (35, 28, 5)]):
        vol = PI * h * (R * R - r * r)
        if (vol * 100).denominator != 1:
            continue
        nm = NAMES[(i + 43) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"A hollow cylindrical pipe used by {nm} has outer radius {R} cm, inner radius {r} cm and length {h} cm. With π=22/7, find the metal volume.",
            U(vol, "cm³"), opts(vol, "cm³", (120, -120, 240)), f"Metal volume=πh(R²−r²)={fmt(vol)} cm³, i.e. {U(vol,'cm³')}.", "mens_hollow_cyl_vol", {"R": R, "r": r, "h": h}, expr="(22/7)*h*(R*R-r*r)", vars_={"R": R, "r": r, "h": h}, rng=rng)
    # cone volume from slant (h from triple) medium
    for i, (r, h, l_) in enumerate([(7, 24, 25), (21, 20, 29), (14, 48, 50)]):
        vol = PI * r * r * h / 3
        nm = NAMES[(i + 47) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"{nm} fills a conical funnel of radius {r} cm and slant height {l_} cm. Its vertical height is {h} cm. Using π=22/7, find the funnel's capacity.",
            U(vol, "cm³"), opts(vol, "cm³", (80, -80, 160)), f"Volume=⅓πr²h={fmt(vol)} cm³, i.e. {U(vol,'cm³')}.", "mens_cone_vol_med", {"r": r, "h": h}, expr="(22/7)*r*r*h/3", vars_={"r": r, "h": h}, rng=rng)
    # hemisphere volume clean radii multiples of 21? vol=2/3 pi r^3: r=21 -> 2/3*22/7*9261=179... compute in code check clean*100
    for i, r in enumerate([21, 42]):
        vol = Fraction(2, 3) * PI * r ** 3
        if (vol * 100).denominator != 1:
            continue
        nm = NAMES[(i + 51) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"A solid hemispherical dome built by {nm} has radius {r} cm. With π=22/7, what is its volume?",
            U(vol, "cm³"), opts(vol, "cm³", (300, -300, 600)), f"Hemisphere volume=⅔πr³={fmt(vol)} cm³, i.e. {U(vol,'cm³')}.", "mens_hemi_vol", {"r": r}, expr="2*(22/7)*r**3/3", vars_={"r": r}, rng=rng)
    # path area around rectangular plot (path width outside)
    for i, (l, w, pw) in enumerate([(20, 14, 2), (24, 16, 3), (18, 12, 2), (30, 20, 4)]):
        area = (l + 2 * pw) * (w + 2 * pw) - l * w
        nm = NAMES[(i + 55) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"A path of width {pw} m runs all around {nm}'s rectangular plot of {l} m by {w} m, outside the plot. What area does the path cover?",
            U(area, "m²"), opts(area, "m²", (16, -16, 32)), f"Outer area=({l+2*pw})×({w+2*pw}); subtract plot {l*w} to get {area} m², i.e. {U(area,'m²')}.", "mens_path_area", {"l": l, "w": pw * 2 * 0 + w, "pw": pw} if False else {"l": l, "w": w, "pw": pw}, expr="(l+2*pw)*(w+2*pw)-l*w", vars_={"l": l, "w": w, "pw": pw}, rng=rng)
    # tiles count
    for i, (l, w, tl, tw) in enumerate([(12, 9, 3, 3), (15, 10, 5, 2), (18, 12, 6, 4), (20, 15, 5, 3)]):
        cnt = (l * w) // (tl * tw)
        nm = NAMES[(i + 59) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"{nm} tiles a {l} m by {w} m floor with tiles of size {tl} m by {tw} m, cutting none. How many tiles are needed?",
            str(cnt), [str(cnt + 4), str(cnt - 5) if cnt > 5 else str(cnt + 8), str(cnt + 10)], f"Count=floor area/tile area={l*w}/{tl*tw}={cnt}, i.e. {cnt}.", "mens_tiles_count", {"l": l, "w": w, "tl": tl, "tw": tw}, expr="(l*w)/(tl*tw)", vars_={"l": l, "w": w, "tl": tl, "tw": tw}, rng=rng)

    # ---------- HARD ----------
    # joined solids TSA: cube with cylinder on top? Use cone on cylinder same radius: TSA = cyl CSA + cone CSA + base circle
    for i, (r, hc, hs) in enumerate([(7, 10, 24), (14, 8, 48), (7, 14, 60)]):
        # slant hs check: r^2+hs_height^2 = slant^2 -> here hs is slant, height = sqrt(hs^2-r^2)
        hh2 = hs * hs - r * r
        hh = int(math.isqrt(hh2))
        if hh * hh != hh2:
            continue
        tsa = 2 * PI * r * hc + PI * r * hs + PI * r * r
        nm = NAMES[(i + 4) % len(NAMES)]
        add(cands, CH, "HARD", f"A toy made by {nm} joins a closed-top cone (radius {r} cm, slant height {hs} cm) onto a cylinder of the same radius and height {hc} cm, with a flat base. Using π=22/7, find the toy's total exposed surface area.",
            U(tsa, "cm²"), opts(tsa, "cm²", (80, -80, 160)), f"Exposed area=cylinder side + cone side + base circle={fmt(tsa)} cm², i.e. {U(tsa,'cm²')}.", "mens_joined_cone_cyl_tsa", {"r": r, "hc": hc, "hs": hs}, expr="2*(22/7)*r*hc+(22/7)*r*hs+(22/7)*r*r", vars_={"r": r, "hc": hc, "hs": hs}, rng=rng)
    # frustum CSA
    for i, (R, r, l_) in enumerate([(21, 14, 10), (28, 21, 15), (14, 7, 20)]):
        csa = PI * (R + r) * l_
        nm = NAMES[(i + 8) % len(NAMES)]
        add(cands, CH, "HARD", f"The curved sheet of {nm}'s frustum bucket has radii {R} cm and {r} cm with slant height {l_} cm. With π=22/7, find the sheet area.",
            U(csa, "cm²"), opts(csa, "cm²", (60, -60, 120)), f"Frustum curved area=π(R+r)l={fmt(csa)} cm², i.e. {U(csa,'cm²')}.", "mens_frustum_csa", {"R": R, "r": r, "l": l_}, expr="(22/7)*(R+r)*l", vars_={"R": R, "r": r, "l": l_}, rng=rng)
    # melting cylinder to cone count / equal volume height
    # Cylinder r=7 h=... melted into cone r=7 -> cone height = 3*h_cyl (same radius) choose h=8 ->24 etc
    for i, (r, hc) in enumerate([(7, 8), (14, 6), (7, 12), (21, 5)]):
        hcone = 3 * hc
        nm = NAMES[(i + 12) % len(NAMES)]
        add(cands, CH, "HARD", f"{nm} melts a solid cylinder of radius {r} cm and height {hc} cm into a cone of the same radius {r} cm. How tall is the cone?",
            U(hcone, "cm"), opts(hcone, "cm", (4, -4, 8)), f"Equal volumes with equal radii give cone height=3×{hc}={hcone} cm, i.e. {U(hcone,'cm')}.", "mens_melt_cyl_cone", {"hc": hc}, expr="3*hc", vars_={"hc": hc}, rng=rng)
    # percent change volume when radius +10% etc exact fraction: choose +20% radius, height same -> factor 1.44
    for i, (pct, base_vol) in enumerate([(20, 1000), (10, 2000), (50, 800)]):
        f_ = Fraction(100 + pct, 100)
        newv = Fraction(base_vol) * f_ * f_
        nm = NAMES[(i + 16) % len(NAMES)]
        add(cands, CH, "HARD", f"A cylindrical tank modelled by {nm} initially holds {base_vol} cm³. Its radius is increased by {pct}% with height unchanged. What is the new capacity?",
            U(newv, "cm³"), opts(newv, "cm³", (100, -100, 200)), f"Volume scales by ({fmt(f_)})²={fmt(f_*f_)}; new volume={fmt(newv)} cm³, i.e. {U(newv,'cm³')}.", "mens_pct_change_vol", {"bv": base_vol, "f": str(f_)}, expr="bv*f*f", vars_={"bv": base_vol, "f": float(f_)}, rng=rng)
    # hollow sphere volume (R=21,r=?? clean: vol=4/3 pi (R^3-r^3) choose R=21,r=14: diff 9261-2744=6517 *88/21 messy? check *100 in code)
    for i, (R, r) in enumerate([(21, 14), (42, 21), (21, 7)]):
        vol = Fraction(4, 3) * PI * (R**3 - r**3)
        if (vol * 100).denominator != 1:
            continue
        # require .? denominator 3*7... *100 may still be fractional .333 -> skip check above handles? (vol*100).denominator==1 ensures 2dp
        nm = NAMES[(i + 20) % len(NAMES)]
        add(cands, CH, "HARD", f"A hollow spherical shell made by {nm} has outer radius {R} cm and inner radius {r} cm. With π=22/7, find the shell material volume.",
            U(vol, "cm³"), opts(vol, "cm³", (400, -400, 800)), f"Shell volume=4π(R³−r³)/3={fmt(vol)} cm³, i.e. {U(vol,'cm³')}.", "mens_hollow_sphere", {"R": R, "r": r}, expr="4*(22/7)*(R**3-r**3)/3", vars_={"R": R, "r": r}, rng=rng)
    # sphere radius from surface area (reverse): SA=4pi r^2 given, r multiple7
    for i, r in enumerate([7, 14, 21, 28]):
        sa = 4 * PI * r * r
        nm = NAMES[(i + 24) % len(NAMES)]
        add(cands, CH, "HARD", f"{nm} measures a spherical ornament's surface as {fmt(sa)} cm² (using π=22/7). What is its radius?",
            U(r, "cm"), opts(r, "cm", (3, -2, 6)), f"r=√(SA/(4π))=√({fmt(sa)}/(88/7))={r} cm, i.e. {U(r,'cm')}.", "mens_sphere_radius_from_sa", {"sa": str(sa)}, expr="sqrt(sa/(4*(22/7)))", vars_={"sa": float(sa)}, rng=rng)
    # cylinder height from volume reverse
    for i, (r, h) in enumerate([(7, 15), (14, 9), (21, 8), (7, 22)]):
        vol = PI * r * r * h
        nm = NAMES[(i + 28) % len(NAMES)]
        add(cands, CH, "HARD", f"A cylindrical drum in {nm}'s store has radius {r} cm and holds {fmt(vol)} cm³. Using π=22/7, how tall is the drum?",
            U(h, "cm"), opts(h, "cm", (3, -3, 6)), f"Height=volume/(πr²)={fmt(vol)}/{(PI*r*r)}={h} cm, i.e. {U(h,'cm')}.", "mens_cyl_height_from_vol", {"vol": str(vol), "r": r}, expr="vol/((22/7)*r*r)", vars_={"vol": float(vol), "r": r}, rng=rng)
    # composite solid volume: cylinder + hemisphere same radius (capsule-ish hemisphere on top)
    for i, (r, h) in enumerate([(21, 14), (7, 21), (14, 21)]):
        vol = PI * r * r * h + Fraction(2, 3) * PI * r ** 3
        if (vol * 100).denominator != 1:
            continue
        nm = NAMES[(i + 32) % len(NAMES)]
        add(cands, CH, "HARD", f"A capsule-shaped tank built by {nm} is a cylinder of radius {r} cm and height {h} cm capped by a hemisphere of the same radius. With π=22/7, find the tank volume.",
            U(vol, "cm³"), opts(vol, "cm³", (300, -300, 600)), f"Volume=cylinder+hemisphere={fmt(vol)} cm³, i.e. {U(vol,'cm³')}.", "mens_capsule_vol", {"r": r, "h": h}, expr="(22/7)*r*r*h+2*(22/7)*r**3/3", vars_={"r": r, "h": h}, rng=rng)
    # ratio surface:volume for sphere r=21: SA/V = 3/r = 1/7 per cm -> ask as fraction? Use numeric question: For sphere radius r, SA = ? find r given SA:V ratio k =3/r -> r=3/k choose k...
    for i, (r, ratio) in enumerate([(21, Fraction(1, 7)), (14, Fraction(3, 14)), (7, Fraction(3, 7))]):
        nm = NAMES[(i + 36) % len(NAMES)]
        add(cands, CH, "HARD", f"For {nm}'s spherical balloon, surface area divided by volume equals {frac_str(ratio)} per cm. What is the balloon's radius?",
            U(r, "cm"), opts(r, "cm", (3, -2, 6)), f"For a sphere SA/V=3/r, so r=3/({frac_str(ratio)})={r} cm, i.e. {U(r,'cm')}.", "mens_sphere_ratio", {"ratio": str(ratio)}, expr="3/ratio", vars_={"ratio": float(ratio)}, rng=rng)
    # cone+cylinder volume equal base height relationships: cone volume given cylinder...
    for i, (r, hc) in enumerate([(14, 12), (7, 18), (21, 10)]):
        # cone with same radius, height hc/3? volume cone = 1/3 cyl vol same h -> height to equal cyl vol =3hc done already family; instead frustum from cone cut at half height: radii R, R/2, height H/2 volume = ?
        R = r; hcone = hc * 2
        # frustum height = hcone/2, radii R and R/2
        vol = PI * (hcone // 2) * (R * R + R * (R // 2) + (R // 2) ** 2) / 3 if R % 2 == 0 else None
        if vol is None or (vol * 100).denominator != 1:
            continue
        nm = NAMES[(i + 40) % len(NAMES)]
        add(cands, CH, "HARD", f"A cone in {nm}'s model has radius {R} cm and height {hcone} cm. It is cut parallel to its base at half its height. Using π=22/7, find the volume of the lower frustum.",
            U(vol, "cm³"), opts(vol, "cm³", (100, -100, 200)), f"Frustum radii {R} and {R//2} cm, height {hcone//2} cm; volume={fmt(vol)} cm³, i.e. {U(vol,'cm³')}.", "mens_cone_cut_frustum", {"R": R, "h": hcone // 2}, expr="(22/7)*h*(R*R+R*(R/2)+(R/2)**2)/3", vars_={"R": R, "h": hcone // 2}, rng=rng)
    # water flow: pipe radius/length volume per minute -> time to fill tank clean
    for i, (r, length, tankvol) in enumerate([(7, 70, 10780), (14, 35, 21560)]):
        # flow vol per min = pi r^2 * length(cm per min speed?) define pipe delivers length l of water per minute cross-section pi r^2
        flow = PI * r * r * length
        t = Fraction(tankvol, 1) / flow
        if t.denominator != 1:
            continue
        nm = NAMES[(i + 44) % len(NAMES)]
        add(cands, CH, "HARD", f"Water flows through a pipe of radius {r} cm at a speed equivalent to {length} cm per minute in {nm}'s system. Using π=22/7, how many minutes to deliver {tankvol} cm³?",
            f"{fmt(t)} minutes" if False else U(t, "minutes"), [U(t + 2, "minutes"), U(t - 1, "minutes") if t > 1 else U(t + 3, "minutes"), U(t * 2, "minutes")], f"Flow per minute=πr²×speed={fmt(flow)} cm³; time={tankvol}/{fmt(flow)}={fmt(t)} minutes, i.e. {U(t,'minutes')}.", "mens_water_flow", {"r": r, "speed": length, "tv": tankvol}, expr="tv/((22/7)*r*r*speed)", vars_={"r": r, "speed": length, "tv": tankvol}, audit_kind="expr_unit_minutes", rng=rng)
    return cands
