"""Reasoning generators A: coding-decoding, alphanumerical, analogy, classification.

Original SSC-style items. Every row carries `_params` with a `kind` plus enough
structured data (inputs, rule parameters, answer) for an independent auditor in
a separate module to recompute the answer without trusting correct_option.
"""
from __future__ import annotations

import random

from reasoning_completion_common import NEW_QUOTAS, add_reason, pick3

SLUGS = ("coding-decoding", "alphanumerical-test", "analogy", "classification")
NAMES = ["Aarav", "Meera", "Rohan", "Priya", "Kabir", "Ananya", "Vikram", "Sneha",
         "Arjun", "Divya", "Ravi", "Kavita", "Nikhil", "Isha", "Manoj", "Reema",
         "Aditya", "Pooja", "Karan", "Lata"]
PLACES = ["coaching classroom", "library desk", "mock-test hall", "study room",
          "revision notebook", "practice sheet"]
SCORE = {"EASY": 0, "MEDIUM": 2, "HARD": 4, "ADVANCED": 6}
VOWELS = set("AEIOU")


def ctx(rng, i):
    if i % 3 == 0:
        return f"{NAMES[(i * 3 + 1) % len(NAMES)]} at the {PLACES[i % len(PLACES)]} asks: "
    if i % 3 == 1:
        return "In a practice set: "
    return ""


def clean3(ans, variants):
    out = []
    for v in variants:
        v = str(v)
        if v and v != ans and v not in out:
            out.append(v)
        if len(out) == 3:
            break
    return out


def num_distractors(ans, steps=(1, 2, -1, 3, -2, 4)):
    out = []
    for s in steps:
        v = ans + s
        if v >= 0 and v != ans and v not in out:
            out.append(v)
        if len(out) == 3:
            break
    return [str(x) for x in out]


# ---------------------------------------------------------------- word banks
WORDS = ["APPLE", "ORANGE", "MANGO", "GUAVA", "PEACH", "LEMON", "BANANA", "CHERRY",
         "PAPAYA", "LICHI", "FIGS", "DATES", "TABLE", "CHAIR", "WINDOW", "DOOR",
         "BASKET", "PENCIL", "ERASER", "CANDLE", "MIRROR", "HAMMER", "SAILOR",
         "FARMER", "DOCTOR", "TEACHER", "WRITER", "SINGER", "PILOT", "RIVER",
         "MOUNTAIN", "DESERT", "ISLAND", "FOREST", "VALLEY", "GARDEN", "MARKET",
         "STATION", "BRIDGE", "CASTLE", "TEMPLE", "SCHOOL", "HOSPITAL", "AIRPORT",
         "COTTAGE", "CINEMA", "THEATRE", "COMPASS", "LANTERN", "SPECTACLE",
         "UMBRELLA", "BACKPACK", "NOTEBOOK", "KEYBOARD", "TELEPHONE", "CAMERA",
         "VIOLIN", "GUITAR", "TRUMPET", "DRUMMER", "PAINTER", "CARPENTER",
         "PLUMBER", "TAILOR", "BAKER", "WATCHMAN", "FISHERMAN", "CARTOON",
         "ELEPHANT", "KANGAROO", "OCTOPUS", "PENGUIN", "DOLPHIN", "GIRAFFE",
         "JAGUAR", "LEOPARD", "MONKEY", "RABBIT", "TURTLE", "ZEBRA", "FALCON",
         "OTTER", "BEAVER", "BADGER", "COUGAR", "MOLE", "VOLE"]


def shift_word(w, n):
    return "".join(chr((ord(c) - 65 + n) % 26 + 65) if "A" <= c <= "Z" else c for c in w)


def atbash(w):
    return "".join(chr(26 - (ord(c) - 65) + 64) if "A" <= c <= "Z" else c for c in w)


def positional_shift(w, start, step):
    return "".join(chr((ord(c) - 65 + start + i * step) % 26 + 65) if "A" <= c <= "Z" else c
                   for i, c in enumerate(w))


def vowel_cons_shift(w, vs, cs):
    out = []
    for c in w:
        if "A" <= c <= "Z":
            n = vs if c in VOWELS else cs
            out.append(chr((ord(c) - 65 + n) % 26 + 65))
        else:
            out.append(c)
    return "".join(out)


def middle_shift(w, n):
    if len(w) % 2 == 0:
        return w
    m = len(w) // 2
    return w[:m] + shift_word(w[m], n) + w[m + 1:]


VOWEL_CYCLE = {"A": "E", "E": "I", "I": "O", "O": "U", "U": "A"}


def vowel_cycle(w):
    return "".join(VOWEL_CYCLE.get(c, c) for c in w)


def pos_sum(w):
    return sum(ord(c) - 64 for c in w if "A" <= c <= "Z")


def number_code(w, mode):
    vals = [ord(c) - 64 for c in w]
    if mode == "sum":
        return sum(vals)
    if mode == "sum_plus_len":
        return sum(vals) + len(vals)
    if mode == "sum_minus_len":
        return sum(vals) - len(vals)
    if mode == "first_plus_last":
        return vals[0] + vals[-1]
    if mode == "first_times_last":
        return vals[0] * vals[-1]
    if mode == "sum_of_squares_first_last":
        return vals[0] ** 2 + vals[-1] ** 2
    raise ValueError(mode)


