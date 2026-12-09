"""Reasoning completion generator B: mathematical-operations, series,
syllogism, dice.  Exactly NEW_QUOTAS for these four chapters.

Independent-auditor _params schemas (auditor recomputes, never trusts
correct_option; operators in params are ASCII '+', '-', '*', '/'):

mathops_subst:      {kind, numbers, operators, original_operators,
                     substitution{orig_ascii: real_ascii}, bracket:[l, r]|None,
                     translated_expression, original_expression}
                    Evaluate translated_expression (digits, + - * / ( ) only)
                    with Python precedence (= BODMAS) = answer.
mathops_interchange:{kind, numbers, operators, target,
                     swap:{type:'operators'|'numbers', indices:[i,j]},
                     distractor_swaps:[swap, ...], bracket:None}
                    Apply swap to numbers/operators, evaluate flat = target;
                    every distractor swap must NOT give target.
mathops_coded:      {kind, symbol, rule_python (in a, b), values{a, b[, c]},
                     steps:[{a, b, result}], translated_expression}
                    Evaluate rule_python / translated_expression = answer.

series_number:      {kind, terms (shown; '?' if missing), query:
                     'next'|'missing'|'wrong_term'|'wrong_replacement',
                     rule, full_terms}  full_terms recomputed from rule must
                    equal params full_terms; answer is the queried element.
                    rule types:
                      add_const{d} | diff_arith{first_diff, diff_step} |
                      mul_add{mul, add} | mul_add_cycle{steps:[[m,k],...]} |
                      mul_div_cycle{steps:[[num,den],...]} (cyclic) |
                      formula{expr in n, start_n} | diff_formula{expr in n,
                      start_n} (successive diffs are expr(start_n), ...)
series_letter:      same keys; rule types:
                      letter_diff_arith{first_diff, diff_step} (mod 26) |
                      letter_positions_diff_arith{first_diffs[3],
                        diff_steps[3]} (per-letter-position) |
                      letter_interleaved{sub_first_diffs[2], sub_diff_steps[2]}
series_alnum:       rule {type:'alnum', format:'letter_number'|'number_letter',
                     letter_first_diff, letter_diff_step, number_rule:<number
                     rule>} term = one letter + one integer, in that format.

syllogism:          {kind:'syllogism',
                     statements:[[TYPE, subj, obj], ...]  TYPE in
                       ALL/SOME/NO/SOME_NOT,
                     conclusion:[TYPE, subj, obj] (= conclusions[0]),
                     verdict:'FOLLOWS'|'DOES_NOT_FOLLOW'|'POSSIBLE'|
                       'NOT_POSSIBLE',
                     conclusions:[c1, c2], verdicts:[v1, v2],
                     conclusion_mode:'normal'|'possibility'|'either_or',
                     answer_code:...}
                    Auditor: enumerate nonempty/empty occupancy of the
                    2^n regions over the categories involved (modern logic,
                    no existential import except SOME / SOME_NOT).  Normal
                    verdict = conclusion holds in every premise-model;
                    possibility verdict = holds in some premise-model.
                    either_or: neither follows, both are possible, and the
                    pair are logical complements (ALL/SOME_NOT or SOME/NO,
                    same subj/obj).

dice:               {kind:'dice', faces:[6 labels],
                     views:[{top, front, right}, ...],
                     query:{type:'opposite'|'not_adjacent'|'adjacent_set',
                            face}}
                    Auditor: faces co-visible in a view are adjacent; if a
                    face is adjacent to 4 distinct faces the 6th is forced
                    opposite in every consistent cube assignment (also check
                    view triples are realisable by some cube rotation).
"""
from __future__ import annotations

import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reasoning_completion_common import NEW_QUOTAS, add_reason, pick3

SLUGS = ("mathematical-operations", "series", "syllogism", "dice")
DISP = {"+": "+", "-": "-", "*": "×", "/": "÷"}


def _score(diff, idx):
    return {"EASY": idx % 2, "MEDIUM": 2 + idx % 2,
            "HARD": 4 + idx % 2, "ADVANCED": 6 + idx % 3}[diff]


def _pool3(rng, pool, exclude=()):
    seen, out = [], []
    for p in pool:
        p = str(p)
        if p not in exclude and p not in seen:
            seen.append(p)
    rng.shuffle(seen)
    return seen[:3] if len(seen) >= 3 else None


def _num_distractors(rng, ans, shown=()):
    pool = [ans + d for d in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, -6, 10, -10)]
    return _pool3(rng, [str(x) for x in pool], {str(ans)} | {str(s) for s in shown})


# ---------------------------------------------------------------- math-ops
def _eval_flat(nums, ops):
    terms, addops = [nums[0]], []
    for op, n in zip(ops, nums[1:]):
        if op == "*":
            terms[-1] *= n
        elif op == "/":
            if n == 0 or terms[-1] % n:
                return None
            terms[-1] //= n
        else:
            terms.append(n); addops.append(op)
    r = terms[0]
    for op, t in zip(addops, terms[1:]):
        r = r + t if op == "+" else r - t
    return r


