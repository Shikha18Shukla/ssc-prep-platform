"""Independent audit for Advanced Maths completion batch.

Recomputes answers from stored _params/_expr using separate float/enumeration
code (this file does not import the generator modules), plus structural and
duplicate checks against all existing questions.
"""
from __future__ import annotations

import itertools
import json
import math
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
BASE = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
from arithmetic_completion_validate import Registry, content_tokens, jaccard  # noqa: E402

OUT = BASE / "data" / "advanced_completion"
BATCH = OUT / (sys.argv[1] if len(sys.argv) > 1 else "generated_advanced.json")
EXISTING = BASE / "data" / "pdf_completion" / "existing_all_texts.json"


def safe_env(vars_):
    env = {}
    for k, v in (vars_ or {}).items():
        if isinstance(v, str):
            try:
                env[k] = float(Fraction(v))
            except Exception:
                try:
                    env[k] = float(v)
                except Exception:
                    env[k] = v
        elif isinstance(v, Fraction):
            env[k] = float(v)
        else:
            env[k] = v
    env.update({"sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "abs": abs, "pi": math.pi})
    return env


def eval_expr(expr, vars_):
    return eval(expr, {"__builtins__": {}}, safe_env(vars_))  # noqa: S307 - local audited expressions only


def parse_numeric(text: str):
    """Parse an option string like '12 cm', '10√3 cm', '25/2 cm', '90°' to float."""
    s = str(text).strip()
    s = s.replace("−", "-").replace("cm²", "").replace("cm³", "").replace("m²", "").replace("m³", "").replace("°", "")
    s = re.sub(r"Rs\.?\s*", "", s)
    # keep leading numeric/surd expression
    m = re.match(r"^\s*(-?[\d\.\s/+\-*/()√]+)", s)
    if not m:
        return None
    expr = m.group(1).strip()
    expr = re.sub(r"√(\d+(?:\.\d+)?)", r"sqrt(\1)", expr)
    expr = re.sub(r"(\d)sqrt\(", r"\1*sqrt(", expr)
    expr = expr.replace(" ", "")
    if not expr or expr in ("-", "+"):
        return None
    try:
        return float(eval(expr, {"__builtins__": {}}, {"sqrt": math.sqrt}))  # noqa: S307
    except Exception:
        return None


def parse_point(text: str):
    m = re.match(r"^\s*\(\s*([^,]+),\s*([^)]+)\)\s*$", str(text).strip())
    if not m:
        return None
    try:
        return (float(Fraction(m.group(1).strip())), float(Fraction(m.group(2).strip())))
    except Exception:
        return None


def close(a, b):
    if a is None or b is None:
        return False
    return abs(float(a) - float(b)) <= 1e-6 * max(1.0, abs(float(a)), abs(float(b)))


def is_prime(n):
    if n < 2:
        return False
    return all(n % p for p in range(2, int(n ** 0.5) + 1))


# ---------------- recompute by audit kind ----------------

def recompute_expr(row):
    if row.get("_point_expr"):
        xs = eval_expr(row["_point_expr"][0], row.get("_vars"))
        ys = eval_expr(row["_point_expr"][1], row.get("_vars"))
        want = parse_point(row["options"][row["correct_option"]])
        return want is not None and close(xs, want[0]) and close(ys, want[1]), f"point ({xs},{ys}) vs {want}"
    if row.get("_expr"):
        val = eval_expr(row["_expr"], row.get("_vars"))
        got = parse_numeric(row["options"][row["correct_option"]])
        return close(val, got), f"expr={val} parsed={got}"
    return None, "no expr"


def recompute_stats(row):
    p = row["_params"]; kind = p["kind"]; ans = row["options"][row["correct_option"]]
    def F2(x):
        return Fraction(x) if not isinstance(x, Fraction) else x
    if kind == "median_class":
        N = sum(p["freqs"]); cf = 0; want = None
        for (lo, hi), f in zip(p["classes"], p["freqs"]):
            cf += f
            if cf >= Fraction(N, 2):
                want = f"{lo}–{hi}"; break
        return ans == want, f"{want} vs {ans}"
    # numeric kinds
    if kind == "mean":
        want = Fraction(sum(p["data"]), len(p["data"]))
    elif kind == "total":
        want = Fraction(p["n"] * p["mean"])
    elif kind == "missing":
        want = Fraction(p["n"] * p["mean"] - sum(p["known"]))
    elif kind == "median":
        s = sorted(p["data"]); want = Fraction(s[len(s)//2]) if len(s) % 2 else Fraction(s[len(s)//2-1] + s[len(s)//2], 2)
    elif kind == "mode":
        want = Fraction(Counter(p["data"]).most_common(1)[0][0])
    elif kind == "range":
        want = Fraction(max(p["data"]) - min(p["data"]))
    elif kind == "weighted_mean":
        want = Fraction(sum(v * f for v, f in zip(p["values"], p["freqs"])), sum(p["freqs"]))
    elif kind == "class_mark":
        want = Fraction(p["lo"] + p["hi"], 2)
    elif kind == "first_n_mean":
        want = Fraction(p["n"] + 1, 2)
    elif kind == "grouped_mean":
        marks = [Fraction(a + b, 2) for a, b in p["classes"]]
        want = sum(m * f for m, f in zip(marks, p["freqs"])) / sum(p["freqs"])
    elif kind == "combined_mean":
        want = Fraction(p["n1"] * p["m1"] + p["n2"] * p["m2"], p["n1"] + p["n2"])
    elif kind == "corrected_mean":
        want = Fraction(p["n"] * p["mean"] - p["wrong"] + p["correct"], p["n"])
    elif kind == "empirical_mode":
        want = Fraction(3 * p["median"] - 2 * p["mean"])
    elif kind == "empirical_median":
        want = Fraction(p["mode"] + 2 * p["mean"], 3)
    elif kind == "grouped_median":
        N = sum(p["freqs"]); cf = 0; want = None
        for (lo, hi), f in zip(p["classes"], p["freqs"]):
            if cf + f >= Fraction(N, 2):
                want = Fraction(lo) + (Fraction(N, 2) - cf) / f * (hi - lo); break
            cf += f
    elif kind == "grouped_mode":
        want = Fraction(p["lo"]) + Fraction(p["f1"] - p["f0"], 2 * p["f1"] - p["f0"] - p["f2"]) * p["h"]
    elif kind == "missing_freq_total":
        want = Fraction(p["total_n"] - sum(x for x in p["freqs_partial"] if x is not None))
    elif kind == "variance":
        mean = Fraction(sum(p["data"]), len(p["data"]))
        want = sum((Fraction(x) - mean) ** 2 for x in p["data"]) / len(p["data"])
    elif kind == "sd":
        mean = Fraction(sum(p["data"]), len(p["data"]))
        var = sum((Fraction(x) - mean) ** 2 for x in p["data"]) / len(p["data"])
        want = math.sqrt(float(var))
        return close(want, float(Fraction(ans))), f"sd {want} vs {ans}"
    elif kind == "iqr":
        s = sorted(p["data"]); half = len(s) // 2
        def med_of(xs):
            xs = sorted(xs)
            return Fraction(xs[len(xs)//2]) if len(xs) % 2 else Fraction(xs[len(xs)//2-1] + xs[len(xs)//2], 2)
        want = med_of(s[half:]) - med_of(s[:half])
    elif kind == "transform_mean":
        want = Fraction(p["a"] * p["mean"] + p["b"])
    elif kind == "missing_freq_mean":
        idx = p["freqs"].index(None); vx = p["values"][idx]
        ks = sum(v * f for v, f in zip(p["values"], p["freqs"]) if f is not None)
        kn = sum(f for f in p["freqs"] if f is not None)
        mean_f = Fraction(p["mean"])
        want = Fraction(ks - mean_f * kn, mean_f - vx)
    elif kind == "group_size":
        comb = Fraction(p["combined"])
        want = Fraction(p["n1"] * (comb - p["m1"]), p["m2"] - comb)
    elif kind == "remaining_mean":
        rem_n = p["ntot"] - sum(n for n, _ in p["secs"])
        want = Fraction(p["ntot"] * p["mtot"] - sum(n * m for n, m in p["secs"]), rem_n)
    elif kind == "combined_variance_equal":
        cm = Fraction(p["m1"] + p["m2"], 2)
        want = Fraction(p["v"]) + ((Fraction(p["m1"]) - cm) ** 2 + (Fraction(p["m2"]) - cm) ** 2) / 2
    elif kind == "two_corrections":
        want = Fraction(p["n"] * p["mean"] - sum(p["wrongs"]) + sum(p["corrects"]), p["n"])
    elif kind == "omitted":
        want = Fraction(p["n"] * p["mean"] - p["rem_n"] * p["rem_mean"])
    elif kind == "transform_variance":
        want = Fraction(p["a"] ** 2 * p["var"])
    else:
        return None, f"unknown stats kind {kind}"
    got = parse_numeric(ans)
    return got is not None and close(float(want), got), f"want={float(want)} got={got} ans={ans}"


def recompute_probability(row):
    p = row["_params"]; kind = p["kind"]; ans = row["options"][row["correct_option"]]
    want = None
    if kind == "bag_one":
        want = Fraction(p["counts"][p["target"]], sum(p["counts"].values()))
    elif kind == "die_one":
        faces = list(range(1, 7))
        preds = {
            "odd": lambda x: x % 2 == 1, "even": lambda x: x % 2 == 0,
            "prime": lambda x: x in (2, 3, 5), "composite": lambda x: x in (4, 6),
            "multiple3": lambda x: x % 3 == 0, "gt4": lambda x: x > 4,
            "lt3": lambda x: x < 3, "not6": lambda x: x != 6,
            "square": lambda x: x in (1, 4), "eq5": lambda x: x == 5,
        }
        want = Fraction(sum(1 for x in faces if preds[p["pred"]](x)), 6)
    elif kind == "card_one":
        fav = {"red": 26, "black": 26, "hearts": 13, "spades": 13, "face": 12, "ace": 4, "king": 4, "red_king": 2, "black_queen": 2, "diamond_ace": 1, "face_or_hearts": 22, "face_or_spades": 22}[p["pred"]]
        want = Fraction(fav, 52)
    elif kind == "range_one":
        lo, hi, pred, arg = p["lo"], p["hi"], p["pred"], p.get("arg")
        def ok(x):
            if pred == "divisible":
                return x % arg == 0
            if pred == "prime":
                return is_prime(x)
            if pred == "square":
                return int(x ** 0.5) ** 2 == x
            if pred == "digits_sum":
                return sum(map(int, str(x))) == arg
            if pred == "xor_divisible":
                a_, b_ = arg
                return (x % a_ == 0) ^ (x % b_ == 0)
            raise ValueError(pred)
        want = Fraction(sum(1 for x in range(lo, hi + 1) if ok(x)), hi - lo + 1)
    elif kind == "spinner":
        want = Fraction(p["fav"], p["total"])
    elif kind == "weekday_letter":
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        want = Fraction(sum(1 for d in days if d.startswith(p["letter"])), 7)
    elif kind == "digit_pred":
        preds = {"lt4": lambda x: x < 4, "even": lambda x: x % 2 == 0, "gt7": lambda x: x > 7, "multiple3": lambda x: x % 3 == 0}
        want = Fraction(sum(1 for x in range(10) if preds[p["pred"]](x)), 10)
    elif kind == "coin_n":
        seqs = list(itertools.product("HT", repeat=p["n"]))
        ev = p["event"]
        if ev == "alternating":
            fav = sum(1 for s in seqs if all(s[k] != s[k+1] for k in range(len(s)-1)))
        elif ev == "exactly_heads":
            fav = sum(1 for s in seqs if s.count("H") == p["k"])
        elif ev == "at_least_heads":
            fav = sum(1 for s in seqs if s.count("H") >= p["k"])
        elif ev == "at_most_heads":
            fav = sum(1 for s in seqs if s.count("H") <= p["k"])
        else:
            raise ValueError(ev)
        want = Fraction(fav, len(seqs))
    elif kind == "two_dice":
        pairs = [(a, b) for a in range(1, 7) for b in range(1, 7)]
        ev = p["event"]; arg = p.get("arg")
        def ok(a, b):
            return {"sum": a + b == arg, "equal": a == b, "both_even": a % 2 == 0 and b % 2 == 0,
                    "both_odd": a % 2 == 1 and b % 2 == 1, "sum_even": (a + b) % 2 == 0,
                    "product_even": (a * b) % 2 == 0, "product_odd": (a * b) % 2 == 1,
                    "sum_div3": (a + b) % 3 == 0, "sum_div4": (a + b) % 4 == 0,
                    "difference": abs(a - b) == arg, "product_div6": (a * b) % 6 == 0,
                    "sum_prime": (a + b) in (2, 3, 5, 7, 11),
                    "at_least_one_six": a == 6 or b == 6,
                    "first_gt_second": a > b}[ev]
        want = Fraction(sum(1 for a, b in pairs if ok(a, b)), 36)
    elif kind == "dice_n_sum":
        total = 6 ** p["n"]; fav = 0
        for t in itertools.product(range(1, 7), repeat=p["n"]):
            if sum(t) == p["arg"]:
                fav += 1
        want = Fraction(fav, total)
    elif kind == "dice_n_exact_face":
        fav = math.comb(p["n"], p["k"]) * (5 ** (p["n"] - p["k"]))
        want = Fraction(fav, 6 ** p["n"])
    elif kind in ("draws_no_rep", "draws_with_rep"):
        counts = p["counts"]; draws = p["draws"]; ev = p["event"]; total_n = sum(counts.values())
        if kind == "draws_with_rep":
            if ev == "different_colours":
                want = Fraction(total_n ** draws - sum(v ** draws for v in counts.values()), total_n ** draws)
            else:
                want = Fraction(counts[p["target"]] ** draws, total_n ** draws)
        else:
            total = math.comb(total_n, draws)
            if ev == "both_target":
                fav = math.comb(counts[p["target"]], draws)
            elif ev == "one_each":
                cols = list(counts.values()); fav = cols[0] * cols[1]
            elif ev == "at_least_one_target":
                fav = total - math.comb(total_n - counts[p["target"]], draws)
            elif ev == "exactly_k_target":
                t = counts[p["target"]]; fav = math.comb(t, p["k"]) * math.comb(total_n - t, draws - p["k"])
            elif ev == "at_least_k_target":
                t = counts[p["target"]]; fav = sum(math.comb(t, tt) * math.comb(total_n - t, draws - tt) for tt in range(p["k"], draws + 1))
            elif ev == "all_colours":
                fav = 1
                for v in counts.values():
                    fav *= v
            elif ev == "all_same":
                fav = sum(math.comb(v, draws) for v in counts.values())
            else:
                raise ValueError(ev)
            want = Fraction(fav, total)
    elif kind == "cards_draw":
        draws = p["draws"]; ev = p["event"]; total = math.comb(52, draws)
        if ev == "both_suit":
            fav = math.comb(13, draws)
        elif ev == "both_red":
            fav = math.comb(26, draws)
        elif ev == "both_face":
            fav = math.comb(12, draws)
        elif ev == "at_least_one_ace":
            fav = total - math.comb(48, draws)
        elif ev == "ace_king":
            fav = 16
        elif ev == "exactly_k_hearts":
            fav = math.comb(13, p["k"]) * math.comb(39, draws - p["k"])
        elif ev == "exactly_k_aces":
            fav = math.comb(4, p["k"]) * math.comb(48, draws - p["k"])
        elif ev == "at_least_k_red":
            fav = sum(math.comb(26, t) * math.comb(26, draws - t) for t in range(p["k"], draws + 1))
        elif ev == "at_least_k_aces":
            fav = sum(math.comb(4, t) * math.comb(48, draws - t) for t in range(p["k"], draws + 1))
        elif ev == "all_same_suit":
            fav = 4 * math.comb(13, draws)
        else:
            raise ValueError(ev)
        want = Fraction(fav, total)
    elif kind == "cond_two_dice":
        if p.get("given_event") == "at_least_one":
            face = p["given_arg"]
            pairs = [(a, b) for a in range(1, 7) for b in range(1, 7) if a == face or b == face]
            fav = sum(1 for a, b in pairs if a + b == p["event_arg"])
        else:
            pairs = [(a, b) for a in range(1, 7) for b in range(1, 7) if a + b == p["given_arg"]]
            ev = p["event"]
            if ev == "both_even":
                fav = sum(1 for a, b in pairs if a % 2 == 0 and b % 2 == 0)
            elif ev == "at_least_one_5":
                fav = sum(1 for a, b in pairs if 5 in (a, b))
            else:
                fav = sum(1 for a, b in pairs if a == b)
        want = Fraction(fav, len(pairs))
    elif kind == "committee":
        total = math.comb(p["men"] + p["women"], p["size"])
        fav = sum(math.comb(p["women"], t) * math.comb(p["men"], p["size"] - t) for t in range(p["k"], p["size"] + 1))
        want = Fraction(fav, total)
    elif kind == "boxes_random":
        probs = [Fraction(b[p["target"]], sum(b.values())) for b in p["boxes"]]
        want = sum(probs) / len(probs)
    elif kind == "bayes_boxes":
        nums = [Fraction(1, len(p["boxes"])) * Fraction(b[p["observed"]], sum(b.values())) for b in p["boxes"]]
        want = nums[p["asked"]] / sum(nums)
    elif kind == "cond_first_ball":
        counts = p["counts"]
        remaining_target = counts[p["target"]] - (1 if p.get("first") == p["target"] else 0)
        want = Fraction(remaining_target, sum(counts.values()) - 1)
    elif kind == "cond_coin_atleast_head":
        seqs = list(itertools.product("HT", repeat=p["n"]))
        elig = [s for s in seqs if "H" in s]
        want = Fraction(sum(1 for s in elig if all(x == "H" for x in s)), len(elig))
    elif kind == "cond_range_one":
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
                return is_prime(x)
            raise ValueError(code)
        space = [x for x in range(p["lo"], p["hi"] + 1) if rp(x, p["given_pred"], p.get("given_arg"))]
        want = Fraction(sum(1 for x in space if rp(x, p["event_pred"], p.get("event_arg"))), len(space))
    elif kind == "cond_card_one":
        ranks = ["ace", "2", "3", "4", "5", "6", "7", "8", "9", "10", "jack", "queen", "king"]
        suits = ["hearts", "diamonds", "clubs", "spades"]
        deck = [(rk, su) for su in suits for rk in ranks]
        def is_face(c):
            return c[0] in ("jack", "queen", "king")
        def given_ok(c):
            g = p["given"]
            if g == "red":
                return c[1] in ("hearts", "diamonds")
            if g == "black":
                return c[1] in ("clubs", "spades")
            if g == "face":
                return is_face(c)
            if g == "heart":
                return c[1] == "hearts"
            raise ValueError(g)
        def event_ok(c):
            e = p["event"]
            if e == "face":
                return is_face(c)
            if e == "king":
                return c[0] == "king"
            if e == "ace":
                return c[0] == "ace" and c[1] == "hearts"
            raise ValueError(e)
        space = [c for c in deck if given_ok(c)]
        want = Fraction(sum(1 for c in space if event_ok(c)), len(space))
    elif kind == "two_numbers":
        pairs = list(itertools.combinations(range(p["lo"], p["hi"] + 1), 2))
        ev = p["event"]
        if ev == "product_odd":
            fav = sum(1 for a, b in pairs if (a * b) % 2 == 1)
        elif ev == "sum_even":
            fav = sum(1 for a, b in pairs if (a + b) % 2 == 0)
        else:
            fav = sum(1 for a, b in pairs if is_prime(a) and is_prime(b))
        want = Fraction(fav, len(pairs))
    elif kind == "code_distinct":
        perms = list(itertools.permutations(range(10), p["length"]))
        want = Fraction(sum(1 for q in perms if q[0] == p["first"]), len(perms))
    elif kind == "family_atleast_girl":
        seqs = list(itertools.product("BG", repeat=p["n"]))
        elig = [s for s in seqs if "G" in s]
        want = Fraction(sum(1 for s in elig if all(x == "G" for x in s)), len(elig))
    else:
        return None, f"unknown prob kind {kind}"
    try:
        got = Fraction(ans)
    except Exception:
        return False, f"unparsable prob answer {ans}"
    return got == want, f"want={want} got={got}"


def recompute(row):
    kind = row.get("_audit_kind")
    try:
        if kind == "stats":
            return recompute_stats(row)
        if kind == "probability":
            return recompute_probability(row)
        if kind == "quadrant":
            x, y = row["_params"]["x"], row["_params"]["y"]
            want = "I" if x > 0 and y > 0 else ("II" if x < 0 and y > 0 else ("III" if x < 0 and y < 0 else "IV"))
            got = row["options"][row["correct_option"]]
            return got == want, f"{want} vs {got}"
        if kind == "slope_text":
            p = row["_params"]
            want = "undefined" if p["x1"] == p["x2"] else "0"
            got = row["options"][row["correct_option"]]
            return got == want, f"{want} vs {got}"
        if kind == "axis_ratio":
            p = row["_params"]
            m_, n_ = abs(p["y1"]), abs(p["y2"])
            g = math.gcd(m_, n_)
            want = f"{m_//g}:{n_//g}"
            got = row["options"][row["correct_option"]]
            return got == want, f"{want} vs {got}"
        # expr / point default
        return recompute_expr(row)
    except Exception as e:
        return False, f"recompute exception {type(e).__name__}: {e}"


def main() -> int:
    rows = json.loads(BATCH.read_text(encoding="utf-8"))
    existing = json.loads(EXISTING.read_text(encoding="utf-8"))
    problems = []
    for i, row in enumerate(rows):
        qid = f"{row['chapter_slug']}/{row['difficulty']}#{i}"
        opts = [row["options"][k] for k in "ABCD"]
        if len(set(opts)) != 4:
            problems.append((qid, "duplicate_options", str(opts)))
        if any(not o.strip() for o in opts):
            problems.append((qid, "empty_option", str(opts)))
        if row["correct_option"] not in "ABCD":
            problems.append((qid, "bad_correct", row["correct_option"]))
        ans = row["options"][row["correct_option"]]
        if opts.count(ans) != 1:
            problems.append((qid, "answer_count", ans))
        if not re.search(r"[?.]$", row["question_text"]):
            problems.append((qid, "no_question_mark", row["question_text"][-60:]))
        text = row["question_text"] + " " + row["explanation"]
        for pat, code in [(r"\bNone\b", "template_none"), (r"\bnan\b", "template_nan"), (r"Rs\s*-", "negative_rs")]:
            if re.search(pat, text):
                problems.append((qid, code, text[:140]))
        if row.get("is_pyq") is not False:
            problems.append((qid, "pyq_flag", str(row.get("is_pyq"))))
        # independent recompute
        ok, detail = recompute(row)
        if ok is False:
            problems.append((qid, "recompute_mismatch", f"{row.get('_family')} :: {detail} :: ans={ans} :: {row['question_text'][:130]}"))
        elif ok is None:
            problems.append((qid, "recompute_unknown", f"{row.get('_family')} {detail}"))
    # duplicates vs existing + within batch
    registry = Registry(existing, semantic_threshold=0.93)
    for i, row in enumerate(rows):
        reason = registry.duplicate_reason(row["question_text"])
        if reason:
            problems.append((f"{row['chapter_slug']}#{i}", f"dup_{reason}", row["question_text"][:140]))
        registry.add(row["question_text"])
    # cross-chapter near pairs within batch (>=0.85) reported separately
    by_ch = defaultdict(list)
    for i, row in enumerate(rows):
        by_ch[row["chapter_slug"]].append((i, content_tokens(row["question_text"])))
    cross = []
    chs = list(by_ch)
    for a in range(len(chs)):
        for b in range(a + 1, len(chs)):
            for ia, ta in by_ch[chs[a]]:
                for ib, tb in by_ch[chs[b]]:
                    j = jaccard(ta, tb)
                    if j >= 0.85:
                        cross.append((chs[a], ia, chs[b], ib, round(j, 3)))
    print(f"rows={len(rows)} problems={len(problems)} cross_pairs_ge_0.85={len(cross)}")
    counts = Counter(c for _, c, _ in problems)
    for code, n in counts.most_common():
        print(f"  {code}: {n}")
        for qid, c, d in problems:
            if c == code:
                print(f"    {qid}: {d[:260]}")
                break
    for item in cross[:20]:
        print("  CROSS", item, rows[item[1]]["question_text"][:110], "||", rows[item[3]]["question_text"][:110])
    print("\ncounts by chapter/difficulty")
    for key, n in sorted(Counter((r["chapter_slug"], r["difficulty"]) for r in rows).items()):
        print(f"  {key}: {n}")
    # save full problem list next to batch
    out = OUT / "audit_problems.json"
    out.write_text(json.dumps({"problems": problems, "cross": cross}, ensure_ascii=False, indent=1), encoding="utf-8")
    hard = [p for p in problems]
    return 1 if hard else 0


if __name__ == "__main__":
    raise SystemExit(main())