# ---------------------------------------------------------------- coding
def _code_spec(rng, pat, diff):
    """Return (text, answer, distractors, expl, family, params) or None to retry."""
    for _ in range(60):
        ex = rng.choice(WORDS)
        tg = rng.choice(WORDS)
        if tg == ex or len(tg) < 3:
            continue
        ex2 = rng.choice(WORDS)
        if ex2 in (ex, tg):
            ex2 = rng.choice(WORDS)
        if pat == "shift":
            n = rng.choice([1, 2, 3, 4, 5, -1, -2, -3, -4])
            ans = shift_word(tg, n)
            d = clean3(ans, [shift_word(tg, n + 1), shift_word(tg, n - 1), shift_word(tg, n + 2)])
            wdir = "forward" if n > 0 else "backward"
            text = (f"If {ex} is coded as {shift_word(ex, n)}, how will {tg} be coded "
                    f"when each letter is moved {abs(n)} place(s) {wdir} in the alphabet?")
            expl = (f"Each letter of {ex} moves {abs(n)} place(s) {wdir} to give {shift_word(ex, n)}; "
                    f"applying the same shift to {tg} gives {ans}.")
            return text, ans, d, expl, "code_shift", {
                "kind": "code_shift", "word": tg, "example_word": ex,
                "example_code": shift_word(ex, n), "shift": n, "answer": ans}
        if pat == "atbash":
            ans = atbash(tg)
            d = clean3(ans, [shift_word(ans, 1), shift_word(ans, -1), tg[::-1], shift_word(ans, 2)])
            text = (f"If {ex} is coded as {atbash(ex)} by replacing each letter with the letter "
                    f"equally distant from the other end of the alphabet, how will {tg} be coded?")
            expl = (f"Under the reverse-alphabet (A-Z, B-Y, ...) rule {ex} becomes {atbash(ex)}; "
                    f"the same rule turns {tg} into {ans}.")
            return text, ans, d, expl, "code_atbash", {
                "kind": "code_atbash", "word": tg, "example_word": ex,
                "example_code": atbash(ex), "answer": ans}
        if pat == "reverse":
            ans = tg[::-1]
            d = clean3(ans, [shift_word(ans, 1), shift_word(ans, -1), tg, ans[1:] + ans[:1]])
            text = (f"If {ex} is coded as {ex[::-1]}, how will {tg} be coded "
                    f"in the same code?")
            expl = (f"The code reverses the letter order: {ex} becomes {ex[::-1]}, "
                    f"so {tg} becomes {ans}.")
            return text, ans, d, expl, "code_reverse", {
                "kind": "code_reverse", "word": tg, "example_word": ex,
                "example_code": ex[::-1], "answer": ans}
        if pat == "middle":
            odd = [w for w in WORDS if len(w) % 2 == 1 and len(w) >= 5]
            ex = rng.choice(odd); tg = rng.choice(odd)
            if tg == ex:
                continue
            ex2 = rng.choice(odd)
            n = rng.choice([1, 2, 3, -2])
            ans = middle_shift(tg, n)
            d = clean3(ans, [middle_shift(tg, n + 1), middle_shift(tg, n - 1), tg])
            text = (f"In a code, {ex} is written as {middle_shift(ex, n)} and {ex2} as "
                    f"{middle_shift(ex2, n)}. How will {tg} be written:")
            expl = (f"Only the middle letter moves {n} place(s): {ex} gives {middle_shift(ex, n)}; "
                    f"for {tg} the middle letter moves to give {ans}.")
            return text, ans, d, expl, "code_mixed_middle", {
                "kind": "code_mixed", "subtype": "middle_letter_shift", "word": tg,
                "examples": [[ex, middle_shift(ex, n)], [ex2, middle_shift(ex2, n)]],
                "position": "middle", "shift": n, "answer": ans}
        if pat == "vowel_cons":
            vs, cs = rng.choice([(1, -1), (2, -1), (-1, 2), (1, 2), (2, 1), (-2, 1)])
            if not any(c in VOWELS for c in tg) or not any(c not in VOWELS for c in tg):
                continue
            ans = vowel_cons_shift(tg, vs, cs)
            d = clean3(ans, [vowel_cons_shift(tg, cs, vs), shift_word(tg, vs),
                             vowel_cons_shift(tg, vs, 0), vowel_cons_shift(tg, 0, cs)])
            text = (f"If {ex} is coded as {vowel_cons_shift(ex, vs, cs)} and {ex2} as "
                    f"{vowel_cons_shift(ex2, vs, cs)}, how will {tg} be coded:")
            expl = (f"Vowels move {vs:+d} and consonants move {cs:+d} (examples {ex} and {ex2}); "
                    f"applying both shifts to {tg} gives {ans}.")
            return text, ans, d, expl, "code_mixed_vowel_cons", {
                "kind": "code_mixed", "subtype": "vowel_consonant_shift", "word": tg,
                "examples": [[ex, vowel_cons_shift(ex, vs, cs)], [ex2, vowel_cons_shift(ex2, vs, cs)]],
                "vowel_shift": vs, "consonant_shift": cs, "answer": ans}
        if pat == "positional":
            start, step = rng.choice([(1, 1), (2, 1), (1, 2), (0, 1), (3, 1), (2, 2)])
            ans = positional_shift(tg, start, step)
            d = clean3(ans, [positional_shift(tg, start + 1, step), positional_shift(tg, start, step + 1),
                             shift_word(tg, start)])
            text = (f"If {ex} is coded as {positional_shift(ex, start, step)} and {ex2} as "
                    f"{positional_shift(ex2, start, step)}, how will {tg} be coded:")
            expl = (f"Letter shifts increase by position (first {start:+d}, then {step:+d} more each "
                    f"step), as in {ex}; applying them to {tg} gives {ans}.")
            return text, ans, d, expl, "code_mixed_positional", {
                "kind": "code_mixed", "subtype": "positional_shift", "word": tg,
                "examples": [[ex, positional_shift(ex, start, step)],
                             [ex2, positional_shift(ex2, start, step)]],
                "start_shift": start, "step": step, "answer": ans}
        if pat == "substitution":
            ans = vowel_cycle(tg)
            d = clean3(ans, [shift_word(tg, 1), vowel_cons_shift(tg, 1, 0), shift_word(tg, -1)])
            text = (f"In a fixed substitution code vowels cycle A-E-I-O-U-A while consonants stay "
                    f"unchanged: {ex} is coded as {vowel_cycle(ex)}. How will {tg} be coded:")
            expl = (f"Replacing each vowel by the next in A-E-I-O-U-A turns {ex} into "
                    f"{vowel_cycle(ex)}; the same substitution turns {tg} into {ans}.")
            return text, ans, d, expl, "code_mixed_substitution", {
                "kind": "code_mixed", "subtype": "vowel_cycle_substitution", "word": tg,
                "example_word": ex, "example_code": vowel_cycle(ex),
                "mapping": VOWEL_CYCLE, "answer": ans}
        if pat == "number_sum":
            mode = rng.choice(["sum", "sum", "sum_plus_len", "sum_minus_len",
                               "first_plus_last", "first_times_last"])
            if diff == "ADVANCED":
                mode = rng.choice(["first_times_last", "sum_of_squares_first_last", "sum_plus_len"])
            ec = number_code(ex, mode); ans_v = number_code(tg, mode); ans = str(ans_v)
            d = num_distractors(ans_v, (1, -1, 2, len(tg), -len(tg)))
            mode_txt = {"sum": "sum of the letter positions (A=1,..,Z=26)",
                        "sum_plus_len": "sum of letter positions plus the number of letters",
                        "sum_minus_len": "sum of letter positions minus the number of letters",
                        "first_plus_last": "sum of the positions of the first and last letters",
                        "first_times_last": "product of the positions of the first and last letters",
                        "sum_of_squares_first_last": "sum of squares of the positions of the first and last letters"}[mode]
            text = (f"If {ex} is coded as {ec} using the {mode_txt}, what is the code for {tg}:")
            expl = (f"Using {mode_txt}, {ex} gives {ec}; for {tg} the code is {ans}.")
            return text, ans, d, expl, "code_number_sum", {
                "kind": "code_number_sum", "word": tg, "example_word": ex,
                "example_code": str(ec), "mode": mode, "answer": ans}
        if pat == "sentence":
            pool = ["ram goes home", "sita reads daily", "the cat sleeps", "mohan runs fast",
                    "gita sings sweetly", "the dog barks", "ravi plays cricket", "the bird flies high",
                    "nina writes neatly", "arun cooks rice", "the sun rises early", "meera draws pictures"]
            s1, s2 = rng.sample(pool, 2)
            common = list(set(s1.split()) & set(s2.split()))
            if not common:
                continue
            target = rng.choice(common)
            s3_pool = [s for s in pool if s not in (s1, s2) and target not in s.split()]
            if not s3_pool:
                continue
            s3 = rng.choice(s3_pool)
            code_tok = rng.choice(["na", "ka", "ti", "ra", "ma", "pa", "za", "lo", "mi", "su"])
            others = {}
            used = {code_tok}
            sents, codes = [], []
            for s in (s1, s2, s3):
                toks = []
                for w in s.split():
                    if w == target:
                        toks.append(code_tok)
                    elif w in others:
                        toks.append(others[w])
                    else:
                        others[w] = rng.choice([t for t in ["na", "ka", "ti", "ra", "ma", "pa", "za",
                                                          "lo", "mi", "su", "ve", "do"] if t not in used])
                        used.add(others[w]); toks.append(others[w])
                rng.shuffle(toks)
                sents.append(s); codes.append(" ".join(toks))
            if len(s1.split()) < 3:
                continue
            ans = code_tok
            d = clean3(ans, [t for c in codes for t in c.split()])
            sent_txt = "; ".join(f"'{s}' is coded as '{c}'" for s, c in zip(sents, codes))
            text = f"In a code language, {sent_txt}. What is the code for '{target}':"
            expl = (f"The word '{target}' is common to the first two sentences, and the only code "
                    f"common to them is {ans}; so the answer is {ans}.")
            return text, ans, d, expl, "code_sentence", {
                "kind": "code_sentence", "word": target, "sentences": sents,
                "codes": codes, "answer": ans}
    return None