def _eval_expr(nums, ops, bracket=None):
    if not bracket:
        return _eval_flat(nums, ops)
    l, r = bracket
    seg = _eval_flat(nums[l:r + 1], ops[l:r])
    if seg is None:
        return None
    return _eval_flat(nums[:l] + [seg] + nums[r + 1:], ops[:l] + ops[r:])


def _expr_str(nums, ops, bracket=None, disp=False):
    m = DISP if disp else {k: k for k in DISP}
    s = ""
    for i, n in enumerate(nums):
        if bracket and i == bracket[0]:
            s += "("
        s += (" " if i else "") + str(n)
        if bracket and i == bracket[1]:
            s += ")"
        if i < len(ops):
            s += f" {m[ops[i]]} "
    return s.strip()


def _gen_subst(rng, idx, diff):
    L = {"EASY": 3, "MEDIUM": 4, "HARD": 5, "ADVANCED": 6 if idx % 3 == 0 else 5}[diff]
    oppool = "+-***++-" if diff == "EASY" else "+-*/++**--"
    for _ in range(80):
        nums = [rng.randint(2, 15) for _ in range(L)]
        real = [rng.choice(oppool) for _ in range(L - 1)]
        bracket = None
        if diff in ("HARD", "ADVANCED") and idx % 2 == 0:
            l = rng.randrange(L - 2)
            bracket = [l, l + rng.choice((1, 2))]
        val = _eval_expr(nums, real, bracket)
        if val is None or not (0 <= val <= 9999):
            continue
        present = sorted(set(real), key="+-*/".index)
        if len(present) < 1:
            continue
        a = rng.choice(present)
        others = [o for o in "+-*/" if o != a]
        b = rng.choice(others)
        subst = {a: b, b: a}                       # orig -> real
        inv = {v: k for k, v in subst.items()}
        orig = [inv.get(o, o) for o in real]
        if orig == real:
            continue
        changed = {o: subst[o] for o in sorted(set(orig), key="+-*/".index) if o in subst}
        clause = ", ".join(f"'{DISP[o]}' means '{DISP[r]}'" for o, r in changed.items())
        d3 = _num_distractors(rng, val)
        if not d3:
            continue
        text = (f"If {clause}, what is the value of "
                f"{_expr_str(nums, orig, bracket, disp=True)}?")
        expl = (f"Substituting gives {_expr_str(nums, real, bracket, disp=True)} "
                f"= {val}; hence the value is {val}.")
        params = {"kind": "mathops_subst", "numbers": nums, "operators": real,
                  "original_operators": orig, "substitution": changed,
                  "bracket": bracket,
                  "translated_expression": _expr_str(nums, real, bracket),
                  "original_expression": _expr_str(nums, orig, bracket, disp=True)}
        return text, str(val), d3, expl, "mathops_subst", params
    return None


def _gen_interchange(rng, idx, diff):
    L = {"EASY": 3, "MEDIUM": 4, "HARD": 5, "ADVANCED": 5}[diff]
    swap_type = "operators" if idx % 2 == 0 else "numbers"
    for _ in range(80):
        nums = rng.sample(range(2, 21), L)
        ops = [rng.choice("+-++**") if diff == "EASY" else rng.choice("+-*/++**")
               for _ in range(L - 1)]
        target = _eval_flat(nums, ops)
        if target is None or not (0 <= target <= 9999):
            continue
        pairs = [(i, j) for i in range(L) for j in range(i + 1, L)] if swap_type == "numbers" \
            else [(i, j) for i in range(L - 1) for j in range(i + 1, L - 1)]
        rng.shuffle(pairs)
        for (i, j) in pairs:
            if swap_type == "operators" and ops[i] == ops[j]:
                continue
            dn, do = nums[:], ops[:]
            if swap_type == "operators":
                do[i], do[j] = do[j], do[i]
            else:
                dn[i], dn[j] = dn[j], dn[i]
            shown_val = _eval_flat(dn, do)
            if shown_val is None or shown_val == target:
                continue

            def works(nn, oo):
                v = _eval_flat(nn, oo)
                return v is not None and v == target

            def applied(pi, pj):
                an, ao = dn[:], do[:]
                if swap_type == "operators":
                    ao[pi], ao[pj] = ao[pj], ao[pi]
                else:
                    an[pi], an[pj] = an[pj], an[pi]
                return an, ao

            def label(pi, pj):
                if swap_type == "operators":
                    return f"{DISP[do[pi]]} and {DISP[do[pj]]}"
                return f"{dn[pi]} and {dn[pj]}"

            ans = label(i, j)
            distr, dswaps, seen = [], [], {ans}
            cands = [(x, y) for x in range(L if swap_type == "numbers" else L - 1)
                     for y in range(x + 1, L if swap_type == "numbers" else L - 1)]
            rng.shuffle(cands)
            for (x, y) in cands:
                if (x, y) == (i, j) or label(x, y) in seen:
                    continue
                an, ao = applied(x, y)
                if works(an, ao):
                    continue
                seen.add(label(x, y)); distr.append(label(x, y))
                dswaps.append({"type": swap_type, "indices": [x, y]})
                if len(distr) == 3:
                    break
            if len(distr) < 3:
                continue
            word = "signs" if swap_type == "operators" else "numbers"
            eqn = f"{_expr_str(dn, do, disp=True)} = {target}"
            correct_eqn = f"{_expr_str(nums, ops, disp=True)} = {target}"
            text = f"Which two {word} should be interchanged to make the equation correct? {eqn}?"
            expl = (f"Interchanging {ans} gives {correct_eqn}; "
                    f"hence the correct pair is {ans}.")
            params = {"kind": "mathops_interchange", "numbers": dn, "operators": do,
                      "target": target, "bracket": None,
                      "swap": {"type": swap_type, "indices": [i, j]},
                      "distractor_swaps": dswaps}
            return text, ans, distr, expl, "mathops_interchange", params
    return None


