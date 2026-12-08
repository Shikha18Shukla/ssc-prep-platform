"""Second fill pass: guaranteed-construction sweeps for remaining deficits."""
from __future__ import annotations

import itertools
import math
import random
from fractions import Fraction

from adv_completion_common import NAMES, fmt, frac_str, add

PI7 = Fraction(22, 7)


def _opts(v, offs=(2, -2, 4)):
    out = []
    for o in offs:
        nv = Fraction(v) + o
        if nv <= 0:
            continue
        s = fmt(nv) if (nv * 100).denominator == 1 else frac_str(nv)
        if s not in out:
            out.append(s)
    k = 3
    while len(out) < 3:
        nv = Fraction(v) + k
        s = fmt(nv) if (nv * 100).denominator == 1 else frac_str(nv)
        if s not in out:
            out.append(s)
        k += 2
    return out[:3]


def fill2_candidates():
    cands = []
    rng = random.Random(131)
    srng = random.Random(7331)

    # ---------- MENSURATION HARD ----------
    for R in [14, 21, 28, 35, 42, 49]:
        for r in sorted({R // 2, R - 7, R - 14}):
            if r <= 0:
                continue
            for h in [6, 9, 12, 15, 18]:
                vol = PI7 * h * (R * R + R * r + r * r) / 3
                if (vol * 100).denominator != 1:
                    continue
                i = R + r + h
                nm = NAMES[i % len(NAMES)]
                add(cands, "mensuration", "HARD",
                    f"A frustum bucket belonging to {nm} measures {R} cm across the top rim, {r} cm near its base and {h} cm in depth. With π=22/7, calculate how much water it holds when full.",
                    f"{fmt(vol)} cm³", [f"{fmt(vol + 250)} cm³", f"{fmt(vol - 250)} cm³", f"{fmt(vol * 2)} cm³"],
                    f"Capacity=(πh/3)(R²+Rr+r²)={fmt(vol)} cm³, i.e. {fmt(vol)} cm³.", "fill2_mens_frustum",
                    {"R": R, "r": r, "h": h}, expr="(22/7)*h*(R*R+R*r+r*r)/3", vars_={"R": R, "r": r, "h": h}, rng=rng)
    for i, (r, hc, hk) in enumerate([(7, 12, 9), (14, 10, 12), (21, 8, 15), (7, 18, 6), (14, 15, 9), (21, 12, 6), (28, 9, 12)]):
        vol = PI7 * r * r * hc + PI7 * r * r * hk / 3
        if (vol * 100).denominator != 1:
            continue
        nm = NAMES[(i + 9) % len(NAMES)]
        add(cands, "mensuration", "HARD",
            f"{nm}'s garden ornament is a cylinder of radius {r} cm and height {hc} cm surmounted by a cone of the same radius and height {hk} cm. Using π=22/7, find the ornament's solid volume.",
            f"{fmt(vol)} cm³", [f"{fmt(vol + 200)} cm³", f"{fmt(vol - 200)} cm³", f"{fmt(vol * 2)} cm³"],
            f"Volume=cylinder+cone={fmt(vol)} cm³, i.e. {fmt(vol)} cm³.", "fill2_mens_cyl_cone_vol",
            {"r": r, "hc": hc, "hk": hk}, expr="(22/7)*r*r*hc+(22/7)*r*r*hk/3", vars_={"r": r, "hc": hc, "hk": hk}, rng=rng)
    for i, (R, r, l_) in enumerate([(21, 14, 12), (28, 21, 10), (35, 14, 18), (42, 28, 15), (14, 7, 16)]):
        tsa = PI7 * (R + r) * l_ + PI7 * r * r
        nm = NAMES[(i + 15) % len(NAMES)]
        add(cands, "mensuration", "HARD",
            f"An open-top frustum pail made by {nm} has rim radius {R} cm, base radius {r} cm and slant height {l_} cm. With π=22/7, find the sheet-metal area (curved side plus base only).",
            f"{fmt(tsa)} cm²", [f"{fmt(tsa + 120)} cm²", f"{fmt(tsa - 120)} cm²", f"{fmt(tsa * 2)} cm²"],
            f"Area=π(R+r)l+πr²={fmt(tsa)} cm², i.e. {fmt(tsa)} cm².", "fill2_mens_frustum_open_tsa",
            {"R": R, "r": r, "l": l_}, expr="(22/7)*(R+r)*l+(22/7)*r*r", vars_={"R": R, "r": r, "l": l_}, rng=rng)
    for i, r in enumerate([21, 42]):
        vol = Fraction(4, 3) * PI7 * r ** 3
        for j, obj in enumerate(["balloon", "storage sphere", "ornamental globe", "tank"]):
            nm = NAMES[(i * 4 + j + 21) % len(NAMES)]
            add(cands, "mensuration", "HARD",
                f"A spherical {obj} inflated for {nm}'s exhibition has radius {r} cm. Using π=22/7, what volume does it enclose?",
                f"{fmt(vol)} cm³", [f"{fmt(vol + 500)} cm³", f"{fmt(vol - 500)} cm³", f"{fmt(vol * 2)} cm³"],
                f"Sphere volume=4πr³/3={fmt(vol)} cm³, i.e. {fmt(vol)} cm³.", "fill2_mens_sphere_vol",
                {"r": r}, expr="4*(22/7)*r**3/3", vars_={"r": r}, rng=rng)
            hvol = Fraction(2, 3) * PI7 * r ** 3
            add(cands, "mensuration", "HARD",
                f"{nm} casts a solid hemisphere of radius {r} cm as a paperweight. With π=22/7, find the casting's volume.",
                f"{fmt(hvol)} cm³", [f"{fmt(hvol + 300)} cm³", f"{fmt(hvol - 300)} cm³", f"{fmt(hvol * 2)} cm³"],
                f"Hemisphere volume=⅔πr³={fmt(hvol)} cm³, i.e. {fmt(hvol)} cm³.", "fill2_mens_hemi_vol",
                {"r": r}, expr="2*(22/7)*r**3/3", vars_={"r": r}, rng=rng)

    # ---------- STATISTICS MEDIUM (constructed) ----------
    made = 0
    attempts = 0
    while made < 30 and attempts < 400:
        attempts += 1
        vals = [srng.randint(8, 45) for _ in range(3)]
        freqs = [srng.randint(2, 7) for _ in range(3)]
        mean = Fraction(sum(v * f for v, f in zip(vals, freqs)), sum(freqs))
        if mean.denominator not in (1, 2):
            continue
        nm = NAMES[(made + 7) % len(NAMES)]
        add(cands, "statistics", "MEDIUM",
            f"In {nm}'s record sheet the values {', '.join(map(str, vals))} carry frequencies {', '.join(map(str, freqs))} respectively. Work out the mean value.",
            fmt(mean), _opts(mean, (1, -1, 3)),
            f"Weighted mean={fmt(mean)}, i.e. {fmt(mean)}.", "fill2_stats_weighted",
            {"kind": "weighted_mean", "values": vals, "freqs": freqs}, audit_kind="stats", rng=rng)
        made += 1
    made = 0
    attempts = 0
    while made < 26 and attempts < 300:
        attempts += 1
        n = srng.choice([8, 9, 10, 11, 12])
        mean_t = srng.randint(14, 38)
        missing = srng.randint(5, 45)
        known_sum = n * mean_t - missing
        if known_sum <= 0:
            continue
        known = []
        rem = known_sum
        for k in range(n - 2):
            v = srng.randint(5, 40)
            if rem - v <= 2:
                break
            known.append(v); rem -= v
        if len(known) != n - 2:
            continue
        known.append(rem)
        nm = NAMES[(made + 13) % len(NAMES)]
        add(cands, "statistics", "MEDIUM",
            f"{nm} averages {mean_t} over {n} book entries. All but one entry are {', '.join(map(str, known))}. Recover the remaining entry.",
            str(missing), _opts(missing, (3, -3, 5)),
            f"Required total={n}×{mean_t}={n*mean_t}; known sum={known_sum}; remaining entry={missing}, i.e. {missing}.", "fill2_stats_missing",
            {"kind": "missing", "n": n, "mean": mean_t, "known": known}, audit_kind="stats", rng=rng)
        made += 1
    made = 0
    attempts = 0
    while made < 24 and attempts < 300:
        attempts += 1
        n1 = srng.randint(10, 28); n2 = srng.randint(10, 28)
        m1 = srng.randint(30, 70); m2 = m1 + srng.randint(3, 12)
        mean = Fraction(n1 * m1 + n2 * m2, n1 + n2)
        if mean.denominator not in (1, 2, 4, 5):
            continue
        nm = NAMES[(made + 19) % len(NAMES)]
        add(cands, "statistics", "MEDIUM",
            f"Two depots report to {nm}: depot A records {n1} loads averaging {m1} kg, depot B records {n2} loads averaging {m2} kg. Find the average load overall.",
            fmt(mean), _opts(mean, (1, -1, 2)),
            f"Combined average={fmt(mean)}, i.e. {fmt(mean)}.", "fill2_stats_combined",
            {"kind": "combined_mean", "n1": n1, "m1": m1, "n2": n2, "m2": m2}, audit_kind="stats", rng=rng)
        made += 1
    for i in range(20):
        median = 20 + (i % 18); mean_t = median - 2 - (i % 5)
        mode = 3 * median - 2 * mean_t
        nm = NAMES[(i + 25) % len(NAMES)]
        add(cands, "statistics", "MEDIUM",
            f"A production summary compiled by {nm} gives mean {mean_t} and median {median} for a moderately skewed output distribution. Apply the empirical relation to estimate the mode.",
            str(mode), _opts(mode, (3, -3, 6)),
            f"Mode=3×{median}−2×{mean_t}={mode}, i.e. {mode}.", "fill2_stats_empirical",
            {"kind": "empirical_mode", "mean": mean_t, "median": median}, audit_kind="stats", rng=rng)

    # ---------- PROBABILITY ----------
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

    for j, (n1, n2, n3) in enumerate([(4, 3, 2), (5, 3, 4), (3, 4, 3), (6, 2, 3)]):
        counts = {"red": n1, "blue": n2, "green": n3}
        total_n = n1 + n2 + n3
        fav = total_n * total_n - (n1 * n1 + n2 * n2 + n3 * n3)
        nm = NAMES[(j + 5) % len(NAMES)]
        padd("MEDIUM", f"Two counters are drawn with replacement from {nm}'s tray of {n1} red, {n2} blue and {n3} green counters. What is the probability the two counters have different colours?",
             fav, total_n * total_n, "fill2_prob_diff_colours", {"kind": "draws_with_rep", "counts": counts, "draws": 2, "event": "different_colours"},
             "Ordered pairs of different colours number")
    for j, (event, desc) in enumerate([("product_odd", "an odd product"), ("sum_div3", "a total divisible by 3"), ("sum_div4", "a total divisible by 4")]):
        pairs = [(a, b) for a in range(1, 7) for b in range(1, 7)]
        if event == "product_odd":
            fav = sum(1 for a, b in pairs if (a * b) % 2 == 1)
        elif event == "sum_div3":
            fav = sum(1 for a, b in pairs if (a + b) % 3 == 0)
        else:
            fav = sum(1 for a, b in pairs if (a + b) % 4 == 0)
        nm = NAMES[(j + 9) % len(NAMES)]
        padd("MEDIUM", f"{num_name(j)} casts two dice. Find the probability of obtaining {desc}.", fav, 36, "fill2_prob_dice_ev",
             {"kind": "two_dice", "event": event, "arg": None}, "Counting the 36 ordered pairs gives")
    for j, (n, event, k, desc) in enumerate([(3, "at_most_heads", 1, "at most one head"), (4, "at_least_heads", 3, "at least three heads"), (5, "exactly_heads", 3, "exactly three heads")]):
        seqs = list(itertools.product("HT", repeat=n))
        if event == "exactly_heads":
            fav = sum(1 for s in seqs if s.count("H") == k)
        elif event == "at_least_heads":
            fav = sum(1 for s in seqs if s.count("H") >= k)
        else:
            fav = sum(1 for s in seqs if s.count("H") <= k)
        nm = NAMES[(j + 13) % len(NAMES)]
        padd("MEDIUM", f"A coin is tossed {n} times under {nm}'s supervision. What is the probability of {desc}?",
             fav, 2 ** n, "fill2_prob_coin", {"kind": "coin_n", "n": n, "event": event, "k": k}, "Qualifying sequences number")
    for j, suit in enumerate(["hearts", "spades"]):
        fav = 22
        nm = NAMES[(j + 17) % len(NAMES)]
        padd("MEDIUM", f"One card is removed from {nm}'s shuffled deck. What is the probability it is a face card or a {suit[:-1]}?",
             fav, 52, "fill2_prob_card_union", {"kind": "card_one", "pred": f"face_or_{suit}"}, f"Face cards and {suit} cards together number")
    # HARD fills
    for j, (nred, nblue) in enumerate([(6, 4), (7, 3), (5, 6), (4, 5), (8, 5)]):
        fav = math.comb(nred, 2) * math.comb(nblue, 1)
        nm = NAMES[(j + 21) % len(NAMES)]
        padd("HARD", f"From {nm}'s urn containing {nred} red and {nblue} blue balls, three balls are drawn without replacement. Find the probability exactly two are red.",
             fav, math.comb(nred + nblue, 3), "fill2_prob_balls3", {"kind": "draws_no_rep", "counts": {"red": nred, "blue": nblue}, "draws": 3, "event": "exactly_k_target", "target": "red", "k": 2},
             "Favourable selections number")
    for j, (draws, event, k, desc) in enumerate([(4, "exactly_k_hearts", 1, "exactly one heart"), (3, "at_least_k_aces", 1, "at least one ace"), (4, "at_least_k_aces", 2, "at least two aces")]):
        total = math.comb(52, draws)
        if event == "exactly_k_hearts":
            fav = math.comb(13, k) * math.comb(39, draws - k)
        else:
            fav = sum(math.comb(4, t) * math.comb(48, draws - t) for t in range(k, draws + 1))
        nm = NAMES[(j + 25) % len(NAMES)]
        extra = {"suit": "hearts"} if event == "exactly_k_hearts" else {}
        params = {"kind": "cards_draw", "draws": draws, "event": event, "k": k}; params.update(extra)
        padd("HARD", f"In a hand of {draws} cards dealt to {nm} from a full pack, what is the probability the hand contains {desc}?",
             fav, total, "fill2_prob_cards_hard", params, "Favourable hands number")
    for j, (n, face, k) in enumerate([(3, 6, 2), (4, 6, 3), (3, 4, 2)]):
        fav = math.comb(n, k) * (5 ** (n - k))
        nm = NAMES[(j + 29) % len(NAMES)]
        padd("HARD", f"{nm} rolls a die {n} times. What is the probability the face {face} appears exactly {k} time{'s' if k!=1 else ''}?",
             fav, 6 ** n, "fill2_prob_die_face_n", {"kind": "dice_n_exact_face", "n": n, "face": face, "k": k}, "Sequences with the required count number")
    for j, (nblue, nred) in enumerate([(5, 4), (6, 3), (4, 7)]):
        nm = NAMES[(j + 33) % len(NAMES)]
        padd("HARD", f"A bag used by {nm} holds {nblue} blue and {nred} red balls. Two balls are drawn in succession without replacement; the first ball proves to be blue. Given that, find the probability the second ball is red.",
             nred, nblue + nred - 1, "fill2_prob_cond_first_blue", {"kind": "cond_first_ball", "counts": {"blue": nblue, "red": nred}, "first": "blue", "target": "red"},
             "After the blue removal, red balls remaining number")
    for j, n in enumerate([2, 3, 4]):
        seqs = list(itertools.product("HT", repeat=n))
        elig = [s for s in seqs if "H" in s]
        fav = sum(1 for s in elig if all(x == "H" for x in s))
        nm = NAMES[(j + 37) % len(NAMES)]
        padd("HARD", f"{nm} tosses a fair coin {n} times and learns that at least one head occurred. What is the conditional probability every toss was a head?",
             fav, len(elig), "fill2_prob_cond_coin", {"kind": "cond_coin_atleast_head", "n": n}, "Eligible sequences number")
    for j, (hi, div) in enumerate([(999, 5), (99, 7)]):
        lo = 100 if hi == 999 else 10
        fav = sum(1 for x in range(lo, hi + 1) if x % div == 0)
        nm = NAMES[(j + 41) % len(NAMES)]
        padd("HARD", f"A number is selected uniformly from {lo} to {hi} by {nm}. What is the probability it is divisible by {div}?",
             fav, hi - lo + 1, "fill2_prob_range_hard", {"kind": "range_one", "lo": lo, "hi": hi, "pred": "divisible", "arg": div}, "Qualifying numbers number")
    return cands


def num_name(j):
    return NAMES[(j * 7 + 3) % len(NAMES)]
