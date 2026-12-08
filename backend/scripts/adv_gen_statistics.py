"""Statistics candidates. Audit recomputes from raw data in _params."""
from __future__ import annotations

import math
import random
from fractions import Fraction

from adv_completion_common import NAMES, F, fmt, frac_str, add

CH = "statistics"
CTX_EASY = [
    ("marks scored by students in {nm}'s class", "marks"),
    ("daily temperatures recorded by {nm} in a week", "degrees"),
    ("weights in kilograms of parcels handled by {nm}", "kilograms"),
    ("runs scored by a batsman in {nm}'s scorebook", "runs"),
    ("heights in centimetres measured by nurse {nm}", "centimetres"),
]


def opts_num(v, step=1):
    v = Fraction(v)
    out = []
    for o in (step, -step, 2 * step):
        nv = v + o
        s = frac_str(nv) if nv.denominator != 1 else str(nv.numerator)
        # format decimals cleanly
        if nv.denominator != 1:
            s = fmt(nv)
        if s not in out:
            out.append(s)
    return out[:3]


def statistics_candidates():
    cands = []
    rng = random.Random(41)

    # EASY mean list
    datasets = [
        [14, 22, 29, 35, 40], [9, 17, 25, 33, 41], [26, 31, 38, 44, 49],
        [12, 19, 27, 34, 43], [8, 15, 21, 28, 36], [33, 41, 47, 53, 60],
        [17, 24, 30, 39, 46], [21, 28, 36, 42, 51],
    ]
    for i, data in enumerate(datasets):
        if sum(data) % len(data):
            continue
        mean = sum(data) // len(data)
        ctx, unit = CTX_EASY[i % len(CTX_EASY)]
        nm = NAMES[(i + 3) % len(NAMES)]
        text = f"Find the arithmetic mean of the {ctx.format(nm=nm)}: {', '.join(map(str, data))}."
        add(cands, CH, "EASY", text, str(mean), opts_num(mean), f"Sum={sum(data)} over {len(data)} values gives mean {mean}, i.e. {mean}.", "stats_mean_list", {"kind": "mean", "data": data}, audit_kind="stats", rng=rng)
    # total from mean
    for i, (n, mean) in enumerate([(9, 18), (11, 14), (13, 12), (8, 23), (15, 16), (7, 19), (12, 17)]):
        nm = NAMES[(i + 7) % len(NAMES)]
        total = n * mean
        add(cands, CH, "EASY", f"The mean of {n} readings noted by {nm} is {mean}. What is the sum of all the readings?",
            str(total), opts_num(total, 4), f"Total=mean×count={mean}×{n}={total}, i.e. {total}.", "stats_total", {"kind": "total", "n": n, "mean": mean}, audit_kind="stats", rng=rng)
    # missing observation easy
    for i, (n, mean, vals) in enumerate([(7, 20, [12, 18, 22, 25, 19, 26]), (8, 15, [9, 11, 13, 17, 19, 14, 16]), (6, 24, [19, 22, 27, 30, 21])]):
        miss = n * mean - sum(vals)
        nm = NAMES[(i + 11) % len(NAMES)]
        add(cands, CH, "EASY", f"{nm} records {n} values with mean {mean}. The first {len(vals)} are {', '.join(map(str, vals))}. Find the last value.",
            str(miss), opts_num(miss), f"Needed total={n}×{mean}={n*mean}; known sum={sum(vals)}; missing={miss}, i.e. {miss}.", "stats_missing_easy", {"kind": "missing", "n": n, "mean": mean, "known": vals}, audit_kind="stats", rng=rng)
    # median odd/even
    for i, data in enumerate([[5, 9, 14, 19, 26], [11, 16, 21, 28, 35, 44], [7, 13, 18, 24, 31, 39, 47], [16, 22, 27, 33, 41, 50], [4, 10, 15, 23, 32], [19, 25, 31, 38, 46, 55, 63, 71]]):
        s = sorted(data)
        med = Fraction(s[len(s)//2]) if len(s) % 2 else Fraction(s[len(s)//2 - 1] + s[len(s)//2], 2)
        if med.denominator not in (1, 2):
            continue
        if med.denominator == 2 and len(s) % 2 == 0 and (s[len(s)//2 - 1] + s[len(s)//2]) % 2:
            pass
        nm = NAMES[(i + 15) % len(NAMES)]
        ctx, unit = CTX_EASY[(i + 1) % len(CTX_EASY)]
        ans = fmt(med)
        add(cands, CH, "EASY", f"Find the median of the {ctx.format(nm=nm)} (rearranged in order): {', '.join(map(str, s))}.",
            ans, opts_num(med, 2), f"The middle ordered value(s) give median {ans}, i.e. {ans}.", "stats_median_list", {"kind": "median", "data": data}, audit_kind="stats", rng=rng)
    # mode list
    for i, (mode, data) in enumerate([(7, [3, 7, 7, 10, 7, 12]), (18, [12, 18, 18, 22, 18, 25]), (34, [28, 34, 34, 41, 34, 47]), (9, [9, 9, 14, 9, 20, 26])]):
        nm = NAMES[(i + 19) % len(NAMES)]
        add(cands, CH, "EASY", f"What is the mode (most frequent value) among these readings by {nm}: {', '.join(map(str, data))}?",
            str(mode), opts_num(mode, 3), f"Value {mode} occurs most often, so mode={mode}, i.e. {mode}.", "stats_mode_list", {"kind": "mode", "data": data}, audit_kind="stats", rng=rng)
    # range
    for i, data in enumerate([[14, 23, 31, 42, 55], [8, 19, 27, 36, 48], [21, 29, 38, 47, 62], [11, 17, 26, 34, 43]]):
        r = max(data) - min(data)
        nm = NAMES[(i + 23) % len(NAMES)]
        add(cands, CH, "EASY", f"{nm} lists the values {', '.join(map(str, data))}. What is their range?",
            str(r), opts_num(r, 2), f"Range=max−min={max(data)}−{min(data)}={r}, i.e. {r}.", "stats_range", {"kind": "range", "data": data}, audit_kind="stats", rng=rng)
    # weighted mean easy (values/freq small)
    for i, (vals, freqs) in enumerate([([10, 20, 30], [2, 3, 5]), ([15, 25, 35], [3, 4, 3]), ([5, 15, 25], [4, 2, 4]), ([20, 30, 40], [5, 3, 2])]):
        tot = sum(v * f for v, f in zip(vals, freqs)); N = sum(freqs)
        mean = Fraction(tot, N)
        if mean.denominator not in (1, 2, 5, 10):
            continue
        nm = NAMES[(i + 27) % len(NAMES)]
        add(cands, CH, "EASY", f"In {nm}'s tally, values {', '.join(map(str,vals))} occur with frequencies {', '.join(map(str,freqs))} respectively. Find the mean value.",
            fmt(mean), opts_num(mean, 1), f"Weighted total={tot} over frequency {N} gives mean {fmt(mean)}, i.e. {fmt(mean)}.", "stats_weighted_easy", {"kind": "weighted_mean", "values": vals, "freqs": freqs}, audit_kind="stats", rng=rng)
    # class mark / width
    for i, (lo, hi) in enumerate([(15, 25), (35, 45), (50, 60), (5, 15), (70, 80), (25, 35)]):
        nm = NAMES[(i + 31) % len(NAMES)]
        ans = (lo + hi) // 2
        add(cands, CH, "EASY", f"For {nm}'s grouped tally the class {lo}–{hi} is used. What is its class mark?",
            str(ans), opts_num(ans, 2), f"Class mark=({lo}+{hi})/2={ans}, i.e. {ans}.", "stats_class_mark", {"kind": "class_mark", "lo": lo, "hi": hi}, audit_kind="stats", rng=rng)
    # first n naturals mean
    for i, n in enumerate([6, 8, 9, 11, 12, 14]):
        nm = NAMES[(i + 35) % len(NAMES)]
        mean = Fraction(n + 1, 2)
        add(cands, CH, "EASY", f"{nm} writes the first {n} natural numbers. What is their arithmetic mean?",
            fmt(mean), opts_num(mean, 1), f"Mean of 1..{n} is ({n}+1)/2={fmt(mean)}, i.e. {fmt(mean)}.", "stats_first_n_mean", {"kind": "first_n_mean", "n": n}, audit_kind="stats", rng=rng)

    # MEDIUM grouped mean
    grouped = [
        ([(0, 10), (10, 20), (20, 30)], [3, 6, 4]),
        ([(10, 20), (20, 30), (30, 40)], [4, 7, 5]),
        ([(5, 15), (15, 25), (25, 35)], [2, 6, 5]),
        ([(20, 30), (30, 40), (40, 50)], [5, 8, 3]),
        ([(0, 5), (5, 10), (10, 15), (15, 20)], [4, 6, 8, 5]),
    ]
    for i, (classes, freqs) in enumerate(grouped):
        marks = [Fraction(a + b, 2) for a, b in classes]
        mean = sum(m * f for m, f in zip(marks, freqs)) / sum(freqs)
        if (mean * 100).denominator != 1:
            continue
        nm = NAMES[(i + 39) % len(NAMES)]
        cl_txt = ", ".join(f"{a}–{b}" for a, b in classes)
        add(cands, CH, "MEDIUM", f"{nm}'s grouped data has classes {cl_txt} with frequencies {', '.join(map(str,freqs))} respectively. Using class marks, estimate the mean.",
            fmt(mean), opts_num(mean, 1), f"Using class marks {', '.join(fmt(m) for m in marks)}, weighted mean={fmt(mean)}, i.e. {fmt(mean)}.", "stats_grouped_mean", {"kind": "grouped_mean", "classes": classes, "freqs": freqs}, audit_kind="stats", rng=rng)
    # combined mean medium
    for i, (n1, m1, n2, m2) in enumerate([(20, 58, 30, 66), (15, 44, 25, 52), (24, 61, 16, 53), (18, 72, 22, 64)]):
        mean = Fraction(n1 * m1 + n2 * m2, n1 + n2)
        if (mean * 100).denominator != 1:
            continue
        nm = NAMES[(i + 43) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"One batch of {n1} measurements noted by {nm} averages {m1}, and another batch of {n2} averages {m2}. Find the combined average.",
            fmt(mean), opts_num(mean, 1), f"Combined mean=({n1}×{m1}+{n2}×{m2})/{n1+n2}={fmt(mean)}, i.e. {fmt(mean)}.", "stats_combined_mean", {"kind": "combined_mean", "n1": n1, "m1": m1, "n2": n2, "m2": m2}, audit_kind="stats", rng=rng)
    # replacement / correction medium
    for i, (n, mean, wrong, correct) in enumerate([(16, 24, 38, 28), (20, 31, 45, 35), (12, 47, 62, 52), (18, 26, 40, 31)]):
        newmean = Fraction(n * mean - wrong + correct, n)
        if (newmean * 100).denominator != 1:
            continue
        nm = NAMES[(i + 47) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"{nm}'s {n} readings average {mean}, but one reading wrongly entered as {wrong} should be {correct}. Find the corrected average.",
            fmt(newmean), opts_num(newmean, 1), f"Corrected total={n*mean}−{wrong}+{correct}; corrected mean={fmt(newmean)}, i.e. {fmt(newmean)}.", "stats_corrected_mean", {"kind": "corrected_mean", "n": n, "mean": mean, "wrong": wrong, "correct": correct}, audit_kind="stats", rng=rng)
    # empirical mode medium
    for i, (mean, median) in enumerate([(19, 23), (26, 29), (31, 35), (17, 22)]):
        mode = 3 * median - 2 * mean
        nm = NAMES[(i + 51) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"A moderately skewed distribution recorded by {nm} has mean {mean} and median {median}. Using the empirical relation Mode=3Median−2Mean, estimate the mode.",
            str(mode), opts_num(mode, 2), f"Mode=3×{median}−2×{mean}={mode}, i.e. {mode}.", "stats_empirical_mode", {"kind": "empirical_mode", "mean": mean, "median": median}, audit_kind="stats", rng=rng)
    # grouped median medium (construct clean-ish 2dp)
    median_cases = [
        ([(0, 10), (10, 20), (20, 30)], [5, 9, 6]),
        ([(10, 20), (20, 30), (30, 40)], [8, 11, 7]),
        ([(0, 20), (20, 40), (40, 60)], [6, 10, 8]),
        ([(5, 15), (15, 25), (25, 35)], [7, 12, 6]),
    ]
    for i, (classes, freqs) in enumerate(median_cases):
        N = sum(freqs); cf = 0; med = None
        for (lo, hi), f in zip(classes, freqs):
            if cf + f >= Fraction(N, 2):
                med = Fraction(lo) + (Fraction(N, 2) - cf) / f * (hi - lo)
                break
            cf += f
        if med is None or (med * 100).denominator != 1:
            continue
        nm = NAMES[(i + 55) % len(NAMES)]
        cl_txt = ", ".join(f"{a}–{b}" for a, b in classes)
        add(cands, CH, "MEDIUM", f"{nm}'s grouped table has classes {cl_txt} with frequencies {', '.join(map(str,freqs))}. Estimate the median by the grouped-median formula.",
            fmt(med), opts_num(med, 1), f"Grouped-median interpolation gives {fmt(med)}, i.e. {fmt(med)}.", "stats_grouped_median", {"kind": "grouped_median", "classes": classes, "freqs": freqs}, audit_kind="stats", rng=rng)
    # grouped mode medium
    for i, (lo, f0, f1, f2) in enumerate([(10, 5, 11, 7), (20, 8, 13, 6), (30, 6, 12, 9), (40, 9, 14, 8)]):
        h = 10
        mode = Fraction(lo) + Fraction(f1 - f0, 2 * f1 - f0 - f2) * h
        if (mode * 100).denominator != 1:
            continue
        nm = NAMES[(i + 59) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"In {nm}'s grouped distribution the modal class is {lo}–{lo+h}, with previous frequency {f0}, modal frequency {f1} and next frequency {f2}. Estimate the mode.",
            fmt(mode), opts_num(mode, 1), f"Mode={lo}+(({f1}−{f0})/({2*f1}−{f0}−{f2}))×{h}={fmt(mode)}, i.e. {fmt(mode)}.", "stats_grouped_mode", {"kind": "grouped_mode", "lo": lo, "h": h, "f0": f0, "f1": f1, "f2": f2}, audit_kind="stats", rng=rng)
    # median class medium text
    for i, (classes, freqs) in enumerate([([(0, 10), (10, 20), (20, 30)], [6, 9, 5]), ([(10, 20), (20, 30), (30, 40)], [7, 10, 4]), ([(0, 5), (5, 10), (10, 15)], [8, 6, 9])]):
        N = sum(freqs); cf = 0; medclass = None
        for (lo, hi), f in zip(classes, freqs):
            cf += f
            if cf >= Fraction(N, 2):
                medclass = f"{lo}–{hi}"; break
        nm = NAMES[(i + 1) % len(NAMES)]
        others = [f"{a}–{b}" for a, b in classes if f"{a}–{b}" != medclass][:3]
        cl_txt = ", ".join(f"{a}–{b}" for a, b in classes)
        add(cands, CH, "MEDIUM", f"{nm}'s classes {cl_txt} have frequencies {', '.join(map(str,freqs))}. In which class does the median lie?",
            medclass, others, f"Cumulative frequencies pass N/2={fmt(Fraction(N,2))} in class {medclass}, i.e. {medclass}.", "stats_median_class", {"kind": "median_class", "classes": classes, "freqs": freqs}, audit_kind="stats", rng=rng)
    # missing frequency from total medium
    for i, (vals, freqs_partial, total_n) in enumerate([([10, 20, 30, 40], [4, 6, None, 3], 20), ([15, 25, 35], [5, None, 4], 16), ([5, 15, 25, 35], [3, 5, None, 2], 17)]):
        f = total_n - sum(x for x in freqs_partial if x is not None)
        if f <= 0:
            continue
        nm = NAMES[(i + 3) % len(NAMES)]
        freqs_txt = ", ".join("f" if x is None else str(x) for x in freqs_partial)
        add(cands, CH, "MEDIUM", f"Values {', '.join(map(str,vals))} recorded by {nm} have frequencies {freqs_txt} and total frequency {total_n}. Find f.",
            str(f), opts_num(f, 2), f"f={total_n}−{sum(x for x in freqs_partial if x is not None)}={f}, i.e. {f}.", "stats_missing_freq_total", {"kind": "missing_freq_total", "freqs_partial": freqs_partial, "total_n": total_n}, audit_kind="stats", rng=rng)
    # variance medium clean data
    for i, data in enumerate([[2, 4, 6, 8], [5, 9, 13, 17], [10, 14, 18, 22], [3, 7, 11, 15, 19]]):
        mean = Fraction(sum(data), len(data))
        var = sum((Fraction(x) - mean) ** 2 for x in data) / len(data)
        nm = NAMES[(i + 5) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"For the population values {', '.join(map(str,data))} listed by {nm}, calculate the population variance.",
            fmt(var), opts_num(var, 1), f"Mean={fmt(mean)}; average squared deviation (variance)={fmt(var)}, i.e. {fmt(var)}.", "stats_variance_med", {"kind": "variance", "data": data}, audit_kind="stats", rng=rng)
    # IQR median-of-halves medium
    for i, data in enumerate([[3, 5, 7, 9, 11, 13, 15, 17], [4, 8, 12, 16, 20, 24, 28, 32], [6, 10, 14, 18, 22, 26, 30, 34]]):
        s = sorted(data); half = len(s) // 2
        def med_of(xs):
            xs = sorted(xs)
            return Fraction(xs[len(xs)//2]) if len(xs) % 2 else Fraction(xs[len(xs)//2-1] + xs[len(xs)//2], 2)
        iqr = med_of(s[half:]) - med_of(s[:half])
        nm = NAMES[(i + 9) % len(NAMES)]
        add(cands, CH, "MEDIUM", f"Using the median-of-halves convention, find the interquartile range of {nm}'s ordered data {', '.join(map(str,s))}.",
            fmt(iqr), opts_num(iqr, 1), f"Q3−Q1 by median-of-halves equals {fmt(iqr)}, i.e. {fmt(iqr)}.", "stats_iqr", {"kind": "iqr", "data": data}, audit_kind="stats", rng=rng)
    # transformed mean medium
    for i, (mean, a, b) in enumerate([(14, 2, 5), (11, 3, -2), (19, 2, -3), (16, 3, 4)]):
        nm_ = NAMES[(i + 13) % len(NAMES)]
        newmean = a * mean + b
        add(cands, CH, "MEDIUM", f"Every reading in {nm_}'s set is transformed by x → {a}x+{b}. If the original mean was {mean}, what is the new mean?",
            str(newmean), opts_num(newmean, 2), f"New mean={a}×{mean}+{b}={newmean}, i.e. {newmean}.", "stats_transform_mean", {"kind": "transform_mean", "mean": mean, "a": a, "b": b}, audit_kind="stats", rng=rng)

    # HARD missing frequency from mean
    for i, (vals, freqs_template, mean_target) in enumerate([
        ([10, 20, 30, 40], [3, None, 5, 2], 24),
        ([5, 15, 25, 35], [4, None, 6, 3], 20),
        ([12, 18, 24, 30], [5, None, 4, 3], 20),
        ([8, 16, 24, 32], [2, None, 5, 3], 21),
    ]):
        known_sum = sum(v * f for v, f in zip(vals, freqs_template) if f is not None)
        known_n = sum(f for f in freqs_template if f is not None)
        idx = freqs_template.index(None); vx = vals[idx]
        # mean = (known_sum+vx f)/(known_n+f) => f = (known_sum-mean*known_n)/(mean-vx)
        f = Fraction(known_sum - mean_target * known_n, mean_target - vx)
        if f.denominator != 1 or f <= 0:
            continue
        nm = NAMES[(i + 17) % len(NAMES)]
        freqs_txt = ", ".join("f" if x is None else str(x) for x in freqs_template)
        add(cands, CH, "HARD", f"Values {', '.join(map(str,vals))} in {nm}'s table have frequencies {freqs_txt} respectively and mean {mean_target}. Find f.",
            str(int(f)), opts_num(f, 1), f"Solving the mean equation gives f={int(f)}, i.e. {int(f)}.", "stats_missing_freq_mean", {"kind": "missing_freq_mean", "values": vals, "freqs": freqs_template, "mean": mean_target}, audit_kind="stats", rng=rng)
    # two-group size from combined mean hard
    for i, (n1, m1, m2, combined) in enumerate([(18, 40, 45, Fraction(85, 2)), (20, 52, 64, 58), (15, 36, 48, 42)]):
        # (n1*m1+n2*m2)/(n1+n2)=combined
        combined = Fraction(combined)
        n2 = Fraction(n1 * (combined - m1), m2 - combined) if m2 != combined else None
        if n2 is None or n2.denominator != 1 or n2 <= 0:
            continue
        nm = NAMES[(i + 21) % len(NAMES)]
        add(cands, CH, "HARD", f"A first group of {n1} observations noted by {nm} has mean {m1}; a second group has mean {m2} and the combined mean is {fmt(combined)}. How many observations are in the second group?",
            str(int(n2)), opts_num(n2, 2), f"Let second size be x; solving the combined-mean equation gives x={int(n2)}, i.e. {int(n2)}.", "stats_group_size_hard", {"kind": "group_size", "n1": n1, "m1": m1, "m2": m2, "combined": str(combined)}, audit_kind="stats", rng=rng)
    # three-section remaining mean hard
    for i, (ntot, mtot, secs) in enumerate([(20, 30, [(8, 27), (7, 32)]), (25, 44, [(10, 40), (9, 46)]), (18, 52, [(6, 48), (7, 55)])]):
        rem_n = ntot - sum(n for n, _ in secs)
        rem_mean = Fraction(ntot * mtot - sum(n * m for n, m in secs), rem_n)
        if (rem_mean * 100).denominator != 1:
            continue
        nm = NAMES[(i + 25) % len(NAMES)]
        secs_txt = " and ".join(f"{n} with mean {m}" for n, m in secs)
        add(cands, CH, "HARD", f"{nm} has {ntot} observations with overall mean {mtot}. The first blocks contain {secs_txt}. Find the mean of the remaining observations.",
            fmt(rem_mean), opts_num(rem_mean, 1), f"Remaining total over remaining count gives mean {fmt(rem_mean)}, i.e. {fmt(rem_mean)}.", "stats_remaining_mean", {"kind": "remaining_mean", "ntot": ntot, "mtot": mtot, "secs": secs}, audit_kind="stats", rng=rng)
    # empirical median from mode+mean hard (fraction 2dp)
    for i, (mode, mean) in enumerate([(28, 22), (34, 28), (25, 19)]):
        med = Fraction(mode + 2 * mean, 3)
        if (med * 100).denominator != 1:
            continue
        nm = NAMES[(i + 29) % len(NAMES)]
        add(cands, CH, "HARD", f"A skewed distribution summarised by {nm} has mode {mode} and mean {mean}. Using Mode=3Median−2Mean, find the median.",
            fmt(med), opts_num(med, 1), f"Median=(Mode+2Mean)/3=({mode}+{2*mean})/3={fmt(med)}, i.e. {fmt(med)}.", "stats_empirical_median", {"kind": "empirical_median", "mode": mode, "mean": mean}, audit_kind="stats", rng=rng)
    # combined variance two equal groups hard (general same-size groups each var given)
    for i, (n, m1, m2, v) in enumerate([(4, 12, 20, 4), (5, 18, 26, 6), (6, 30, 38, 9)]):
        combined_mean = Fraction(m1 + m2, 2)
        var = Fraction(v) + ((Fraction(m1) - combined_mean) ** 2 + (Fraction(m2) - combined_mean) ** 2) / 2
        nm = NAMES[(i + 33) % len(NAMES)]
        add(cands, CH, "HARD", f"Two equally sized groups of {n} values each are summarised by {nm}: means {m1} and {m2}, each with population variance {v}. Find the population variance of all {2*n} values combined.",
            fmt(var), opts_num(var, 1), f"Combined variance=within {v} + between-group term = {fmt(var)}, i.e. {fmt(var)}.", "stats_combined_variance", {"kind": "combined_variance_equal", "n": n, "m1": m1, "m2": m2, "v": v}, audit_kind="stats", rng=rng)
    # SD integer construct: values mean +/- d repeated + mean values
    for i, (mean, d, k) in enumerate([(30, 4, 3), (50, 6, 2), (24, 5, 4), (40, 3, 5)]):
        data = [mean - d] * k + [mean] * 2 + [mean + d] * k
        var = Fraction(sum((Fraction(x) - mean) ** 2 for x in data), len(data))
        sd2 = var
        sd = int(math.isqrt(sd2.numerator)) if sd2.denominator == 1 else None
        if sd is None or Fraction(sd * sd) != sd2:
            continue
        nm = NAMES[(i + 37) % len(NAMES)]
        add(cands, CH, "HARD", f"Find the population standard deviation of {nm}'s readings: {', '.join(map(str,data))}.",
            str(sd), opts_num(sd, 1), f"Mean={mean}; population variance={fmt(var)}; SD={sd}, i.e. {sd}.", "stats_sd_integer", {"kind": "sd", "data": data}, audit_kind="stats", rng=rng)
    # two corrections hard
    for i, (n, mean, wrongs, corrects) in enumerate([(20, 35, [48, 52], [38, 44]), (25, 28, [40, 36], [30, 29]), (30, 44, [60, 55], [50, 48])]):
        newmean = Fraction(n * mean - sum(wrongs) + sum(corrects), n)
        if (newmean * 100).denominator != 1:
            continue
        nm = NAMES[(i + 41) % len(NAMES)]
        add(cands, CH, "HARD", f"{nm}'s {n} readings average {mean}, but readings {wrongs[0]} and {wrongs[1]} were entered instead of {corrects[0]} and {corrects[1]}. Find the corrected mean.",
            fmt(newmean), opts_num(newmean, 1), f"Corrected total={n*mean}−{sum(wrongs)}+{sum(corrects)}; corrected mean={fmt(newmean)}, i.e. {fmt(newmean)}.", "stats_two_corrections", {"kind": "two_corrections", "n": n, "mean": mean, "wrongs": wrongs, "corrects": corrects}, audit_kind="stats", rng=rng)
    # grouped mean hard (4 classes)
    for i, (classes, freqs) in enumerate([([(0, 10), (10, 20), (20, 30), (30, 40)], [4, 9, 12, 5]), ([(10, 20), (20, 30), (30, 40), (40, 50)], [6, 11, 8, 5])]):
        marks = [Fraction(a + b, 2) for a, b in classes]
        mean = sum(m * f for m, f in zip(marks, freqs)) / sum(freqs)
        if (mean * 100).denominator != 1:
            continue
        nm = NAMES[(i + 45) % len(NAMES)]
        cl_txt = ", ".join(f"{a}–{b}" for a, b in classes)
        add(cands, CH, "HARD", f"Estimate the mean for {nm}'s four-class grouped table: classes {cl_txt} with frequencies {', '.join(map(str,freqs))} (using class marks).",
            fmt(mean), opts_num(mean, 1), f"Class-mark weighted mean={fmt(mean)}, i.e. {fmt(mean)}.", "stats_grouped_mean_hard", {"kind": "grouped_mean", "classes": classes, "freqs": freqs}, audit_kind="stats", rng=rng)
    # grouped median hard where median class later
    for i, (classes, freqs) in enumerate([([(0, 10), (10, 20), (20, 30), (30, 40)], [5, 9, 12, 4]), ([(0, 10), (10, 20), (20, 30)], [4, 10, 6])]):
        N = sum(freqs); cf = 0; med = None
        for (lo, hi), f in zip(classes, freqs):
            if cf + f >= Fraction(N, 2):
                med = Fraction(lo) + (Fraction(N, 2) - cf) / f * (hi - lo); break
            cf += f
        if med is None or (med * 100).denominator != 1:
            continue
        nm = NAMES[(i + 49) % len(NAMES)]
        cl_txt = ", ".join(f"{a}–{b}" for a, b in classes)
        add(cands, CH, "HARD", f"For {nm}'s grouped distribution (classes {cl_txt}; frequencies {', '.join(map(str,freqs))}), estimate the median.",
            fmt(med), opts_num(med, 1), f"Grouped-median interpolation gives {fmt(med)}, i.e. {fmt(med)}.", "stats_grouped_median_hard", {"kind": "grouped_median", "classes": classes, "freqs": freqs}, audit_kind="stats", rng=rng)
    # omitted value hard
    for i, (n, mean, rem_n, rem_mean) in enumerate([(25, 32, 24, 31), (21, 46, 20, 45), (17, 28, 16, 27)]):
        omitted = n * mean - rem_n * rem_mean
        nm = NAMES[(i + 53) % len(NAMES)]
        add(cands, CH, "HARD", f"{nm} averages {mean} over {n} readings. Omitting one reading leaves {rem_n} readings averaging {rem_mean}. Find the omitted reading.",
            str(omitted), opts_num(omitted, 3), f"Omitted={n}×{mean}−{rem_n}×{rem_mean}={omitted}, i.e. {omitted}.", "stats_omitted", {"kind": "omitted", "n": n, "mean": mean, "rem_n": rem_n, "rem_mean": rem_mean}, audit_kind="stats", rng=rng)
    # transform variance hard
    for i, (mean, var, a, b) in enumerate([(20, 16, 3, -5), (26, 9, 2, 7), (31, 25, 2, -4)]):
        newvar = a * a * var
        nm = NAMES[(i + 57) % len(NAMES)]
        add(cands, CH, "HARD", f"A population summarised by {nm} has mean {mean} and variance {var}. Every value x is replaced by {a}x{b:+d}. What is the new variance?",
            str(newvar), opts_num(newvar, 8), f"Variance scales by {a}²: {a*a}×{var}={newvar}, i.e. {newvar}.", "stats_transform_variance", {"kind": "transform_variance", "mean": mean, "var": var, "a": a, "b": b}, audit_kind="stats", rng=rng)
    return cands