_CODED = [
    ("@", "2*a+b", "(a × 2) + b", lambda a, b: 2 * a + b, (3, 12)),
    ("#", "(a+b)*3", "(a + b) × 3", lambda a, b: 3 * (a + b), (2, 9)),
    ("$", "3*a-b", "(a × 3) - b", lambda a, b: 3 * a - b, (4, 15)),
    ("%", "a**2+b", "(a × a) + b", lambda a, b: a * a + b, (2, 9)),
    ("&", "2*a+3*b", "(a × 2) + (b × 3)", lambda a, b: 2 * a + 3 * b, (2, 10)),
    ("~", "4*a-b", "(a × 4) - b", lambda a, b: 4 * a - b, (4, 12)),
]


def _gen_coded(rng, idx, diff):
    chained = diff in ("MEDIUM", "HARD", "ADVANCED") and idx % 2 == 1
    defs = [d for d in _CODED if d[0] not in "%"] if chained else _CODED
    sym, rule, disp_rule, fn, (lo, hi) = defs[(idx + rng.randrange(2)) % len(defs)]
    a, b = rng.randint(lo, hi), rng.randint(2, hi)
    if sym in "$~":
        b = rng.randint(2, a)
    steps = [{"a": a, "b": b, "result": fn(a, b)}]
    if chained:
        c = rng.randint(2, 9)
        ans = fn(steps[0]["result"], c)
        steps.append({"a": steps[0]["result"], "b": c, "result": ans})
        # nested translation: rule(rule(a, b), c)
        inner = re.sub(r"\ba\b", str(a), re.sub(r"\bb\b", str(b), rule))
        translated = re.sub(r"\ba\b", f"({inner})", re.sub(r"\bb\b", str(c), rule))
        text = (f"If a {sym} b = {disp_rule}, what is the value of "
                f"({a} {sym} {b}) {sym} {c}?")
        expl = (f"First, {a} {sym} {b} = {steps[0]['result']}; then applying the "
                f"rule again gives {ans}; hence the value is {ans}.")
        values = {"a": a, "b": b, "c": c}
    else:
        ans = fn(a, b)
        translated = re.sub(r"\ba\b", str(a), re.sub(r"\bb\b", str(b), rule))
        text = f"If a {sym} b = {disp_rule}, what is the value of {a} {sym} {b}?"
        expl = (f"Using a {sym} b = {disp_rule} with a = {a} and b = {b} gives "
                f"{ans}; hence the value is {ans}.")
        values = {"a": a, "b": b}
    if ans <= 0:
        return None
    d3 = _num_distractors(rng, ans)
    if not d3:
        return None
    params = {"kind": "mathops_coded", "symbol": sym, "rule_python": rule,
              "rule_display": disp_rule, "values": values, "steps": steps,
              "translated_expression": translated}
    return text, str(ans), d3, expl, "mathops_coded", params


def gen_mathops(rng, idx, diff):
    return (_gen_subst, _gen_interchange, _gen_coded)[idx % 3](rng, idx, diff)