CODING_PATTERNS = {
    "EASY": ["shift", "atbash", "reverse"],
    "MEDIUM": ["shift", "atbash", "reverse", "middle", "vowel_cons", "number_sum",
               "sentence", "positional", "shift", "reverse", "vowel_cons", "number_sum",
               "substitution", "middle", "positional", "sentence"],
    "HARD": ["positional", "vowel_cons", "number_sum", "sentence", "substitution",
             "shift", "middle", "number_sum", "vowel_cons", "positional", "reverse",
             "sentence", "shift"],
    "ADVANCED": ["positional", "vowel_cons", "number_sum", "sentence", "substitution",
                 "middle", "number_sum", "positional", "vowel_cons", "sentence"],
}


def coding_decoding_candidates():
    cands = []
    rng = random.Random(3101)
    seen = set()
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        quota = NEW_QUOTAS["coding-decoding"][diff]
        pats = CODING_PATTERNS[diff]
        assert len(pats) == quota, (diff, quota, len(pats))
        for i, pat in enumerate(pats):
            for _ in range(40):
                spec = _code_spec(rng, pat, diff)
                if not spec:
                    continue
                text, ans, d, expl, fam, params = spec
                text = ctx(rng, i + 100) + text[0].upper() + text[1:]
                if text in seen or len(d) < 3:
                    continue
                seen.add(text)
                add_reason(cands, "coding-decoding", diff, text, ans, d, expl, fam,
                           params, rng=rng, score=SCORE[diff] + (i % 2))
                break
    return cands


# ---------------------------------------------------------------- alphanumerical
SYMBOLS = "@#$%&*"
COND_DESC = {
    "none": "in the series",
    "preceded_by_letter": "immediately preceded by a letter",
    "preceded_by_digit": "immediately preceded by a digit",
    "preceded_by_symbol": "immediately preceded by a symbol",
    "followed_by_letter": "immediately followed by a letter",
    "followed_by_digit": "immediately followed by a digit",
    "followed_by_symbol": "immediately followed by a symbol",
    "letter_digit": "preceded by a letter and immediately followed by a digit",
    "digit_letter": "preceded by a digit and immediately followed by a letter",
    "symbol_letter": "preceded by a symbol and immediately followed by a letter",
    "letter_symbol": "preceded by a letter and immediately followed by a symbol",
}
TYPE_FILTERS = {"all": lambda c: True, "letters": str.isalpha,
                "digits": str.isdigit, "symbols": lambda c: c in SYMBOLS}


def cond_ok(seq, i, cond):
    if cond == "none":
        return True
    prev = seq[i - 1] if i > 0 else ""
    nxt = seq[i + 1] if i + 1 < len(seq) else ""
    def is_t(c, t):
        return bool(c) and (c.isalpha() if t == "letter" else c.isdigit() if t == "digit" else c in SYMBOLS)
    if cond.startswith("preceded_by_"):
        return is_t(prev, cond[len("preceded_by_"):])
    if cond.startswith("followed_by_"):
        return is_t(nxt, cond[len("followed_by_"):])
    a, b = cond.split("_")
    return is_t(prev, a) and is_t(nxt, b)


def make_seq(rng, length):
    for _ in range(200):
        seq = "".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789" + SYMBOLS)
                      if rng.random() < 0.30 else
                      rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") if rng.random() < 0.55 else
                      rng.choice("0123456789") if rng.random() < 0.75 else
                      rng.choice(SYMBOLS) for _ in range(length))
        if (any(c.isalpha() for c in seq) and any(c.isdigit() for c in seq)
                and any(c in SYMBOLS for c in seq)):
            return seq
    return seq


def apply_ops(seq, ops):
    s = list(seq)
    for op in ops:
        if op["op"] == "swap_positions":
            i, j = op["i"] - 1, op["j"] - 1
            s[i], s[j] = s[j], s[i]
        elif op["op"] == "swap_first_last":
            s[0], s[-1] = s[-1], s[0]
        elif op["op"] == "reverse":
            s.reverse()
        elif op["op"] == "rotate_left":
            k = op["k"] % len(s); s = s[k:] + s[:k]
        elif op["op"] == "swap_first_last_digit":
            idx = [k for k, c in enumerate(s) if c.isdigit()]
            if len(idx) >= 2:
                i, j = idx[0], idx[-1]; s[i], s[j] = s[j], s[i]
    return "".join(s)