# ------------------------------------------------------------------- series
def _num_seq(rng, idx, diff):
    """Return (full_terms, rule) for a number pattern."""
    kind = idx % 7
    n = rng.choice((5, 6)) if diff == "EASY" else rng.choice((5, 6, 6, 7))
    if kind == 0:
        s, d = rng.randint(2, 20), rng.choice((2, 3, 4, 5, -2, -3))
        if s + d * (n - 1) <= 0:
            d = abs(d)
        return [s + d * i for i in range(n)], {"type": "add_const", "d": d}
    if kind == 1:
        s, d0, st = rng.randint(2, 15), rng.choice((1, 2, 3)), rng.choice((1, 1, 2, -1))
        terms, d = [s], d0
        for _ in range(n - 1):
            terms.append(terms[-1] + d); d += st
        if min(terms) <= 0:
            return _num_seq(rng, idx + 7, diff)
        return terms, {"type": "diff_arith", "first_diff": d0, "diff_step": st}
    if kind == 2:
        s, m, k = rng.randint(2, 6), rng.choice((2, 2, 3)), rng.choice((1, 2, 3, -1, -2))
        terms = [s]
        for _ in range(n - 1):
            terms.append(m * terms[-1] + k)
        return terms, {"type": "mul_add", "mul": m, "add": k}
    if kind == 3:
        sq = rng.random() < 0.5
        s, c = rng.randint(1, 5), rng.choice((0, 1, 2, 3))
        if sq:
            terms = [(s + i) ** 2 + c for i in range(n)]
            expr = f"n**2{c:+d}" if c else "n**2"
        else:
            terms = [(s + i) ** 3 + c for i in range(n)]
            expr = f"n**3{c:+d}" if c else "n**3"
        return terms, {"type": "formula", "expr": expr, "start_n": s}
    if kind == 4:
        s, d0 = rng.randint(2, 12), rng.choice((1, 2))
        diffs = [(d0 + i) ** 2 for i in range(n - 1)]
        terms = [s]
        for d in diffs:
            terms.append(terms[-1] + d)
        return terms, {"type": "diff_formula", "expr": f"(n+{d0-1})**2", "start_n": 1}
    if kind == 5:
        steps = [[rng.choice((2, 3)), rng.choice((1, 2))],
                 [rng.choice((1, 2)), rng.choice((1, 2))]]
        s, k1, k2 = rng.randint(3, 8), steps[0][1], steps[1][1]
        m1, m2 = steps[0][0], steps[1][0]
        terms = [s]
        for i in range(n - 1):
            terms.append((m1 if i % 2 == 0 else m2) * terms[-1] + (k1 if i % 2 == 0 else k2))
        return terms, {"type": "mul_add_cycle", "steps": [[m1, k1], [m2, k2]]}
    # kind 6: multiply/divide cycle (3-step, non-degenerate), start divisible
    steps = rng.choice(([[2, 1], [3, 1], [1, 2]], [[3, 1], [1, 2], [2, 1]],
                        [[2, 1], [1, 2], [3, 1]]))
    s = 6 * rng.randint(2, 5)
    terms = [s]
    for i in range(n - 1):
        num, den = steps[i % len(steps)]
        terms.append(terms[-1] * num // den)
    return terms, {"type": "mul_div_cycle", "steps": steps}


def _letter_seq(rng, idx, diff):
    mode = idx % 3
    n = rng.choice((5, 6)) if diff == "EASY" else rng.choice((5, 6, 6))
    L = lambda i: chr(65 + i % 26)
    if mode == 0:
        s, d0, st = rng.randrange(20), rng.choice((1, 2, 3)), rng.choice((0, 0, 1))
        terms, cur, d = [], s, d0
        for _ in range(n):
            terms.append(L(cur)); cur += d; d += st
        return terms, {"type": "letter_diff_arith", "first_diff": d0, "diff_step": st}
    if mode == 1:
        starts = [rng.randrange(18) for _ in range(3)]
        gaps = [rng.choice((1, 2, 3)) for _ in range(3)]
        steps = [rng.choice((0, 0, 1)) for _ in range(3)]
        terms = []
        for t in range(n):
            terms.append("".join(L(starts[p] + gaps[p] * t + steps[p] * t * (t - 1) // 2)
                                 for p in range(3)))
        return terms, {"type": "letter_positions_diff_arith",
                       "first_diffs": gaps, "diff_steps": steps}
    starts = [rng.randrange(18), rng.randrange(18)]
    gaps = [rng.choice((1, 2, 3)), rng.choice((1, 2, 4))]
    steps = [0, 0]
    terms, cur = [], starts[:]
    cnt = [0, 0]
    for t in range(n):
        p = t % 2
        terms.append(L(cur[p])); cur[p] += gaps[p]; cnt[p] += 1
    return terms, {"type": "letter_interleaved",
                   "sub_first_diffs": gaps, "sub_diff_steps": steps}


def _alnum_seq(rng, idx, diff):
    n = 5
    g, gst = rng.choice((1, 2)), rng.choice((0, 1))
    s = rng.randrange(16)
    letters, cur, d = [], s, g
    for _ in range(n + 1):
        letters.append(chr(65 + cur % 26)); cur += d; d += gst
    nkind = idx % 3
    if nkind == 0:
        ns, nd = rng.randint(1, 6), rng.choice((1, 2, 3))
        nums = [ns + nd * i for i in range(n + 1)]
        nrule = {"type": "add_const", "d": nd}
    elif nkind == 1:
        ns = rng.randint(1, 4)
        nums = [(ns + i) ** 2 for i in range(n + 1)]
        nrule = {"type": "formula", "expr": "n**2", "start_n": ns}
    else:
        ns, nm, nk = rng.randint(1, 3), 2, rng.choice((0, 1, 2))
        nums = [ns]
        for _ in range(n):
            nums.append(nm * nums[-1] + nk)
        nrule = {"type": "mul_add", "mul": nm, "add": nk}
    fmt = "letter_number" if idx % 2 == 0 else "number_letter"
    terms = [f"{L}{v}" if fmt == "letter_number" else f"{v}{L}"
             for L, v in zip(letters, nums)]
    rule = {"type": "alnum", "format": fmt, "letter_first_diff": g,
            "letter_diff_step": gst, "number_rule": nrule}
    return terms, rule


def gen_series(rng, idx, diff):
    # slot = idx % 10: 4 alphanumeric, 2/6 letter, 7/8 missing, 9 wrong (H/A)
    slot = idx % 10
    fam_kind = "series_number"
    if slot == 4 or (slot == 9 and diff in ("EASY", "MEDIUM")):      # alphanumeric
        full, rule = _alnum_seq(rng, idx, diff)
        fam_kind = "series_alnum"
        shown, query = full[:-1], "next"
        ans = full[-1]
        shown_str = ", ".join(shown)
        text = f"What is the next term in the series {shown_str}, ??"
        # vary distractors: shift letter or number
        pool = []
        m = re.match(r"^([A-Z])(\d+)$", ans)
        if m:
            L, v = m.group(1), int(m.group(2))
        else:
            m = re.match(r"^(\d+)([A-Z])$", ans)
            v, L = int(m.group(1)), m.group(2)
        for dl, dv in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 2), (2, 0)):
            nl = chr(65 + (ord(L) - 65 + dl) % 26)
            pool.append(f"{nl}{v + dv}" if rule["format"] == "letter_number"
                        else f"{v + dv}{nl}")
        d3 = _pool3(rng, pool, {ans})
        if not d3:
            return None
        params = {"kind": fam_kind, "terms": shown, "query": query, "rule": rule,
                  "full_terms": full}
        expl = f"The letters advance by the stated gap and the numbers follow their rule, giving {ans}; hence the next term is {ans}."
        return text, ans, d3, expl, fam_kind, params

    if slot in (2, 6):
        full, rule = _letter_seq(rng, idx, diff)
        fam_kind = "series_letter"
    else:
        full, rule = _num_seq(rng, idx, diff)
        fam_kind = "series_number"

    is_num = fam_kind == "series_number"
    query_kind = slot
    if diff == "EASY":
        query_kind = 0  # next only
    if query_kind in (7, 8) and not (query_kind == 8 and diff == "ADVANCED") and is_num:   # missing middle
        h = rng.randrange(1, len(full) - 1)
        shown = full[:h] + ["?"] + full[h + 1:]
        ans = str(full[h])
        d3 = _num_distractors(rng, full[h], {v for v in full if v != full[h]})
        if not d3:
            return None
        text = f"Find the missing term in the series {', '.join(map(str, shown))}?"
        expl = f"Following the pattern, the term in place of ? is {ans}; hence the missing term is {ans}."
        params = {"kind": fam_kind, "terms": shown, "query": "missing",
                  "missing_index": h, "rule": rule, "full_terms": full}
        return text, ans, d3, expl, fam_kind, params
    if (query_kind == 9 and diff in ("HARD", "ADVANCED") or
            query_kind == 8 and diff == "ADVANCED") and is_num:
        h = rng.randrange(1, len(full) - 1)
        delta = rng.choice((2, 3, -2, 4))
        wrong = full[h] + delta
        shown = full[:h] + [wrong] + full[h + 1:]
        if rng.random() < 0.5:
            ans = str(full[h])
            d3 = _num_distractors(rng, full[h], set(shown))
            if not d3:
                return None
            text = (f"What should come in place of {wrong} in the series "
                    f"{', '.join(map(str, shown))}?")
            expl = f"The correct term in that position is {ans}; hence the answer is {ans}."
            params = {"kind": fam_kind, "terms": shown, "query": "wrong_replacement",
                      "wrong_index": h, "rule": rule, "full_terms": full}
        else:
            ans = str(wrong)
            d3 = _pool3(rng, [str(v) for v in shown if v != wrong])
            if not d3:
                return None
            text = f"Find the wrong term in the series {', '.join(map(str, shown))}?"
            expl = f"The term {ans} breaks the pattern (it should be {full[h]}); hence the wrong term is {ans}."
            params = {"kind": fam_kind, "terms": shown, "query": "wrong_term",
                      "wrong_index": h, "rule": rule, "full_terms": full}
        return text, ans, d3, expl, fam_kind, params

    # next-term question
    shown, ans_v = full[:-1], full[-1]
    ans = str(ans_v)
    if is_num:
        d3 = _num_distractors(rng, ans_v, set(shown))
    elif len(ans) == 1:
        pool = [chr(65 + (ord(ans) - 65 + d) % 26) for d in (-2, -1, 1, 2, 3, -3)]
        d3 = _pool3(rng, pool, {ans})
    else:
        pool = []
        for p in range(len(ans)):
            for d in (-1, 1, 2):
                pool.append(ans[:p] + chr(65 + (ord(ans[p]) - 65 + d) % 26) + ans[p + 1:])
        d3 = _pool3(rng, pool, {ans})
    if not d3:
        return None
    text = f"What is the next term in the series {', '.join(map(str, shown))}, ??"
    text = text.replace("??", "?")
    expl = f"Following the pattern of the series, the next term is {ans}; hence the answer is {ans}."
    params = {"kind": fam_kind, "terms": shown, "query": "next",
              "rule": rule, "full_terms": full}
    return text, ans, d3, expl, fam_kind, params


# ---------------------------------------------------------------- syllogism
def _stmt(code):
    # codes: ALLxy SOMExy NOxy SNxy with x,y digits
    m = re.match(r"^(ALL|SOME|NO|SN)(\d)(\d)$", code)
    return [ {"ALL": "ALL", "SOME": "SOME", "NO": "NO", "SN": "SOME_NOT"}[m.group(1)],
             int(m.group(2)), int(m.group(3)) ]


def _syll_pool(premises, conclusions, mode):
    return ([_stmt(c) for c in premises], [_stmt(c) for c in conclusions], mode)


_TEMPLATES = [
    _syll_pool(["ALL01", "ALL12"], ["ALL02", "SOME02"], "normal"),
    _syll_pool(["SOME01", "ALL12"], ["SOME02", "ALL02"], "normal"),
    _syll_pool(["ALL01", "NO12"], ["NO02", "SOME02"], "normal"),
    _syll_pool(["NO01", "ALL20"], ["NO21", "SOME21"], "normal"),
    _syll_pool(["SOME01", "NO12"], ["SN02", "SOME02"], "normal"),
    _syll_pool(["ALL01", "SOME12"], ["SOME02", "SN02"], "either_or"),
    _syll_pool(["SOME01", "SOME12"], ["ALL02", "SN02"], "either_or"),
    _syll_pool(["SOME01", "SOME21"], ["SOME02", "ALL02"], "normal"),
    _syll_pool(["ALL01", "ALL21"], ["ALL02", "SOME02"], "normal"),
    _syll_pool(["NO01", "SOME12"], ["SN20", "SOME20"], "normal"),
    _syll_pool(["ALL01", "ALL12", "SOME10"], ["SOME02", "NO02"], "normal"),
    _syll_pool(["SOME01", "ALL12", "NO20"], ["SN02", "SOME02"], "normal"),
    _syll_pool(["ALL01", "NO12", "SOME10"], ["NO02", "SN02"], "normal"),
    _syll_pool(["SOME01", "NO12", "ALL20"], ["SOME21", "ALL21"], "normal"),
    _syll_pool(["SOME01", "ALL12"], ["ALL02", "NO02"], "possibility"),
    _syll_pool(["SOME01", "NO12"], ["ALL02", "NO02"], "possibility"),
    _syll_pool(["ALL01", "NO12"], ["ALL20", "SOME20"], "possibility"),
    _syll_pool(["NO01", "ALL12"], ["SN02", "ALL02"], "possibility"),
    _syll_pool(["SOME01"], ["ALL01", "SN01"], "either_or"),
    _syll_pool(["ALL01", "SOME12", "ALL20"], ["ALL02", "SOME02"], "normal"),
    _syll_pool(["NO01", "NO12"], ["NO02", "SOME02"], "normal"),
    _syll_pool(["SOME01", "ALL12"], ["ALL02", "SN02"], "either_or"),
]