def _alpha_spec(rng, pat, diff, idx):
    lens = {"EASY": (10, 12), "MEDIUM": (13, 16), "HARD": (16, 20), "ADVANCED": (18, 22)}[diff]
    L = rng.randint(*lens)
    for _ in range(80):
        seq = make_seq(rng, L)
        if pat == "count_total":
            tname = rng.choice(["letters", "digits", "symbols"])
            filt = {"letters": str.isalpha, "digits": str.isdigit, "symbols": lambda c: c in SYMBOLS}[tname]
            ans = sum(1 for c in seq if filt(c))
            if ans < 1:
                continue
            text = (f"Consider the series {seq}. How many {tname} are there:")
            expl = f"Counting only the {tname} in {seq} gives {ans} in total."
            params = {"kind": "alpha_count", "sequence": seq,
                      "query": {"target_type": tname[:-1], "condition": "none"}, "answer": str(ans)}
            return text, str(ans), num_distractors(ans), expl, "alpha_count_total", params
        if pat == "count_condition":
            tname = rng.choice(["digit", "letter", "symbol"])
            cond = rng.choice([c for c in COND_DESC if c != "none"])
            filt = {"digit": str.isdigit, "letter": str.isalpha, "symbol": lambda c: c in SYMBOLS}[tname]
            ans = sum(1 for i, c in enumerate(seq) if filt(c) and cond_ok(seq, i, cond))
            if ans < 1:
                continue
            text = (f"Consider the series {seq}. How many {tname}s are there that are "
                    f"{COND_DESC[cond]}:")
            expl = (f"In {seq}, {ans} {tname}(s) satisfy the condition ({COND_DESC[cond]}), "
                    f"so the count is {ans}.")
            params = {"kind": "alpha_count", "sequence": seq,
                      "query": {"target_type": tname, "condition": cond}, "answer": str(ans)}
            return text, str(ans), num_distractors(ans), expl, "alpha_count_condition", params
        if pat == "position_all":
            side = rng.choice(["left", "right"])
            n = rng.randint(2, min(8, L - 1))
            ans = seq[n - 1] if side == "left" else seq[L - n]
            d = clean3(ans, [seq[(n) % L], seq[(n + 1) % L], seq[L - 1 - n], seq[0], seq[-1]])
            text = f"Consider the series {seq}. Which element is the {n}th from the {side}:"
            expl = f"Counting {n} element(s) from the {side} of {seq} reaches {ans}."
            params = {"kind": "alpha_position", "sequence": seq,
                      "query": {"filter": "all", "from": side, "n": n}, "answer": ans}
            return text, ans, d, expl, "alpha_position_all", params
        if pat == "position_filtered":
            fname = rng.choice(["letters", "digits", "symbols"])
            filt = TYPE_FILTERS[fname]
            pool = [(i, c) for i, c in enumerate(seq) if filt(c)]
            if len(pool) < 3:
                continue
            side = rng.choice(["left", "right"])
            n = rng.randint(1, min(5, len(pool)))
            ans = pool[n - 1][1] if side == "left" else pool[-n][1]
            d = clean3(ans, [c for _, c in pool[:6]] + [seq[pool[0][0] + 1]])
            if len(d) < 3:
                d = clean3(ans, d + [c for c in seq if c != ans][:4])
            text = (f"Consider the series {seq}. Which is the {n}th element from the {side} "
                    f"when only the {fname} are counted:")
            expl = f"Counting only {fname} from the {side}, the {n}th such element is {ans}."
            params = {"kind": "alpha_position", "sequence": seq,
                      "query": {"filter": fname, "from": side, "n": n}, "answer": ans}
            return text, ans, d, expl, "alpha_position_filtered", params
        if pat == "relative":
            n = rng.randint(2, max(3, L // 3)); k = rng.randint(1, 4)
            if rng.random() < 0.5:
                idx0 = n - 1 + k
                if idx0 >= L:
                    continue
                text = (f"Consider the series {seq}. Which element is {k} place(s) to the right of "
                        f"the {n}th element from the left:")
                expl = f"The {n}th element from the left is at position {n}; {k} place(s) to its right is {seq[idx0]}."
                params = {"kind": "alpha_position", "sequence": seq,
                          "query": {"spec": "k_to_right_of_nth_from_left", "n": n, "k": k},
                          "answer": seq[idx0]}
                ans = seq[idx0]
            else:
                n2 = rng.randint(3, max(4, L // 2)); k = rng.randint(1, 3)
                idx0 = L - n2 - k
                if idx0 < 0:
                    continue
                text = (f"Consider the series {seq}. Which element is {k} place(s) to the left of "
                        f"the {n2}th element from the right:")
                expl = f"The {n2}th element from the right is at position {L - n2 + 1}; {k} place(s) to its left is {seq[idx0]}."
                params = {"kind": "alpha_position", "sequence": seq,
                          "query": {"spec": "k_to_left_of_nth_from_right", "n": n2, "k": k},
                          "answer": seq[idx0]}
                ans = seq[idx0]
            d = clean3(ans, [seq[(seq.index(ans) + 1) % L], seq[(seq.index(ans) - 1) % L],
                             seq[L // 2], seq[0], seq[-1]])
            return text, ans, d, expl, "alpha_position_relative", params
        if pat == "transform":
            op = rng.choice(["reverse", "swap_first_last", "rotate_left",
                             "swap_first_last_digit", "swap_positions"])
            if op == "swap_positions":
                i, j = sorted(rng.sample(range(1, L + 1), 2))
                ops = [{"op": op, "i": i, "j": j}]
                op_txt = f"the elements at positions {i} and {j} are interchanged"
            elif op == "rotate_left":
                kk = rng.randint(1, 3); ops = [{"op": op, "k": kk}]
                op_txt = f"the series is rotated {kk} place(s) to the left (the first {kk} element(s) move to the end)"
            elif op == "reverse":
                ops = [{"op": op}]; op_txt = "the series is completely reversed"
            elif op == "swap_first_last_digit":
                ops = [{"op": op}]; op_txt = "the first and last digits in the series are interchanged"
            else:
                ops = [{"op": op}]; op_txt = "the first and last elements are interchanged"
            new = apply_ops(seq, ops)
            if new == seq:
                continue
            side = rng.choice(["left", "right"]); n = rng.randint(2, min(7, L - 1))
            ans = new[n - 1] if side == "left" else new[L - n]
            d = clean3(ans, [new[(n) % L], new[L - 1 - n], new[0], new[-1], seq[n - 1]])
            if len(d) < 3:
                continue
            text = (f"Consider the series {seq}. After {op_txt}, which element is the {n}th "
                    f"from the {side}:")
            expl = f"After the change the series becomes {new}; its {n}th element from the {side} is {ans}."
            params = {"kind": "alpha_transform", "sequence": seq, "operations": ops,
                      "query": {"filter": "all", "from": side, "n": n}, "answer": ans}
            return text, ans, d, expl, "alpha_transform", params
    return None


ALPHA_PATTERNS = {
    "EASY": ["count_total", "count_total", "position_all", "count_condition", "position_filtered",
             "count_total", "position_all", "relative", "count_condition", "position_filtered"],
    "MEDIUM": ["count_total", "count_condition", "position_all", "position_filtered", "relative",
               "transform", "count_condition", "count_total", "position_filtered", "relative",
               "count_condition", "transform", "position_all", "count_total", "position_filtered",
               "relative", "count_condition", "transform", "position_all", "count_condition",
               "position_filtered", "relative", "transform", "count_total", "count_condition",
               "position_filtered", "relative", "transform"],
    "HARD": ["count_condition", "position_filtered", "relative", "transform", "count_condition",
             "position_filtered", "relative", "transform", "count_condition", "position_all",
             "relative", "transform", "count_condition", "position_filtered", "transform",
             "relative", "count_condition", "position_filtered", "transform", "count_condition",
             "relative", "transform"],
    "ADVANCED": ["count_condition", "position_filtered", "relative", "transform", "count_condition",
                 "relative", "transform", "position_filtered", "count_condition", "transform"],
}


def alphanumerical_candidates():
    cands = []
    rng = random.Random(3102)
    seen = set()
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        pats = ALPHA_PATTERNS[diff]
        assert len(pats) == NEW_QUOTAS["alphanumerical-test"][diff]
        for i, pat in enumerate(pats):
            for _ in range(40):
                spec = _alpha_spec(rng, pat, diff, i)
                if not spec:
                    continue
                text, ans, d, expl, fam, params = spec
                text = ctx(rng, i + 200) + text[0].upper() + text[1:]
                if text in seen or len(d) < 3:
                    continue
                seen.add(text)
                add_reason(cands, "alphanumerical-test", diff, text, ans, d, expl, fam,
                           params, rng=rng, score=SCORE[diff] + (i % 2))
                break
    return cands


# ---------------------------------------------------------------- analogy
WORD_REL_BANK = {
    "synonym": [("begin", "start"), ("glad", "happy"), ("smart", "clever"),
                ("calm", "peaceful"), ("brave", "bold"), ("funny", "amusing"), ("large", "big"),
                ("rapid", "swift"), ("rich", "wealthy")],
    "antonym": [("hot", "cold"), ("early", "late"), ("rich", "poor"), ("young", "old"),
                ("strong", "weak"), ("easy", "difficult"), ("open", "closed"), ("fast", "slow"),
                ("happy", "sad"), ("brave", "cowardly"), ("near", "far"), ("light", "heavy")],
    "part_whole": [("page", "book"), ("branch", "tree"), ("chapter", "novel"),
                   ("petal", "flower"), ("spoke", "wheel"), ("handle", "door"), ("key", "lock"),
                   ("slice", "loaf"), ("verse", "poem"), ("strap", "bag")],
    "worker_tool": [("carpenter", "hammer"), ("plumber", "wrench"), ("farmer", "plough"),
                    ("painter", "brush"), ("tailor", "needle"), ("gardener", "trowel"),
                    ("doctor", "stethoscope"), ("cook", "ladle"), ("blacksmith", "anvil"),
                    ("barber", "scissors")],
    "animal_young": [("dog", "puppy"), ("cat", "kitten"), ("cow", "calf"), ("horse", "foal"),
                     ("sheep", "lamb"), ("goat", "kid"), ("lion", "cub"), ("frog", "tadpole"),
                     ("pig", "piglet"), ("hen", "chick"), ("deer", "fawn"), ("duck", "duckling")],
    "animal_sound": [("dog", "bark"), ("cat", "meow"), ("cow", "moo"), ("lion", "roar"),
                     ("frog", "croak"), ("bee", "buzz"), ("horse", "neigh"), ("pig", "oink"),
                     ("donkey", "bray"), ("sheep", "bleat"), ("crow", "caw"), ("duck", "quack")],
    "country_capital": [("France", "Paris"), ("Japan", "Tokyo"), ("Italy", "Rome"),
                        ("Spain", "Madrid"), ("Canada", "Ottawa"), ("Australia", "Canberra"),
                        ("Egypt", "Cairo"), ("Norway", "Oslo"), ("Sweden", "Stockholm"),
                        ("Finland", "Helsinki"), ("Poland", "Warsaw"), ("Greece", "Athens")],
    "instrument_measurement": [("thermometer", "temperature"), ("barometer", "pressure"),
                               ("speedometer", "speed"), ("hygrometer", "humidity"),
                               ("ammeter", "current"), ("voltmeter", "voltage"),
                               ("altimeter", "altitude"), ("odometer", "distance")],
    "cause_effect": [("fire", "smoke"), ("disease", "fever"), ("drought", "crop failure"),
                     ("smoking", "lung disease")],
    "material_product": [("wheat", "flour"), ("tree", "timber"), ("cotton", "cloth"),
                         ("milk", "curd"), ("clay", "pottery"), ("sugarcane", "jaggery"),
                         ("iron ore", "steel")],
}
REL_DESC = {
    "synonym": "is a synonym of", "antonym": "is opposite in meaning to",
    "part_whole": "is a part of", "worker_tool": "uses the tool",
    "animal_young": "has as its young", "animal_sound": "makes the sound",
    "country_capital": "has capital", "instrument_measurement": "measures",
    "cause_effect": "typically causes", "material_product": "is processed into",
}
# note: for worker_tool / part_whole etc. pair orientation in bank is
# (worker, tool) and (part, whole); the phrase below reads naturally.
REL_PHRASE = {
    "synonym": ("{b} is a synonym of {a}", "{d} is a synonym of {c}"),
    "antonym": ("{b} is opposite in meaning to {a}", "{d} is opposite in meaning to {c}"),
    "part_whole": ("{a} is a part of {b}", "{c} is a part of {d}"),
    "worker_tool": ("{a} uses {b} as a tool", "{c} uses {d} as a tool"),
    "animal_young": ("the young of a {a} is a {b}", "the young of a {c} is a {d}"),
    "animal_sound": ("a {a} makes a {b} sound", "a {c} makes a {d} sound"),
    "country_capital": ("the capital of {a} is {b}", "the capital of {c} is {d}"),
    "instrument_measurement": ("a {a} measures {b}", "a {c} measures {d}"),
    "cause_effect": ("{a} typically causes {b}", "{c} typically causes {d}"),
    "material_product": ("{a} is processed into {b}", "{c} is processed into {d}"),
}

NUMBER_RULES = [
    ("square_plus_k", lambda x, p: x * x + p["k"]),
    ("square_minus_k", lambda x, p: x * x - p["k"]),
    ("mul_plus_k", lambda x, p: x * p["n"] + p["k"]),
    ("mul_minus_k", lambda x, p: x * p["n"] - p["k"]),
    ("cube_plus_k", lambda x, p: x ** 3 + p["k"]),
]


def _analogy_spec(rng, pat, diff, idx):
    for _ in range(80):
        if pat == "number":
            rel_name, fn = rng.choice(NUMBER_RULES)
            p = {"k": rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9]),
                 "n": rng.choice([2, 3, 4, 5, 6])}
            lo, hi = (2, 9) if diff in ("EASY", "MEDIUM") else (3, 15)
            a = rng.randint(lo, hi); c = rng.randint(lo, hi)
            if c == a:
                continue
            b = fn(a, p); ans_v = fn(c, p)
            if ans_v <= 0 or b <= 0:
                continue
            ans = str(ans_v)
            rule_txt = {"square_plus_k": f"x²+{p['k']}", "square_minus_k": f"x²-{p['k']}",
                        "mul_plus_k": f"{p['n']}x+{p['k']}", "mul_minus_k": f"{p['n']}x-{p['k']}",
                        "cube_plus_k": f"x³+{p['k']}"}[rel_name]
            text = f"{a} : {b} :: {c} : ?"
            expl = (f"The rule is {rule_txt}: applying it to {c} gives {ans}, "
                    f"so the answer is {ans}.")
            d = num_distractors(ans_v, (1, -1, 2, -2, p["k"]))
            params = {"kind": "analogy_number", "rel": rel_name, "a": a, "b": b, "c": c,
                      "answer": ans, "rule_params": p, "rule": rule_txt}
            return text, ans, d, expl, f"analogy_{rel_name}", params
        if pat == "letter_shift":
            w1, w3 = rng.sample(WORDS, 2)
            n = rng.choice([1, 2, 3, 4, -3, -2, -1])
            b = shift_word(w1, n); ans = shift_word(w3, n)
            d = clean3(ans, [shift_word(w3, n + 1), shift_word(w3, n - 1), shift_word(w3, -n)])
            text = f"{w1} : {b} :: {w3} : ?"
            expl = (f"Each letter moves {abs(n)} place(s) {'forward' if n > 0 else 'backward'} "
                    f"({w1} becomes {b}); applying the same shift to {w3} gives {ans}.")
            params = {"kind": "analogy_letter", "rel": "letter_shift", "a": w1, "b": b,
                      "c": w3, "answer": ans, "shift": n}
            return text, ans, d, expl, "analogy_letter_shift", params
        if pat == "letter_atbash":
            w1, w3 = rng.sample(WORDS, 2)
            b, ans = atbash(w1), atbash(w3)
            d = clean3(ans, [shift_word(ans, 1), shift_word(ans, -1), w3[::-1]])
            text = f"{w1} : {b} :: {w3} : ?"
            expl = (f"The second term replaces each letter by its reverse-alphabet letter "
                    f"({w1} becomes {b}); the same rule on {w3} gives {ans}.")
            params = {"kind": "analogy_letter", "rel": "letter_atbash", "a": w1, "b": b,
                      "c": w3, "answer": ans}
            return text, ans, d, expl, "analogy_letter_atbash", params
        if pat == "letter_positional":
            w1, w3 = rng.sample(WORDS, 2)
            start, step = rng.choice([(1, 1), (2, 1), (1, 2)])
            b = positional_shift(w1, start, step); ans = positional_shift(w3, start, step)
            d = clean3(ans, [positional_shift(w3, start + 1, step),
                             positional_shift(w3, start, step + 1), w3])
            text = f"{w1} : {b} :: {w3} : ?"
            expl = (f"The shifts grow by position (first {start:+d}, then +{step} each step): "
                    f"{w1} becomes {b}; applying them to {w3} gives {ans}.")
            params = {"kind": "analogy_letter", "rel": "letter_positional_shift",
                      "a": w1, "b": b, "c": w3, "answer": ans,
                      "start_shift": start, "step": step}
            return text, ans, d, expl, "analogy_letter_positional", params
        if pat == "alphanumeric":
            l1 = rng.randint(1, 20); d1 = rng.randint(1, 9)
            l3 = rng.randint(1, 20); d3 = rng.randint(1, 9)
            ls = rng.choice([1, 2, 3]); ds = rng.choice([1, 2, 3])
            a_tok = f"{chr(64 + l1)}{d1}"; b_tok = f"{chr(64 + l1 + ls)}{d1 + ds}"
            c_tok = f"{chr(64 + l3)}{d3}"; ans = f"{chr(64 + l3 + ls)}{d3 + ds}"
            d = clean3(ans, [f"{chr(64 + l3 + ls)}{d3 + ds + 1}", f"{chr(64 + l3 + ls + 1)}{d3 + ds}",
                             f"{chr(64 + l3)}{d3 + ds}"])
            text = f"{a_tok} : {b_tok} :: {c_tok} : ?"
            expl = (f"The letter moves {ls} place(s) forward and the digit increases by {ds} "
                    f"({a_tok} becomes {b_tok}); applying this to {c_tok} gives {ans}.")
            params = {"kind": "analogy_alphanumeric", "rel": "letter_digit_shift",
                      "a": a_tok, "b": b_tok, "c": c_tok, "answer": ans,
                      "letter_shift": ls, "digit_shift": ds}
            return text, ans, d, expl, "analogy_alphanumeric", params
        # word relations
        rel = pat
        bank = WORD_REL_BANK[rel]
        (a, b), (c, ans) = rng.sample(bank, 2)
        others = [y for _, y in bank if y != ans]
        rng.shuffle(others)
        d = clean3(ans, others)
        if len(d) < 3:
            continue
        ph1, ph2 = REL_PHRASE[rel]
        text = f"{a} : {b} :: {c} : ?"
        expl = (f"In the first pair, {ph1.format(a=a, b=b)}; correspondingly, {ph2.format(c=c, d=ans)}, "
                f"so the answer is {ans}.")
        params = {"kind": "analogy_word", "rel": rel, "a": a, "b": b, "c": c, "answer": ans}
        return text, ans, d, expl, f"analogy_{rel}", params
    return None


def analogy_candidates():
    cands = []
    rng = random.Random(3103)
    plan = {
        "EASY": ["synonym", "animal_young", "country_capital", "antonym", "number",
                 "letter_shift", "part_whole", "animal_sound", "synonym", "country_capital"],
        "MEDIUM": ["synonym", "antonym", "part_whole", "worker_tool", "animal_young",
                   "country_capital", "number", "letter_shift", "animal_sound", "synonym",
                   "instrument_measurement", "antonym", "number", "part_whole", "worker_tool",
                   "letter_atbash", "country_capital", "cause_effect", "synonym", "animal_young",
                   "number", "instrument_measurement", "antonym", "letter_shift",
                   "material_product", "worker_tool", "country_capital", "number"],
        "HARD": ["instrument_measurement", "cause_effect", "worker_tool", "number",
                 "letter_positional", "synonym", "antonym", "material_product", "number",
                 "part_whole", "letter_shift", "country_capital", "number", "worker_tool",
                 "instrument_measurement", "letter_atbash", "synonym", "number",
                 "cause_effect", "animal_sound", "letter_positional", "number"],
        "ADVANCED": ["number", "letter_positional", "number", "alphanumeric", "number",
                     "letter_atbash", "instrument_measurement", "number", "letter_shift",
                     "worker_tool"],
    }
    seen = set()
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        pats = plan[diff]
        assert len(pats) == NEW_QUOTAS["analogy"][diff]
        for i, pat in enumerate(pats):
            for _ in range(60):
                spec = _analogy_spec(rng, pat, diff, i)
                if not spec:
                    continue
                text, ans, d, expl, fam, params = spec
                text = ctx(rng, i + 400) + text
                if text in seen or len(d) < 3:
                    continue
                seen.add(text)
                add_reason(cands, "analogy", diff, text, ans, d, expl, fam,
                           params, rng=rng, score=SCORE[diff] + (i % 2))
                break
    return cands


# ---------------------------------------------------------------- classification
SEMANTIC = {
    "fruits": ["apple", "banana", "mango", "orange", "grape", "pear", "peach", "plum", "kiwi", "lemon"],
    "vegetables": ["carrot", "onion", "cabbage", "cauliflower", "spinach", "radish", "brinjal", "beetroot"],
    "metals": ["iron", "copper", "gold", "silver", "aluminium", "zinc", "tin", "lead"],
    "vehicles": ["car", "bus", "truck", "train", "bicycle", "scooter", "tractor", "tempo"],
    "professions": ["doctor", "teacher", "lawyer", "farmer", "engineer", "nurse", "pilot", "clerk"],
    "body parts": ["hand", "leg", "eye", "ear", "nose", "head", "arm", "finger"],
    "musical instruments": ["piano", "guitar", "flute", "violin", "trumpet", "drum", "cello", "sitar"],
    "animals": ["tiger", "zebra", "monkey", "rabbit", "horse", "camel", "donkey", "goat"],
    "birds": ["sparrow", "parrot", "eagle", "crow", "peacock", "owl", "duck", "pigeon"],
    "colours": ["red", "blue", "green", "yellow", "magenta", "violet", "brown", "pink"],
}
PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]
COMPOSITES = [4, 6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 21, 22, 24, 25, 26, 27, 28, 32, 33, 34, 35, 36, 38, 39, 40]
LOWER_WORDS = ["syllable", "umbrella", "education", "elephant", "dictionary", "mountain", "computer",
               "butterfly", "kangaroo", "umbrella", "banana", "library", "hospital", "electricity",
               "curiosity", "festival", "piano", "guitar", "orange", "purple", "village", "journey",
               "window", "bottle", "garden", "morning", "evening", "holiday", "timetable", "notebook",
               "umbrella", "elephant", "october", "november", "december", "january", "february",
               "audience", "beautiful", "adventure", "celebrate", "important", "different",
               "knowledge", "information", "situation", "organisation", "environment", "temperature"]


def _class_spec(rng, pat, diff, idx):
    for _ in range(80):
        if pat == "semantic":
            cat, odd_cat = rng.sample(list(SEMANTIC), 2)
            three = rng.sample(SEMANTIC[cat], 3)
            odd = rng.choice(SEMANTIC[odd_cat])
            items = three + [odd]
            rng.shuffle(items)
            text = f"Which one does not belong with the others: {', '.join(items)}?"
            expl = (f"{odd} is not a {cat[:-1] if cat.endswith('s') else cat}; "
                    f"{', '.join(three)} are all {cat}, so the odd one is {odd}.")
            params = {"kind": "classification", "subtype": "semantic_words", "items": items,
                      "category": cat, "rule": f"three_items_are_{cat}", "answer": odd}
            return text, odd, clean3(odd, three), expl, "class_semantic", params
        if pat == "number_prime":
            three = rng.sample(PRIMES, 3); odd = rng.choice(COMPOSITES)
            items = [str(x) for x in three + [odd]]; rng.shuffle(items)
            text = f"Select the odd number: {', '.join(items)}?"
            expl = f"{odd} is not prime, while {', '.join(str(x) for x in three)} are all prime; the odd one is {odd}."
            params = {"kind": "classification", "subtype": "prime", "items": items,
                      "rule": "three_items_are_prime", "answer": str(odd)}
            return text, str(odd), clean3(str(odd), three), expl, "class_number_prime", params
        if pat == "number_divisible":
            k = rng.choice([3, 4, 5, 6, 7, 8, 9, 11])
            three = []
            while len(three) < 3:
                v = k * rng.randint(2, 18)
                if v not in three:
                    three.append(v)
            odd = rng.randint(5, 90)
            while odd % k == 0 or odd in three:
                odd += 1
            items = [str(x) for x in three + [odd]]; rng.shuffle(items)
            text = f"Which number does not belong with the others: {', '.join(items)}?"
            expl = f"{odd} is not divisible by {k}, while {', '.join(str(x) for x in three)} all are; the odd one is {odd}."
            params = {"kind": "classification", "subtype": "divisible", "items": items,
                      "rule": f"three_items_divisible_by_{k}", "divisor": k, "answer": str(odd)}
            return text, str(odd), clean3(str(odd), three), expl, "class_number_divisible", params
        if pat == "number_square":
            three = rng.sample([x * x for x in range(3, 25)], 3)
            odd = rng.randint(10, 200)
            while int(odd ** 0.5) ** 2 == odd or odd in three:
                odd += 1
            items = [str(x) for x in three + [odd]]; rng.shuffle(items)
            text = f"Find the odd number: {', '.join(items)}?"
            expl = f"{odd} is not a perfect square, while {', '.join(str(x) for x in three)} are perfect squares; the odd one is {odd}."
            params = {"kind": "classification", "subtype": "perfect_square", "items": items,
                      "rule": "three_items_are_perfect_squares", "answer": str(odd)}
            return text, str(odd), clean3(str(odd), three), expl, "class_number_square", params
        if pat == "number_parity":
            par = rng.choice([0, 1])
            three = []
            while len(three) < 3:
                v = rng.randrange(11, 98, 2) if par else rng.randrange(10, 98, 2)
                if v not in three:
                    three.append(v)
            odd = next(x for x in range(11, 98) if x % 2 != par and x not in three)
            items = [str(x) for x in three + [odd]]; rng.shuffle(items)
            kind = "odd" if par else "even"
            text = f"Which number is the odd one out: {', '.join(items)}?"
            expl = f"{odd} is {'even' if par else 'odd'}, while the other three are {kind}; the odd one is {odd}."
            params = {"kind": "classification", "subtype": "parity", "items": items,
                      "rule": f"three_items_are_{kind}", "answer": str(odd)}
            return text, str(odd), clean3(str(odd), three), expl, "class_number_parity", params
        if pat == "letter_gap":
            step = rng.choice([2, 3]); length = rng.choice([3, 3, 4])
            bad_step = rng.choice([s for s in (1, 2, 3, 4) if s != step])
            three = []
            while len(three) < 3:
                st = rng.randint(1, 26 - step * (length - 1))
                cl = "".join(chr(64 + st + t * step) for t in range(length))
                if cl not in three:
                    three.append(cl)
            st = rng.randint(1, 26 - bad_step * (length - 1))
            odd = "".join(chr(64 + st + t * bad_step) for t in range(length))
            if odd in three:
                continue
            items = three + [odd]; rng.shuffle(items)
            text = f"Select the odd letter group: {', '.join(items)}?"
            expl = (f"{odd} does not use a constant gap of {step}, while {', '.join(three)} all do; "
                    f"the odd one is {odd}.")
            params = {"kind": "classification", "subtype": "letter_gap", "items": items,
                      "rule": f"three_items_have_constant_gap_{step}", "gap": step, "answer": odd}
            return text, odd, clean3(odd, three), expl, "class_letter_gap", params
        if pat == "letter_reverse":
            three = []
            while len(three) < 3:
                st = rng.randint(3, 26)
                cl = "".join(chr(64 + st - t) for t in range(3))
                if cl not in three:
                    three.append(cl)
            st = rng.randint(1, 24)
            odd = "".join(chr(64 + st + t) for t in range(3))
            if odd in three:
                continue
            items = three + [odd]; rng.shuffle(items)
            text = f"Which letter group does not belong: {', '.join(items)}?"
            expl = (f"{odd} runs in forward alphabetical order, while {', '.join(three)} run in "
                    f"reverse consecutive order; the odd one is {odd}.")
            params = {"kind": "classification", "subtype": "reverse_consecutive", "items": items,
                      "rule": "three_items_are_reverse_consecutive", "answer": odd}
            return text, odd, clean3(odd, three), expl, "class_letter_reverse", params
        if pat == "word_vowels":
            def vc(w):
                return sum(1 for c in w if c in "aeiou")
            target = rng.choice([2, 3])
            pool = [w for w in set(LOWER_WORDS) if vc(w) == target]
            other_counts = [c for c in (1, 2, 3, 4) if c != target]
            bad = rng.choice(other_counts)
            pool_bad = [w for w in set(LOWER_WORDS) if vc(w) == bad]
            if len(pool) < 3 or not pool_bad:
                continue
            three = rng.sample(pool, 3); odd = rng.choice(pool_bad)
            items = three + [odd]; rng.shuffle(items)
            text = f"Find the odd word: {', '.join(items)}?"
            expl = (f"{odd} has {bad} vowel(s), while {', '.join(three)} each have {target} vowels; "
                    f"the odd one is {odd}.")
            params = {"kind": "classification", "subtype": "word_vowel_count", "items": items,
                      "rule": f"three_words_have_{target}_vowels", "vowel_count": target, "answer": odd}
            return text, odd, clean3(odd, three), expl, "class_word_vowels", params
        if pat == "pair_relation":
            sub = rng.choice(["antonym_outlier_synonym", "synonym_outlier_antonym",
                              "capital_mismatch", "sound_mismatch", "tool_mismatch"])
            if sub == "antonym_outlier_synonym":
                three_pairs = rng.sample(WORD_REL_BANK["antonym"], 3)
                odd_pair = rng.choice(WORD_REL_BANK["synonym"])
            elif sub == "synonym_outlier_antonym":
                three_pairs = rng.sample(WORD_REL_BANK["synonym"], 3)
                odd_pair = rng.choice(WORD_REL_BANK["antonym"])
            elif sub == "capital_mismatch":
                three_pairs = rng.sample(WORD_REL_BANK["country_capital"], 3)
                ctry, _ = rng.choice(WORD_REL_BANK["country_capital"])
                wrong_cap = rng.choice([cap for _, cap in WORD_REL_BANK["country_capital"]])
                odd_pair = (ctry, wrong_cap)
                if wrong_cap == dict(WORD_REL_BANK["country_capital"])[ctry]:
                    continue
            elif sub == "sound_mismatch":
                three_pairs = rng.sample(WORD_REL_BANK["animal_sound"], 3)
                animal, _ = rng.choice(WORD_REL_BANK["animal_sound"])
                wrong = rng.choice([s for _, s in WORD_REL_BANK["animal_sound"]])
                odd_pair = (animal, wrong)
                if wrong == dict(WORD_REL_BANK["animal_sound"])[animal]:
                    continue
            else:
                three_pairs = rng.sample(WORD_REL_BANK["worker_tool"], 3)
                worker, _ = rng.choice(WORD_REL_BANK["worker_tool"])
                wrong = rng.choice([t for _, t in WORD_REL_BANK["worker_tool"]])
                odd_pair = (worker, wrong)
                if wrong == dict(WORD_REL_BANK["worker_tool"])[worker]:
                    continue
            three_strs = [f"{a}-{b}" for a, b in three_pairs]
            odd_str = f"{odd_pair[0]}-{odd_pair[1]}"
            if odd_str in three_strs:
                continue
            items = three_strs + [odd_str]; rng.shuffle(items)
            text = f"Which pair does not belong with the others: {', '.join(items)}?"
            expl = (f"The pair {odd_str} breaks the relation shared by "
                    f"{', '.join(three_strs)}; so the odd pair is {odd_str}.")
            params = {"kind": "classification", "subtype": "pair_relation", "relation": sub,
                      "items": items, "rule": sub, "answer": odd_str}
            return text, odd_str, clean3(odd_str, three_strs), expl, "class_pair_relation", params
    return None


CLASS_PLAN = {
    "EASY": ["semantic", "number_prime", "semantic", "letter_gap", "number_parity",
             "semantic", "pair_relation", "number_square", "semantic", "letter_reverse"],
    "MEDIUM": ["semantic", "number_prime", "letter_gap", "number_divisible", "pair_relation",
               "word_vowels", "semantic", "number_square", "letter_reverse", "number_parity",
               "semantic", "number_divisible", "letter_gap", "pair_relation", "semantic",
               "number_prime", "word_vowels", "letter_reverse", "number_square", "semantic",
               "number_divisible", "pair_relation", "letter_gap", "number_parity",
               "semantic", "word_vowels", "number_divisible", "letter_reverse"],
    "HARD": ["number_divisible", "letter_gap", "pair_relation", "word_vowels", "number_prime",
             "semantic", "number_square", "letter_reverse", "number_divisible", "pair_relation",
             "letter_gap", "word_vowels", "number_parity", "semantic", "number_divisible",
             "pair_relation", "letter_gap", "number_square", "word_vowels", "number_prime",
             "letter_reverse", "pair_relation"],
    "ADVANCED": ["number_divisible", "letter_gap", "pair_relation", "word_vowels", "number_square",
                 "letter_reverse", "number_divisible", "pair_relation", "letter_gap", "word_vowels"],
}


def classification_candidates():
    cands = []
    rng = random.Random(3104)
    seen = set()
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        pats = CLASS_PLAN[diff]
        assert len(pats) == NEW_QUOTAS["classification"][diff]
        for i, pat in enumerate(pats):
            for _ in range(60):
                spec = _class_spec(rng, pat, diff, i)
                if not spec:
                    continue
                text, ans, d, expl, fam, params = spec
                text = ctx(rng, i + 600) + text[0].upper() + text[1:]
                if text in seen or len(d) < 3:
                    continue
                seen.add(text)
                add_reason(cands, "classification", diff, text, ans, d, expl, fam,
                           params, rng=rng, score=SCORE[diff] + (i % 2))
                break
    return cands


# ---------------------------------------------------------------- assembly
def all_candidates():
    return (coding_decoding_candidates() + alphanumerical_candidates()
            + analogy_candidates() + classification_candidates())


# aliases for discoverability by the assembly step
def reasoning_gen_a_candidates():
    return all_candidates()


def generate_candidates():
    return all_candidates()


def candidates():
    return all_candidates()