_NOUNS = ["pens", "books", "chairs", "tables", "dogs", "cats", "birds",
          "flowers", "trees", "cars", "buses", "phones", "laptops", "cups",
          "plates", "shirts", "shoes", "hats", "keys", "locks", "bells",
          "watches", "lamps", "mirrors"]


def _holds(stmt, occ, cats):
    (t, s, o) = stmt
    si, oi = cats.index(s), cats.index(o)
    for region, present in enumerate(occ):
        if not present:
            continue
        ins, ino = (region >> si) & 1, (region >> oi) & 1
        if t == "ALL" and ins and not ino:
            return False
        if t == "NO" and ins and ino:
            return False
    if t == "ALL":
        return True
    if t == "NO":
        return True
    if t == "SOME":
        return any(occ[r] and (r >> si) & 1 and (r >> oi) & 1 for r in range(len(occ)))
    return any(occ[r] and (r >> si) & 1 and not (r >> oi) & 1 for r in range(len(occ)))


def _syll_verdicts(statements, conclusions, mode):
    cats = sorted({x for st in statements + conclusions for x in st[1:]})
    nreg = 1 << len(cats)
    prem_models = []
    for bits in range(1 << nreg):
        occ = tuple((bits >> r) & 1 for r in range(nreg))
        if all(_holds(s, occ, cats) for s in statements):
            prem_models.append(occ)
    if not prem_models:
        return None
    if mode == "possibility":
        return [("POSSIBLE" if any(_holds(c, o, cats) for o in prem_models) else "NOT_POSSIBLE")
                for c in conclusions], prem_models
    out = []
    for c in conclusions:
        out.append("FOLLOWS" if all(_holds(c, o, cats) for o in prem_models)
                   else "DOES_NOT_FOLLOW")
    return out, prem_models


def _render(stmt):
    t, s, o = stmt
    return {"ALL": f"All {s} are {o}", "SOME": f"Some {s} are {o}",
            "NO": f"No {s} are {o}", "SOME_NOT": f"Some {s} are not {o}"}[t]


def _render_poss(stmt):
    t, s, o = stmt
    core = {"ALL": f"All {s} being {o}", "SOME": f"Some {s} being {o}",
            "NO": f"No {s} being {o}", "SOME_NOT": f"Some {s} not being {o}"}[t]
    return core + " is a possibility"


def _complement(c1, c2):
    pairs = {("ALL", "SOME_NOT"), ("SOME_NOT", "ALL"), ("SOME", "NO"), ("NO", "SOME")}
    return (c1[0], c2[0]) in pairs and c1[1:] == c2[1:]


def gen_syllogism(rng, idx, diff):
    # difficulty-weighted template choice
    if diff == "EASY":
        cand = [t for t in _TEMPLATES if len(t[0]) <= 2 and t[2] == "normal"]
    elif diff == "MEDIUM":
        cand = [t for t in _TEMPLATES if t[2] in ("normal", "either_or")]
    else:
        cand = _TEMPLATES
    _off = {"EASY": 0, "MEDIUM": 5, "HARD": 11, "ADVANCED": 17}[diff]
    prem_t, conc_t, mode = cand[(idx + _off) % len(cand)]
    names = rng.sample(_NOUNS, 3)

    def conv(st):
        return [st[0], names[st[1]], names[st[2]]]
    statements = [conv(s) for s in prem_t]
    conclusions = [conv(c) for c in conc_t]
    if idx % 3 == 2:
        conclusions = conclusions[::-1]
    res = _syll_verdicts(statements, conclusions, mode)
    if res is None:
        return None
    verdicts, _models = res
    if mode == "either_or":
        if verdicts != ["DOES_NOT_FOLLOW", "DOES_NOT_FOLLOW"] or not _complement(*conclusions):
            return None
        # both must be possible under premises for a genuine either-or
        poss, _ = _syll_verdicts(statements, conclusions, "possibility")
        if poss != ["POSSIBLE", "POSSIBLE"]:
            return None
        ans = "Either I or II follows"
        options = ["Only I follows", "Only II follows", "Both I and II follow", ans]
        expl = (f"Neither conclusion follows on its own, but the two are complementary, "
                f"so {ans}.")
        answer_code = "either_or"
    elif mode == "possibility":
        code = {(1, 1): 2, (0, 0): 3, (1, 0): 0, (0, 1): 1}
        flags = [v == "POSSIBLE" for v in verdicts]
        options = ["Only I is possible", "Only II is possible",
                   "Both I and II are possible", "Neither I nor II is possible"]
        ans = options[code[(int(flags[0]), int(flags[1]))]]
        expl = (f"Conclusion I {'is' if flags[0] else 'is not'} a possibility and "
                f"Conclusion II {'is' if flags[1] else 'is not'} a possibility; "
                f"hence {ans}.")
        answer_code = ["only_i", "only_ii", "both", "neither"][options.index(ans)]
    else:
        if (verdicts == ["DOES_NOT_FOLLOW"] * 2) and _complement(*conclusions):
            return None          # would be either-or, not "neither"
        flags = [v == "FOLLOWS" for v in verdicts]
        options = ["Only I follows", "Only II follows",
                   "Both I and II follow", "Neither I nor II follows"]
        code = {(1, 1): 2, (0, 0): 3, (1, 0): 0, (0, 1): 1}
        ans = options[code[(int(flags[0]), int(flags[1]))]]
        expl = (f"Conclusion I {'follows' if flags[0] else 'does not follow'} and "
                f"Conclusion II {'follows' if flags[1] else 'does not follow'}; "
                f"hence {ans}.")
        answer_code = ["only_i", "only_ii", "both", "neither"][options.index(ans)]
    distr = [o for o in options if o != ans]
    render = _render_poss if mode == "possibility" else _render
    text = ("Statements: " + ". ".join(_render(s) for s in statements) + ". " +
            "Conclusions: I. " + render(conclusions[0]) + ". II. " +
            render(conclusions[1]) + ", Which conclusion(s) follow?")
    if mode == "possibility":
        text = text.replace("Which conclusion(s) follow?", "Which conclusion(s) is/are possible?")
    params = {"kind": "syllogism", "statements": statements,
              "conclusion": conclusions[0], "verdict": verdicts[0],
              "conclusions": conclusions, "verdicts": verdicts,
              "conclusion_mode": mode, "answer_code": answer_code}
    return text, ans, distr, expl, f"syllogism_{mode}", params


# ---------------------------------------------------------------------- dice
def _rot_yaw(d):
    return {"top": d["top"], "bottom": d["bottom"], "front": d["left"],
            "right": d["front"], "back": d["right"], "left": d["back"]}


def _rot_pitch(d):
    return {"right": d["right"], "left": d["left"], "top": d["front"],
            "front": d["bottom"], "bottom": d["back"], "back": d["top"]}


def _rot_roll(d):
    return {"front": d["front"], "back": d["back"], "top": d["right"],
            "right": d["bottom"], "bottom": d["left"], "left": d["top"]}


_ROTS = [_rot_yaw, _rot_pitch, _rot_roll]


def _cube_views(rng, faces, target):
    init = {"top": faces[0], "bottom": faces[1], "front": faces[2],
            "back": faces[3], "right": faces[4], "left": faces[5]}
    cube, allv = init, []
    for _ in range(80):
        for _ in range(rng.randint(1, 3)):
            cube = rng.choice(_ROTS)(cube)
        v = {"top": cube["top"], "front": cube["front"], "right": cube["right"]}
        if target in v.values() and v not in allv:
            allv.append(v)
    rng.shuffle(allv)
    views, neigh = [], set()
    while len(views) < 3 and len(neigh) < 4:
        best, bestgain = None, 0
        for v in allv:
            if v in views:
                continue
            gain = len({x for x in v.values() if x != target} - neigh)
            if gain > bestgain:
                best, bestgain = v, gain
        if best is None or bestgain == 0:
            break
        views.append(best)
        neigh |= {x for x in best.values() if x != target}
    return views, neigh


def gen_dice(rng, idx, diff):
    pool_type = idx % 4
    if pool_type == 0:
        faces = rng.sample("ABCDEFGHJKLMNPQRSTUVWXYZ", 6)
    elif pool_type == 1:
        faces = [str(x) for x in rng.sample(range(1, 10), 6)]
    elif pool_type == 2:
        faces = rng.sample("KLMNPRSTVWXYZ", 6)
    else:
        faces = rng.sample("ABCDEFGHJKLMNPQRSTUVWXYZ", 6)
    rng.shuffle(faces)
    target = faces[rng.randrange(6)]
    views, neigh = _cube_views(rng, faces, target)
    if len(neigh) != 4 or len(views) < 2:
        return None
    opp = [f for f in faces if f != target and f not in neigh][0]
    if diff in ("HARD", "ADVANCED") and idx % 3 == 2:
        qtype = "adjacent_set"
    elif idx % 4 == 3:
        qtype = "not_adjacent"
    else:
        qtype = "opposite"
    vtext = " ".join(
        f"Position {i + 1}: top = {v['top']}, front = {v['front']}, right = {v['right']}."
        for i, v in enumerate(views))
    neigh_sorted = sorted(neigh)
    if qtype == "adjacent_set":
        ans = ", ".join(neigh_sorted)
        distr_pool = []
        for omitted in neigh_sorted:
            distr_pool.append(", ".join(sorted((neigh - {omitted}) | {opp})))
        d3 = _pool3(rng, distr_pool, {ans})
        if not d3:
            return None
        text = f"{vtext} Which faces are adjacent to {target}?"
        expl = (f"In the views {target} is seen with {', '.join(neigh_sorted)}, so the "
                f"faces adjacent to {target} are {ans}; this gives {ans}.")
        family = "dice_adjacent"
    elif qtype == "not_adjacent":
        ans = opp
        d3 = _pool3(rng, neigh_sorted, {ans}) or pick3(rng, neigh_sorted[:], exclude=(ans,))
        if not d3:
            return None
        text = f"{vtext} Which face is NOT adjacent to {target}?"
        expl = (f"{target} is seen with {', '.join(neigh_sorted)} in the views, so the "
                f"only face not adjacent to {target} is {ans}; this gives {ans}.")
        family = "dice_not_adjacent"
    else:
        ans = opp
        d3 = _pool3(rng, neigh_sorted, {ans}) or pick3(rng, neigh_sorted[:], exclude=(ans,))
        if not d3:
            return None
        text = f"{vtext} Which face is opposite {target}?"
        expl = (f"{target} is adjacent to {', '.join(neigh_sorted)} in the views, so the "
                f"remaining face opposite {target} is {ans}; this gives {ans}.")
        family = "dice_opposite"
    params = {"kind": "dice", "faces": faces, "views": views,
              "query": {"type": qtype, "face": target}}
    return text, ans, d3, expl, family, params


# -------------------------------------------------------------------- build
_GEN = {"mathematical-operations": gen_mathops, "series": gen_series,
        "syllogism": gen_syllogism, "dice": gen_dice}


def build():
    cands = []
    for si, slug in enumerate(SLUGS):
        quotas = NEW_QUOTAS[slug]
        seen_texts = set()
        for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
            rng = random.Random(20261209 + si * 100003 + len(cands))
            made = 0
            idx = 0
            while made < quotas[diff]:
                out = _GEN[slug](rng, idx, diff)
                idx += 1
                if out is None:
                    if idx > 5000:
                        raise RuntimeError(f"stuck generating {slug}/{diff}")
                    continue
                text, ans, distr, expl, family, params = out
                norm = " ".join(text.strip().split())
                if norm in seen_texts:
                    continue
                before = len(cands)
                row = add_reason(cands, slug, diff, text, ans, distr, expl,
                                 family, params=params, rng=rng,
                                 score=_score(diff, made))
                if row is None or len(cands) == before:
                    continue
                seen_texts.add(norm)
                made += 1
    return cands


def _main():
    cands = build()
    from collections import Counter
    texts = [c["question_text"] for c in cands]
    assert len(texts) == len(set(texts)), "duplicate texts"
    for c in cands:
        opts = list(c["options"].values())
        assert len(set(opts)) == 4, c
        ans = c["options"][c["correct_option"]]
        assert ans in c["explanation"], c
        assert c["_params"].get("kind"), c
        lo, hi = {"EASY": (0, 1), "MEDIUM": (2, 3), "HARD": (4, 5),
                  "ADVANCED": (6, 99)}[c["difficulty"]]
        assert lo <= c["_score"] <= hi, c
    for slug in SLUGS:
        got = Counter(c["difficulty"] for c in cands if c["chapter_slug"] == slug)
        for d, want in NEW_QUOTAS[slug].items():
            assert got[d] == want, (slug, d, got[d], want)
        fams = Counter(c["_family"] for c in cands if c["chapter_slug"] == slug)
        print(slug, dict(got), "total", sum(got.values()), dict(fams))
    print("TOTAL", len(cands))


if __name__ == "__main__":
    _main()
