# -*- coding: utf-8 -*-
"""Original Mains-level alphabet reasoning items for Chapter 29.

The generator keeps two deliberately separate computational paths:

* a renderer that applies the published rule list to a word bank with a
  list-slicing implementation and writes the question/explanation; and
* an independent verifier that rebuilds every state as a position-to-symbol
  table, recomputes the answer with explicit loops, and refuses to publish an
  item whose result is ambiguous, under-specified, or inconsistent.

Only pattern families observed in the supplied chapter-29 PDFs are used
(multi-step word/alphabet arrangements and four-letter word-series puzzles).
No question wording is copied from those PDFs and no official-PYQ provenance
is claimed.
"""
from __future__ import annotations

import hashlib
import json
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

BASE = pathlib.Path(__file__).resolve().parents[2] / "data" / "imports" / "reasoning" / "batch6"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from batch6_common import (  # noqa: E402
    CHAPTERS,
    make_row,
    norm,
    stable_id,
    write_dataset,
)

CHAPTER_NO = 29
SLUG, CHAPTER_NAME = CHAPTERS[CHAPTER_NO]
ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
VOWEL_SET = set("AEIOU")

PATTERN_FILES = [
    "Mains_Topic_wise_Alphabet_Series_With_Fillup_Type_Set_-1 (1).pdf",
    "Mains_Topic_wise_Four_Letter_Based_On_Alphabet_Series_Set_-1.pdf",
]

WORD5 = """
PLANT GRAIN CLOCK FLAME BRICK STONE TRACK WHEAT SHORE MARKS POINT RIVER
CLOUD LIGHT BOARD CHAIR TABLE HOUSE TRAIN PLATE STORE GRAPE LEMON HONEY
METAL PAPER WATER GLASS BLEND CRANE SLATE PRESS BLOOM FROST SHELL SPINE
STORM BRUSH CHORD FLUTE GLOBE HELIX IVORY JUROR KNEEL LUNCH MOTOR NOBLE
OCEAN PRIDE QUART ROBOT SALON TIGER UNCLE VAPOR WHITE YEAST ZEBRA
"""
WORD4 = """
BLUE CROP DARK FAIR GLOW HARM IRON JUMP KITE LEAD MIST NOVA OPEN PALE
QUIT RING SAND TIDE VASE WAVE YARN ZERO ACID BOLT COMB DUSK EVEN FANG
GULL HILT JOLT KERN LAMP MINT NEST OVAL PACE QUIZ RUST SUIT TOUR UPON
VOID WICK XRAY YUCK HALE COVE DRIP FERN GATE HOPE INKJ LOAM MOTH
"""

MIXED_TOKENS = [
    ["A4#", "@7K", "M$3", "R5#", "@2T"],
    ["K#5", "@4S", "P$6", "B3#", "@9R"],
    ["D2#", "@8V", "T$6", "H5#", "@3N"],
    ["F3#", "@5M", "J$4", "L#7", "@6Q"],
    ["G7#", "@2P", "N$5", "W4#", "@8C"],
    ["E5#", "@9L", "S$2", "D#6", "@4R"],
]


def is_letter(ch: str) -> bool:
    return len(ch) == 1 and ch.isalpha() and ch.upper() in ALPHA


def is_vowel(ch: str) -> bool:
    return is_letter(ch) and ch.upper() in VOWEL_SET


def is_consonant(ch: str) -> bool:
    return is_letter(ch) and not is_vowel(ch)


def place_value(ch: str) -> int:
    return ALPHA.index(ch.upper()) + 1


def shift_letter(ch: str, delta: int) -> str:
    if not is_letter(ch):
        return ch
    return ALPHA[(ALPHA.index(ch.upper()) + int(delta)) % 26]


def signed(n: int) -> str:
    return f"+{n}" if n >= 0 else str(n)


def words_from_pool(length: int, rng: random.Random) -> list[str]:
    pool = (WORD4 if length == 4 else WORD5).split()
    return rng.sample(pool, 5)


def seed_for(exam: str, index: int, attempt: int = 0) -> int:
    raw = f"b6-ch29|{exam}|{index:04d}|{attempt}"
    return int.from_bytes(hashlib.sha256(raw.encode("utf-8")).digest()[:8], "big")


def canon(value: Any) -> str:
    """Canonical short form of a rule parameter (no literal word terms)."""
    if isinstance(value, bool):
        return "t" if value else "f"
    if isinstance(value, int):
        return "n" + str(value)
    if isinstance(value, str):
        return re.sub(r"[^a-z0-9_]", "", value.lower())
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(canon(v) for v in value) + "]"
    if isinstance(value, dict):
        return "{" + ",".join(f"{k}:{canon(value[k])}" for k in sorted(value)) + "}"
    return re.sub(r"[^a-z0-9_]", "", str(value).lower())


# ---------------------------------------------------------------------------
# Rule descriptors and their published wording
# ---------------------------------------------------------------------------

ORDER_WORDS = {"asc": "forward alphabet order (A to Z)", "desc": "backward alphabet order (Z to A)"}


def op_desc(op: dict) -> str:
    kind = op["kind"]
    if kind == "alpha_sort":
        if op["units"] == "all":
            return f"Inside every group, arrange all letters in {ORDER_WORDS[op['order']]}."
        part = "vowels" if op["units"] == "vowels" else "consonants"
        other = "consonant" if op["units"] == "vowels" else "vowel"
        return (
            f"Inside every group, leave the {other} letters in their existing letter slots and "
            f"arrange only the {part} in {ORDER_WORDS[op['order']]}."
        )
    if kind == "class_group":
        head = "put all vowels first" if op["vowel_first"] else "put all consonants first"
        return (
            f"Rewrite every group so that {head}; within each block use "
            f"{ORDER_WORDS[op['vowel_order']]} for vowels and "
            f"{ORDER_WORDS[op['cons_order']]} for consonants."
        )
    if kind == "swap":
        parts = [f"positions {p} and {q}" for p, q in op["pairs"]]
        return "Exchange the letters in " + " and in ".join(parts) + " of every group, using the original numbering."
    if kind == "rotate":
        return (
            f"Rotate every group {op['k']} place(s) to the {op['direction']}, "
            "wrapping the letters that pass an end back to the other end."
        )
    if kind == "caesar_class":
        return (
            f"Move every vowel {signed(op['v'])} place(s) and every consonant "
            f"{signed(op['c'])} place(s) through the cyclic alphabet."
        )
    if kind == "caesar_parity":
        return (
            f"At odd-numbered positions move the letter {signed(op['odd'])} place(s), and at "
            f"even-numbered positions move it {signed(op['even'])} place(s), through the cyclic alphabet."
        )
    if kind == "atbash":
        return "Mirror every letter in the alphabet: A becomes Z, B becomes Y, and so on."
    if kind == "reverse_half":
        where = "last half" if op["half"] == "last" else "first half"
        return f"Reverse the order of the {where} of every group (for an odd count, the smaller leading half)."
    if kind == "cond_shift":
        trigger_text = {
            "vowel_left": "immediately preceded by a vowel",
            "consonant_right": "immediately followed by a consonant",
            "vowel_right": "immediately followed by a vowel",
            "consonant_left": "immediately preceded by a consonant",
        }[op["trigger"]]
        target = "that letter" if op["target"] == "self" else "the letter immediately after it"
        return (
            f"For every position whose letter is {trigger_text} in the current group, move {target} "
            f"{signed(op['delta'])} place(s) through the cyclic alphabet; decide all triggers from the "
            "same pre-step snapshot, then apply the moves together."
        )
    if kind == "drop_pos":
        ps = ", ".join(str(p) for p in op["positions"])
        return f"Delete the letters in position(s) {ps} from every group, counting positions before any deletion."
    if kind == "word_sort":
        key_text = {
            "dict": "dictionary order of the whole group",
            "last": "the last letter of the group",
            "vowel_count": "the number of vowels in the group",
            "value_sum": "the sum of letter place values (a digit counts as its face value, a symbol as zero)",
            "span": "the gap between the first and last letter place values (larger minus smaller)",
        }[op["key"]]
        return f"Reorder the groups by {key_text}, in {ORDER_WORDS[op['order']]}."
    if kind == "word_filter":
        pred_text = {
            "starts_vowel": "begins with a vowel",
            "ends_consonant": "ends with a consonant",
            "ends_vowel": "ends with a vowel",
            "adjacent_vowels": "contains two vowels side by side",
            "repeated": "repeats a letter",
            "even_sum": "has an even sum of letter place values",
            "mirror_pair": "contains a letter pair whose place values add to 27",
        }[op["predicate"]]
        action = "Remove every group that" if op["keep"] else "Keep only the groups that"
        return f"{action} {pred_text}."
    if kind == "word_reverse":
        return "Reverse the left-to-right order of the groups without changing any group internally."
    if kind == "extract_stream":
        side = "left" if op["side"] == "left" else "right"
        return (
            f"Write down the {op['p']}th letter from the {side} of each group into a new sequence, "
            "keeping the current group order."
        )
    if kind == "stream_shift":
        return f"Move every letter of the collected sequence {signed(op['delta'])} place(s) through the cyclic alphabet."
    if kind == "digit_map":
        return (
            f"Replace every digit d by the letter whose place value is d + {op['offset']} "
            "(values above 26 wrap back to A)."
        )
    if kind == "symbol_swap":
        return (
            "Replace each # by the nearest letter to its left (skipping digits and other symbols) moved "
            "two places forward; replace each @ by the nearest letter to its right moved three places back; "
            "replace each $ by the mirror of the nearest letter to its left. Decide all replacements from "
            "the pre-step snapshot and apply them together."
        )
    raise ValueError(f"unknown op {kind}")


def query_desc(q: dict) -> str:
    kind = q["kind"]
    if kind == "count_compound":
        pattern = {
            "v_cv": "a vowel that has a consonant immediately on each side",
            "c_vc": "a consonant that has a vowel immediately on each side",
            "v_then_c": "a vowel immediately followed by a consonant",
            "c_then_v": "a consonant immediately followed by a vowel",
            "parity_pair": "a letter immediately followed by a letter of the same place-value parity",
            "up_pair": "a letter immediately followed by a letter later in the alphabet",
            "down_pair": "a letter immediately followed by a letter earlier in the alphabet",
        }[q["pattern"]]
        return f"How many letters across the final groups are {pattern}? Count each qualifying letter once."
    if kind == "extract_letter":
        side = q["rank_side"]
        ps = "left" if q["pos_side"] == "left" else "right"
        tail = (
            "Report that letter unchanged."
            if q["shift"] == 0
            else f"Then move it {signed(q['shift'])} place(s) through the cyclic alphabet. Which letter results?"
        )
        return (
            f"Take the {ordinal(q['rank'])} group from the {side} of the final list, then its "
            f"{ordinal(q['pos'])} letter from the {ps}. {tail}"
        )
    if kind == "word_at_rank":
        side = q["side"]
        tail = {
            "as_is": "Report that group exactly as written.",
            "reversed": "Report that group written backwards.",
            "mirrored": "Report that group after mirroring each letter in the alphabet.",
        }[q["out"]]
        return f"Which group is {ordinal(q['rank'])} from the {side} of the final list? {tail}"
    if kind == "stream_letter":
        side = "left" if q["side"] == "left" else "right"
        tail = (
            "Report it unchanged."
            if q["shift"] == 0
            else f"Then move it {signed(q['shift'])} place(s) through the cyclic alphabet. Which letter results?"
        )
        return f"In the sequence collected by the extraction step, which letter is {ordinal(q['rank'])} from the {side}? {tail}"
    if kind == "value_operation":
        s1 = extraction_phrase(q["a"])
        s2 = extraction_phrase(q["b"])
        opname = {
            "sum_minus": f"add them and subtract {q['const']}",
            "gap": "take the positive difference between them",
            "double_diff": "double the first value and subtract the second",
            "wrap_sum": "add them, then if the total exceeds 26 subtract 26",
        }[q["op"]]
        if q["out"] == "letter":
            return (
                f"Using A=1 through Z=26, {s1} and {s2}; {opname}. Convert the result to a letter "
                "with that place value (wrap values above 26 back to A). Which letter is it?"
            )
        return f"Using A=1 through Z=26, {s1} and {s2}; {opname}. What is the resulting number?"
    if kind == "unchanged_count":
        return (
            "Count letters that occupy exactly the same numbered position in the same labelled group "
            "at the end as they did at the start. Symbols and digits count too. What is the count?"
        )
    if kind == "rank_after_sort":
        return (
            f"If the final groups are once more reordered by {ORDER_WORDS[q['order']]} using the "
            f"whole-group dictionary key, which group is {ordinal(q['rank'])} from the {q['side']}? "
            "Report it as written."
        )
    raise ValueError(f"unknown query {kind}")


def ordinal(n: int) -> str:
    if 10 <= n % 100 <= 20:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def extraction_phrase(e: dict) -> str:
    ps = "left" if e["pos_side"] == "left" else "right"
    side = e["rank_side"]
    return (
        f"take the place value of the {ordinal(e['pos'])} letter from the {ps} of the "
        f"{ordinal(e['rank'])} group from the {side} of the final list"
    )


# ---------------------------------------------------------------------------
# Forward engine: list-of-characters representation
# ---------------------------------------------------------------------------


@dataclass
class WordF:
    label: int
    chars: list[str]


@dataclass
class StateF:
    words: list[WordF]
    stream: list[str] | None = None


def f_initial(tokens: list[str], mixed: bool) -> StateF:
    return StateF([WordF(i + 1, list(tok)) for i, tok in enumerate(tokens)], None)


def f_snapshot(st: StateF) -> str:
    return "  ".join("".join(w.chars) for w in st.words)


def f_apply(st: StateF, op: dict) -> StateF:
    kind = op["kind"]
    if kind == "alpha_sort":
        for w in st.words:
            idx = [i for i, c in enumerate(w.chars) if is_letter(c)]
            subset = [w.chars[i] for i in idx]
            if op["units"] == "vowels":
                idx = [i for i in idx if is_vowel(w.chars[i])]
                subset = [w.chars[i] for i in idx]
            elif op["units"] == "consonants":
                idx = [i for i in idx if is_consonant(w.chars[i])]
                subset = [w.chars[i] for i in idx]
            ordered = sorted(subset, key=lambda c: ALPHA.index(c.upper()), reverse=(op["order"] == "desc"))
            for i, c in zip(idx, ordered):
                w.chars[i] = c
    elif kind == "class_group":
        for w in st.words:
            vs = [c for c in w.chars if is_vowel(c)]
            cs = [c for c in w.chars if is_consonant(c)]
            rest = [c for c in w.chars if not is_letter(c)]
            vs.sort(key=lambda c: ALPHA.index(c), reverse=(op["vowel_order"] == "desc"))
            cs.sort(key=lambda c: ALPHA.index(c), reverse=(op["cons_order"] == "desc"))
            w.chars = (vs + cs if op["vowel_first"] else cs + vs) + rest
    elif kind == "swap":
        for w in st.words:
            for p, q in op["pairs"]:
                if p <= len(w.chars) and q <= len(w.chars):
                    w.chars[p - 1], w.chars[q - 1] = w.chars[q - 1], w.chars[p - 1]
    elif kind == "rotate":
        for w in st.words:
            k = op["k"] % len(w.chars)
            if op["direction"] == "right":
                w.chars = w.chars[-k:] + w.chars[:-k] if k else w.chars[:]
            else:
                w.chars = w.chars[k:] + w.chars[:k] if k else w.chars[:]
    elif kind == "caesar_class":
        for w in st.words:
            w.chars = [shift_letter(c, op["v"] if is_vowel(c) else op["c"]) for c in w.chars]
    elif kind == "caesar_parity":
        for w in st.words:
            w.chars = [
                shift_letter(c, op["odd"] if i % 2 == 0 else op["even"]) for i, c in enumerate(w.chars)
            ]
    elif kind == "atbash":
        for w in st.words:
            w.chars = [ALPHA[25 - ALPHA.index(c)] if is_letter(c) else c for c in w.chars]
    elif kind == "reverse_half":
        for w in st.words:
            cut = len(w.chars) // 2
            if op["half"] == "last":
                w.chars = w.chars[:cut] + list(reversed(w.chars[cut:]))
            else:
                w.chars = list(reversed(w.chars[:cut])) + w.chars[cut:]
    elif kind == "cond_shift":
        for w in st.words:
            original = w.chars[:]
            targets: set[int] = set()
            for i, c in enumerate(original):
                hit = False
                if op["trigger"] == "vowel_left":
                    hit = i > 0 and is_vowel(original[i - 1])
                elif op["trigger"] == "vowel_right":
                    hit = i < len(original) - 1 and is_vowel(original[i + 1])
                elif op["trigger"] == "consonant_left":
                    hit = i > 0 and is_consonant(original[i - 1])
                elif op["trigger"] == "consonant_right":
                    hit = i < len(original) - 1 and is_consonant(original[i + 1])
                if hit:
                    targets.add(i if op["target"] == "self" else i + 1)
            w.chars = [shift_letter(c, op["delta"]) if i in targets else c for i, c in enumerate(w.chars)]
    elif kind == "drop_pos":
        for w in st.words:
            w.chars = [c for i, c in enumerate(w.chars, 1) if i not in set(op["positions"])]
    elif kind == "word_sort":
        st.words.sort(key=lambda w: f_sort_key(w.chars, op["key"]), reverse=(op["order"] == "desc"))
    elif kind == "word_filter":
        st.words = [w for w in st.words if f_predicate(w.chars, op["predicate"]) != op["keep"]]
    elif kind == "word_reverse":
        st.words.reverse()
    elif kind == "extract_stream":
        stream: list[str] = []
        for w in st.words:
            pos = op["p"] if op["side"] == "left" else len(w.chars) - op["p"] + 1
            stream.append(w.chars[pos - 1] if 1 <= pos <= len(w.chars) else "?")
        st.stream = stream
    elif kind == "stream_shift":
        if st.stream is None:
            raise ValueError("stream_shift before extraction")
        st.stream = [shift_letter(c, op["delta"]) for c in st.stream]
    elif kind == "digit_map":
        for w in st.words:
            out: list[str] = []
            for c in w.chars:
                if c.isdigit():
                    pv = (int(c) + op["offset"] - 1) % 26 + 1
                    out.append(ALPHA[pv - 1])
                else:
                    out.append(c)
            w.chars = out
    elif kind == "symbol_swap":
        for w in st.words:
            original = w.chars[:]
            out = original[:]
            for i, c in enumerate(original):
                if c == "#":
                    j = max((k for k in range(i - 1, -1, -1) if is_letter(original[k])), default=None)
                    if j is not None:
                        out[i] = shift_letter(original[j], 2)
                elif c == "@":
                    j = min((k for k in range(i + 1, len(original)) if is_letter(original[k])), default=None)
                    if j is not None:
                        out[i] = shift_letter(original[j], -3)
                elif c == "$":
                    j = max((k for k in range(i - 1, -1, -1) if is_letter(original[k])), default=None)
                    if j is not None:
                        out[i] = ALPHA[25 - ALPHA.index(original[j])]
            w.chars = out
    else:
        raise ValueError(f"unknown op {kind}")
    return st


def f_sort_key(chars: list[str], key: str) -> tuple:
    if key == "dict":
        return ("".join(chars),)
    if key == "last":
        return (chars[-1], "".join(chars))
    if key == "vowel_count":
        return (sum(1 for c in chars if is_vowel(c)), "".join(chars))
    if key == "value_sum":
        return (sum(place_value(c) if is_letter(c) else (int(c) if c.isdigit() else 0) for c in chars), "".join(chars))
    if key == "span":
        vals = [place_value(c) for c in chars if is_letter(c)]
        return (max(vals) - min(vals) if vals else 0, "".join(chars))
    raise ValueError(key)


def f_predicate(chars: list[str], name: str) -> bool:
    if name == "starts_vowel":
        return is_vowel(chars[0])
    if name == "ends_consonant":
        return is_consonant(chars[-1])
    if name == "ends_vowel":
        return is_vowel(chars[-1])
    if name == "adjacent_vowels":
        return any(is_vowel(a) and is_vowel(b) for a, b in zip(chars, chars[1:]))
    if name == "repeated":
        letters = [c for c in chars if is_letter(c)]
        return len(letters) != len(set(letters))
    if name == "even_sum":
        return sum(place_value(c) for c in chars if is_letter(c)) % 2 == 0
    if name == "mirror_pair":
        vals = [place_value(c) for c in chars if is_letter(c)]
        return any(a + b == 27 for a in vals for b in vals)
    raise ValueError(name)


def f_extract(chars: list[str], e: dict) -> str:
    pos = e["pos"] if e["pos_side"] == "left" else len(chars) - e["pos"] + 1
    return chars[pos - 1]


def f_pick_word(st: StateF, side: str, rank: int) -> WordF:
    n = len(st.words)
    idx = rank - 1 if side == "left" else n - rank
    return st.words[idx]


# ---------------------------------------------------------------------------
# Independent engine: explicit position tables and different iteration style
# ---------------------------------------------------------------------------

SHIFT_TABLE = {c: {d: ALPHA[(i + d) % 26] for d in range(-60, 61)} for i, c in enumerate(ALPHA)}


@dataclass
class WordI:
    label: int
    slots: dict[int, str]


@dataclass
class StateI:
    words: list[WordI]
    stream: list[str] | None = None


def i_initial(tokens: list[str]) -> StateI:
    result: list[WordI] = []
    for label, tok in enumerate(tokens, 1):
        slots: dict[int, str] = {}
        for pos, ch in enumerate(tok, 1):
            slots[pos] = ch
        result.append(WordI(label, slots))
    return StateI(result, None)


def i_text(word: WordI) -> str:
    return "".join(word.slots[k] for k in sorted(word.slots))


def i_apply(st: StateI, op: dict) -> StateI:
    kind = op["kind"]
    if kind == "alpha_sort":
        for word in st.words:
            chosen = []
            for pos in sorted(word.slots):
                ch = word.slots[pos]
                if not is_letter(ch):
                    continue
                if op["units"] == "vowels" and not is_vowel(ch):
                    continue
                if op["units"] == "consonants" and not is_consonant(ch):
                    continue
                chosen.append((pos, ch))
            ordered = [pair[1] for pair in sorted(chosen, key=lambda pair: ALPHA.index(pair[1]), reverse=(op["order"] == "desc"))]
            for (pos, _), new_ch in zip(chosen, ordered):
                word.slots[pos] = new_ch
    elif kind == "class_group":
        for word in st.words:
            vowel_chars = [word.slots[p] for p in sorted(word.slots) if is_vowel(word.slots[p])]
            cons_chars = [word.slots[p] for p in sorted(word.slots) if is_consonant(word.slots[p])]
            other_chars = [word.slots[p] for p in sorted(word.slots) if not is_letter(word.slots[p])]
            vowel_chars = sorted(vowel_chars, key=ALPHA.index, reverse=(op["vowel_order"] == "desc"))
            cons_chars = sorted(cons_chars, key=ALPHA.index, reverse=(op["cons_order"] == "desc"))
            group = vowel_chars + cons_chars if op["vowel_first"] else cons_chars + vowel_chars
            group += other_chars
            word.slots = {pos + 1: ch for pos, ch in enumerate(group)}
    elif kind == "swap":
        for word in st.words:
            for p, q in op["pairs"]:
                a, b = word.slots[p], word.slots[q]
                word.slots[p], word.slots[q] = b, a
    elif kind == "rotate":
        for word in st.words:
            n = max(word.slots)
            old = [word.slots[p] for p in range(1, n + 1)]
            k = op["k"] % n
            if op["direction"] == "right":
                mapping = {p: old[(p - 1 - k) % n] for p in range(1, n + 1)}
            else:
                mapping = {p: old[(p - 1 + k) % n] for p in range(1, n + 1)}
            word.slots = mapping
    elif kind == "caesar_class":
        for word in st.words:
            new_slots = {}
            for pos, ch in word.slots.items():
                d = op["v"] if is_vowel(ch) else op["c"]
                new_slots[pos] = SHIFT_TABLE[ch][d] if is_letter(ch) else ch
            word.slots = new_slots
    elif kind == "caesar_parity":
        for word in st.words:
            new_slots = {}
            for pos, ch in word.slots.items():
                d = op["odd"] if pos % 2 else op["even"]
                new_slots[pos] = SHIFT_TABLE[ch][d] if is_letter(ch) else ch
            word.slots = new_slots
    elif kind == "atbash":
        for word in st.words:
            word.slots = {p: ALPHA[25 - ALPHA.index(c)] if is_letter(c) else c for p, c in word.slots.items()}
    elif kind == "reverse_half":
        for word in st.words:
            n = max(word.slots)
            cut = n // 2
            if op["half"] == "last":
                keep = {p: word.slots[p] for p in range(1, cut + 1)}
                tail = [word.slots[p] for p in range(cut + 1, n + 1)][::-1]
            else:
                keep = {p: word.slots[p] for p in range(cut + 1, n + 1)}
                tail = [word.slots[p] for p in range(1, cut + 1)][::-1]
            for j, ch in enumerate(tail, cut + 1):
                keep[j] = ch
            word.slots = keep
    elif kind == "cond_shift":
        for word in st.words:
            hits: set[int] = set()
            n = max(word.slots)
            for pos in range(1, n + 1):
                ch = word.slots[pos]
                left = word.slots.get(pos - 1, "")
                right = word.slots.get(pos + 1, "")
                if op["trigger"] == "vowel_left":
                    yes = is_vowel(left)
                elif op["trigger"] == "vowel_right":
                    yes = is_vowel(right)
                elif op["trigger"] == "consonant_left":
                    yes = is_consonant(left)
                else:
                    yes = is_consonant(right)
                if yes:
                    hits.add(pos if op["target"] == "self" else pos + 1)
            word.slots = {
                p: (SHIFT_TABLE[c][op["delta"]] if is_letter(c) and p in hits else c)
                for p, c in word.slots.items()
            }
    elif kind == "drop_pos":
        for word in st.words:
            remove = set(op["positions"])
            kept = [(p, c) for p, c in sorted(word.slots.items()) if p not in remove]
            word.slots = {j: c for j, (_, c) in enumerate(kept, 1)}
    elif kind == "word_sort":
        st.words = sorted(st.words, key=lambda w: i_sort_key(w, op["key"]), reverse=(op["order"] == "desc"))
    elif kind == "word_filter":
        keep: list[WordI] = []
        for word in st.words:
            yes = i_predicate(word, op["predicate"])
            if yes != op["keep"]:
                keep.append(word)
        st.words = keep
    elif kind == "word_reverse":
        st.words = list(reversed(st.words))
    elif kind == "extract_stream":
        stream: list[str] = []
        for word in st.words:
            n = max(word.slots)
            p = op["p"] if op["side"] == "left" else n - op["p"] + 1
            stream.append(word.slots[p])
        st.stream = stream
    elif kind == "stream_shift":
        st.stream = [SHIFT_TABLE[c][op["delta"]] if is_letter(c) else c for c in (st.stream or [])]
    elif kind == "digit_map":
        for word in st.words:
            new_slots = {}
            for p, c in word.slots.items():
                if c.isdigit():
                    new_slots[p] = ALPHA[((int(c) + op["offset"] - 1) % 26)]
                else:
                    new_slots[p] = c
            word.slots = new_slots
    elif kind == "symbol_swap":
        for word in st.words:
            snapshot = dict(word.slots)
            new_slots = dict(snapshot)
            for p, c in snapshot.items():
                if c == "#":
                    lefts = [q for q in snapshot if q < p and is_letter(snapshot[q])]
                    if lefts:
                        new_slots[p] = SHIFT_TABLE[snapshot[max(lefts)]][2]
                elif c == "@":
                    rights = [q for q in snapshot if q > p and is_letter(snapshot[q])]
                    if rights:
                        new_slots[p] = SHIFT_TABLE[snapshot[min(rights)]][-3]
                elif c == "$":
                    lefts = [q for q in snapshot if q < p and is_letter(snapshot[q])]
                    if lefts:
                        new_slots[p] = ALPHA[25 - ALPHA.index(snapshot[max(lefts)])]
            word.slots = new_slots
    else:
        raise ValueError(f"unknown op {kind}")
    return st


def i_sort_key(word: WordI, key: str) -> tuple:
    chars = [word.slots[p] for p in sorted(word.slots)]
    if key == "dict":
        return (i_text(word),)
    if key == "last":
        return (chars[-1], i_text(word))
    if key == "vowel_count":
        count = 0
        for c in chars:
            if is_vowel(c):
                count += 1
        return (count, i_text(word))
    if key == "value_sum":
        total = 0
        for c in chars:
            if is_letter(c):
                total += place_value(c)
            elif c.isdigit():
                total += int(c)
        return (total, i_text(word))
    if key == "span":
        vals = [place_value(c) for c in chars if is_letter(c)]
        return ((max(vals) - min(vals)) if vals else 0, i_text(word))
    raise ValueError(key)


def i_predicate(word: WordI, name: str) -> bool:
    chars = [word.slots[p] for p in sorted(word.slots)]
    if name == "starts_vowel":
        return is_vowel(chars[0])
    if name == "ends_consonant":
        return is_consonant(chars[-1])
    if name == "ends_vowel":
        return is_vowel(chars[-1])
    if name == "adjacent_vowels":
        for i in range(len(chars) - 1):
            if is_vowel(chars[i]) and is_vowel(chars[i + 1]):
                return True
        return False
    if name == "repeated":
        letters = [c for c in chars if is_letter(c)]
        return len(set(letters)) != len(letters)
    if name == "even_sum":
        total = 0
        for c in chars:
            if is_letter(c):
                total += place_value(c)
        return total % 2 == 0
    if name == "mirror_pair":
        vals = [place_value(c) for c in chars if is_letter(c)]
        for a in vals:
            for b in vals:
                if a + b == 27:
                    return True
        return False
    raise ValueError(name)


# ---------------------------------------------------------------------------
# Query evaluation (two independent implementations)
# ---------------------------------------------------------------------------


def f_solve_query(st: StateF, q: dict, instance: dict) -> str:
    kind = q["kind"]
    if kind == "count_compound":
        total = 0
        for w in st.words:
            cs = w.chars
            for i, c in enumerate(cs):
                left = cs[i - 1] if i > 0 else ""
                right = cs[i + 1] if i + 1 < len(cs) else ""
                pat = q["pattern"]
                if pat == "v_cv" and is_vowel(c) and is_consonant(left) and is_consonant(right):
                    total += 1
                elif pat == "c_vc" and is_consonant(c) and is_vowel(left) and is_vowel(right):
                    total += 1
                elif pat == "v_then_c" and is_vowel(c) and is_consonant(right):
                    total += 1
                elif pat == "c_then_v" and is_consonant(c) and is_vowel(right):
                    total += 1
                elif pat == "parity_pair" and is_letter(c) and is_letter(right) and place_value(c) % 2 == place_value(right) % 2:
                    total += 1
                elif pat == "up_pair" and is_letter(c) and is_letter(right) and ALPHA.index(right) > ALPHA.index(c):
                    total += 1
                elif pat == "down_pair" and is_letter(c) and is_letter(right) and ALPHA.index(right) < ALPHA.index(c):
                    total += 1
        return str(total)
    if kind == "extract_letter":
        ch = f_extract(f_pick_word(st, q["rank_side"], q["rank"]).chars, q)
        return shift_letter(ch, q["shift"])
    if kind == "word_at_rank":
        chars = f_pick_word(st, q["side"], q["rank"]).chars[:]
        if q["out"] == "reversed":
            chars = chars[::-1]
        elif q["out"] == "mirrored":
            chars = [ALPHA[25 - ALPHA.index(c)] if is_letter(c) else c for c in chars]
        return "".join(chars)
    if kind == "stream_letter":
        stream = st.stream or []
        idx = q["rank"] - 1 if q["side"] == "left" else len(stream) - q["rank"]
        return shift_letter(stream[idx], q["shift"])
    if kind == "value_operation":
        a = place_value(f_extract(f_pick_word(st, q["a"]["rank_side"], q["a"]["rank"]).chars, q["a"]))
        b = place_value(f_extract(f_pick_word(st, q["b"]["rank_side"], q["b"]["rank"]).chars, q["b"]))
        val = f_combine(a, b, q["op"], q["const"])
        if q["out"] == "letter":
            return ALPHA[(val - 1) % 26]
        return str(val)
    if kind in {"unchanged_count", "unchanged_rank"}:
        total = 0
        for rank, w in enumerate(st.words):
            if kind == "unchanged_count":
                original = instance["tokens"][w.label - 1]
            else:
                original = instance["tokens"][rank]
            for i, c in enumerate(w.chars):
                if i < len(original) and c == original[i]:
                    total += 1
        return str(total)
    if kind == "rank_after_sort":
        ordered = sorted(st.words, key=lambda w: ("".join(w.chars),), reverse=(q["order"] == "desc"))
        idx = q["rank"] - 1 if q["side"] == "left" else len(ordered) - q["rank"]
        return "".join(ordered[idx].chars)
    raise ValueError(kind)


def f_combine(a: int, b: int, op: str, const: int) -> int:
    if op == "sum_minus":
        return a + b - const
    if op == "gap":
        return abs(a - b)
    if op == "double_diff":
        return 2 * a - b
    if op == "wrap_sum":
        total = a + b
        return total - 26 if total > 26 else total
    raise ValueError(op)


def i_solve_query(st: StateI, q: dict, instance: dict) -> str:
    kind = q["kind"]
    if kind == "count_compound":
        total = 0
        for word in st.words:
            positions = sorted(word.slots)
            for pos in positions:
                c = word.slots[pos]
                left = word.slots.get(pos - 1, "")
                right = word.slots.get(pos + 1, "")
                pat = q["pattern"]
                if pat == "v_cv" and is_vowel(c) and is_consonant(left) and is_consonant(right):
                    total += 1
                elif pat == "c_vc" and is_consonant(c) and is_vowel(left) and is_vowel(right):
                    total += 1
                elif pat == "v_then_c" and is_vowel(c) and is_consonant(right):
                    total += 1
                elif pat == "c_then_v" and is_consonant(c) and is_vowel(right):
                    total += 1
                elif pat == "parity_pair" and is_letter(c) and is_letter(right) and place_value(c) % 2 == place_value(right) % 2:
                    total += 1
                elif pat == "up_pair" and is_letter(c) and is_letter(right) and ALPHA.index(right) > ALPHA.index(c):
                    total += 1
                elif pat == "down_pair" and is_letter(c) and is_letter(right) and ALPHA.index(right) < ALPHA.index(c):
                    total += 1
        return str(total)
    if kind == "extract_letter":
        word = i_pick_word(st, q["rank_side"], q["rank"])
        n = max(word.slots)
        pos = q["pos"] if q["pos_side"] == "left" else n - q["pos"] + 1
        return SHIFT_TABLE[word.slots[pos]][q["shift"]]
    if kind == "word_at_rank":
        word = i_pick_word(st, q["side"], q["rank"])
        chars = [word.slots[p] for p in sorted(word.slots)]
        if q["out"] == "reversed":
            chars = list(reversed(chars))
        elif q["out"] == "mirrored":
            chars = [ALPHA[25 - ALPHA.index(c)] if is_letter(c) else c for c in chars]
        return "".join(chars)
    if kind == "stream_letter":
        stream = st.stream or []
        idx = q["rank"] - 1 if q["side"] == "left" else len(stream) - q["rank"]
        return SHIFT_TABLE[stream[idx]][q["shift"]]
    if kind == "value_operation":
        a = place_value(i_pick_value(st, q["a"]))
        b = place_value(i_pick_value(st, q["b"]))
        val = i_combine(a, b, q["op"], q["const"])
        if q["out"] == "letter":
            return ALPHA[(val - 1) % 26]
        return str(val)
    if kind in {"unchanged_count", "unchanged_rank"}:
        total = 0
        for rank, word in enumerate(st.words):
            if kind == "unchanged_count":
                original = instance["tokens"][word.label - 1]
            else:
                original = instance["tokens"][rank]
            for pos in sorted(word.slots):
                if pos <= len(original) and word.slots[pos] == original[pos - 1]:
                    total += 1
        return str(total)
    if kind == "rank_after_sort":
        ordered = sorted(st.words, key=lambda w: i_text(w), reverse=(q["order"] == "desc"))
        idx = q["rank"] - 1 if q["side"] == "left" else len(ordered) - q["rank"]
        return i_text(ordered[idx])
    raise ValueError(kind)


def i_pick_word(st: StateI, side: str, rank: int) -> WordI:
    idx = rank - 1 if side == "left" else len(st.words) - rank
    return st.words[idx]


def i_pick_value(st: StateI, e: dict) -> str:
    word = i_pick_word(st, e["rank_side"], e["rank"])
    n = max(word.slots)
    pos = e["pos"] if e["pos_side"] == "left" else n - e["pos"] + 1
    return word.slots[pos]


def i_combine(a: int, b: int, op: str, const: int) -> int:
    if op == "sum_minus":
        return a + b - const
    if op == "gap":
        return abs(a - b)
    if op == "double_diff":
        return 2 * a - b
    if op == "wrap_sum":
        return a + b - 26 if a + b > 26 else a + b
    raise ValueError(op)


# ---------------------------------------------------------------------------
# Spec construction: ten logical families x sixteen structural variants
# ---------------------------------------------------------------------------

FAMILY_DEFS = [
    dict(name="word_lattice_reordering", length=5, mixed=False,
         ops=["alpha_sort", "swap", "word_sort", "cond_shift", "drop_pos", "word_reverse"],
         queries=["count_compound", "extract_letter"]),
    dict(name="reverse_alphabet_complement", length=5, mixed=False,
         ops=["atbash", "class_group", "alpha_sort", "word_sort", "word_reverse", "swap"],
         queries=["extract_letter", "word_at_rank"]),
    dict(name="neighbour_conditional", length=5, mixed=False,
         ops=["cond_shift", "caesar_class", "alpha_sort", "word_filter", "word_sort"],
         queries=["count_compound", "extract_letter"]),
    dict(name="position_chain", length=4, mixed=False,
         ops=["rotate", "swap", "drop_pos", "alpha_sort", "word_sort", "caesar_parity"],
         queries=["extract_letter", "value_operation"]),
    dict(name="vowel_consonant_routing", length=5, mixed=False,
         ops=["class_group", "caesar_class", "word_filter", "word_sort", "swap"],
         queries=["word_at_rank", "count_compound"]),
    dict(name="dual_extraction", length=5, mixed=False,
         ops=["extract_stream", "stream_shift", "word_reverse", "word_sort", "alpha_sort"],
         queries=["stream_letter", "extract_letter"]),
    dict(name="label_tracking", length=4, mixed=False,
         ops=["swap", "rotate", "drop_pos", "word_sort", "word_reverse", "class_group"],
         queries=["unchanged_count", "rank_after_sort"]),
    dict(name="mixed_token_lattice", length=0, mixed=True,
         ops=["digit_map", "symbol_swap", "alpha_sort", "word_sort", "word_reverse", "drop_pos"],
         queries=["value_operation", "count_compound", "word_at_rank"]),
    dict(name="sort_key_lattice", length=5, mixed=False,
         ops=["word_sort", "word_reverse", "class_group", "alpha_sort", "swap"],
         queries=["rank_after_sort", "word_at_rank", "count_compound"]),
    dict(name="multi_stage_cipher", length=4, mixed=False,
         ops=["caesar_parity", "atbash", "cond_shift", "alpha_sort", "word_sort", "rotate"],
         queries=["extract_letter", "value_operation"]),
]


def pick(seq: list, tag: str):
    digest = hashlib.sha256(tag.encode("utf-8")).digest()
    return seq[int.from_bytes(digest[:4], "big") % len(seq)]


def make_op(kind: str, tag: str, family: str) -> dict:
    if kind == "alpha_sort":
        units = pick(["all", "all", "vowels", "consonants"], tag + "u")
        if family in {"mixed_token_lattice", "position_chain", "multi_stage_cipher"}:
            units = "all"
        return dict(kind=kind, units=units, order=pick(["asc", "desc"], tag + "o"))
    if kind == "class_group":
        return dict(kind=kind, vowel_first=pick([True, False], tag + "f"),
                    vowel_order=pick(["asc", "desc"], tag + "v"),
                    cons_order=pick(["asc", "desc"], tag + "c"))
    if kind == "swap":
        pool = [[(1, 4)], [(2, 5)], [(1, 3), (4, 5)], [(2, 4), (1, 5)], [(1, 5)], [(2, 3)], [(1, 2), (3, 5)]]
        if family in {"position_chain", "label_tracking"}:
            pool = [[(1, 4)], [(2, 3)], [(1, 3)], [(2, 4)], [(1, 2), (3, 4)]]
        return dict(kind=kind, pairs=pick(pool, tag + "p"))
    if kind == "rotate":
        return dict(kind=kind, direction=pick(["left", "right"], tag + "d"), k=pick([1, 2, 3], tag + "k"))
    if kind == "caesar_class":
        return dict(kind=kind, v=pick([1, 2, 3, 4, 5], tag + "v"), c=pick([-4, -3, -2, 2, 3], tag + "c"))
    if kind == "caesar_parity":
        return dict(kind=kind, odd=pick([-3, -2, 2, 4, 5], tag + "o"), even=pick([-4, 3, 4, 5], tag + "e"))
    if kind == "atbash":
        return dict(kind=kind)
    if kind == "reverse_half":
        return dict(kind=kind, half=pick(["last", "first"], tag + "h"))
    if kind == "cond_shift":
        return dict(
            kind=kind,
            trigger=pick(["vowel_left", "consonant_right", "vowel_right", "consonant_left"], tag + "t"),
            target=pick(["self", "next"], tag + "g"),
            delta=pick([-3, -2, 2, 3, 4], tag + "d"),
        )
    if kind == "drop_pos":
        pool = [[1], [5], [2], [1, 5], [2, 4], [3]] if family not in {"position_chain", "label_tracking"} else [[1], [4], [2], [1, 4]]
        return dict(kind=kind, positions=pick(pool, tag + "p"))
    if kind == "word_sort":
        keys = ["dict", "last", "vowel_count", "value_sum", "span"]
        if family == "word_lattice_reordering":
            keys = ["dict", "last", "dict", "vowel_count"]
        if family == "reverse_alphabet_complement":
            keys = ["dict", "last", "span"]
        return dict(kind=kind, key=pick(keys, tag + "k"), order=pick(["asc", "desc"], tag + "o"))
    if kind == "word_filter":
        preds = ["starts_vowel", "ends_vowel", "adjacent_vowels", "repeated", "even_sum", "mirror_pair"]
        pred = pick(preds, tag + "p")
        keep = True if pred in {"starts_vowel", "ends_vowel", "adjacent_vowels", "repeated"} else pick([True, False], tag + "k")
        return dict(kind=kind, predicate=pred, keep=keep)
    if kind == "word_reverse":
        return dict(kind=kind)
    if kind == "extract_stream":
        return dict(kind=kind, side=pick(["left", "right"], tag + "s"), p=pick([1, 2, 3], tag + "p"))
    if kind == "stream_shift":
        return dict(kind=kind, delta=pick([-4, -3, 3, 4, 5], tag + "d"))
    if kind == "digit_map":
        return dict(kind=kind, offset=pick([1, 2, 3, 4, 5], tag + "o"))
    if kind == "symbol_swap":
        return dict(kind=kind)
    raise ValueError(kind)


def make_query(kind: str, tag: str) -> dict:
    if kind == "count_compound":
        return dict(kind=kind, pattern=pick(["v_cv", "c_vc", "v_then_c", "c_then_v", "parity_pair", "up_pair", "down_pair"], tag + "p"))
    if kind == "extract_letter":
        return dict(
            kind=kind,
            rank=pick([2, 3, 4], tag + "r"),
            rank_side=pick(["left", "right"], tag + "rs"),
            pos=pick([1, 2, 3], tag + "p"),
            pos_side=pick(["left", "right"], tag + "ps"),
            shift=pick([-4, -3, -2, 2, 3, 4], tag + "s"),
        )
    if kind == "word_at_rank":
        return dict(
            kind=kind,
            rank=pick([2, 3, 4], tag + "r"),
            side=pick(["left", "right"], tag + "s"),
            out=pick(["as_is", "reversed", "mirrored"], tag + "o"),
        )
    if kind == "stream_letter":
        return dict(kind=kind, rank=pick([2, 3, 4, 5], tag + "r"), side=pick(["left", "right"], tag + "s"), shift=pick([-4, -3, 3, 4], tag + "d"))
    if kind == "value_operation":
        a = dict(rank=pick([1, 2, 3], tag + "a1"), rank_side=pick(["left", "right"], tag + "a2"),
                 pos=pick([1, 2, 3], tag + "a3"), pos_side=pick(["left", "right"], tag + "a4"))
        b = dict(rank=pick([1, 2, 3], tag + "b1"), rank_side=pick(["left", "right"], tag + "b2"),
                 pos=pick([1, 2, 3], tag + "b3"), pos_side=pick(["left", "right"], tag + "b4"))
        return dict(kind=kind, a=a, b=b, op=pick(["sum_minus", "gap", "double_diff", "wrap_sum"], tag + "o"),
                    const=pick([3, 4, 5, 6, 7], tag + "c"), out=pick(["letter", "letter", "number"], tag + "t"))
    if kind == "unchanged_count":
        return dict(kind=kind)
    if kind == "rank_after_sort":
        return dict(kind=kind, rank=pick([2, 3, 4], tag + "r"), side=pick(["left", "right"], tag + "s"),
                    order=pick(["asc", "desc"], tag + "o"))
    raise ValueError(kind)


def build_spec(family_idx: int, variant: int) -> dict:
    fam = FAMILY_DEFS[family_idx]
    tag = f"ch29|{fam['name']}|{variant:02d}"
    stage_count = (3 if variant % 2 == 0 else 4) if variant < 6 else (4 if variant % 2 == 0 else 5)
    allowed = fam["ops"]
    if fam["mixed"]:
        core = ["symbol_swap", "digit_map"]
        rest = [k for k in allowed if k not in core]
        middle = [rest[(variant + i * 3) % len(rest)] for i in range(stage_count - 2)]
        kinds = ["symbol_swap"] + middle + ["digit_map"]
    else:
        kinds = [allowed[(variant + i * 3) % len(allowed)] for i in range(stage_count)]
    ops = [make_op(kind, f"{tag}|stage{i}|{kind}", fam["name"]) for i, kind in enumerate(kinds)]
    seen_ops: set[str] = set()
    unique_ops: list[dict] = []
    for i, op in enumerate(ops):
        key = json.dumps(op, sort_keys=True)
        if key in seen_ops:
            for alt in fam["ops"]:
                candidate = make_op(alt, f"{tag}|replace{i}|{alt}", fam["name"])
                alt_key = json.dumps(candidate, sort_keys=True)
                if alt_key not in seen_ops and all(json.dumps(o, sort_keys=True) != alt_key for o in unique_ops):
                    op = candidate
                    key = alt_key
                    break
        if key in seen_ops:
            continue
        seen_ops.add(key)
        unique_ops.append(op)
    ops = unique_ops
    if any(op["kind"] == "drop_pos" for op in ops):
        for op in ops:
            if op["kind"] == "swap":
                fixed: list[tuple[int, int]] = []
                for p, q in op["pairs"]:
                    p, q = min(p, 3), min(q, 3)
                    if p == q:
                        q = q + 1 if q < 3 else q - 1
                    pair = (min(p, q), max(p, q))
                    if pair not in fixed:
                        fixed.append(pair)
                op["pairs"] = fixed
    drop_budget = 2 if fam["length"] == 5 else (1 if fam["length"] == 4 else 0)
    used_drops = 0
    for op in ops:
        if op["kind"] != "drop_pos":
            continue
        kept_positions: list[int] = []
        for p in op["positions"]:
            if used_drops < drop_budget and p not in kept_positions:
                kept_positions.append(p)
                used_drops += 1
        if kept_positions:
            op["positions"] = kept_positions
        else:
            op.clear()
            op.update(kind="word_reverse")
    qkind = fam["queries"][variant % len(fam["queries"])]
    query = make_query(qkind, f"{tag}|query|{qkind}")
    if fam["length"] == 5 or fam["mixed"]:
        if "rank" in query and query["rank"] == 3:
            query["rank"] = 4
        for side_key in ("a", "b"):
            if side_key in query and "rank" in query[side_key] and query[side_key]["rank"] == 3:
                query[side_key]["rank"] = 4
    if any(op["kind"] == "stream_shift" for op in ops) or qkind == "stream_letter":
        if not any(op["kind"] == "extract_stream" for op in ops):
            ops.insert(0, make_op("extract_stream", f"{tag}|stageX|extract_stream", fam["name"]))
        else:
            ops.sort(key=lambda op: 0 if op["kind"] == "extract_stream" else 1)
    structure_key = f"ch29.{fam['name']}.v{variant:02d}"
    return dict(
        family=fam["name"],
        family_idx=family_idx,
        variant=variant,
        length=fam["length"],
        mixed=fam["mixed"],
        ops=ops,
        query=query,
        structure_key=structure_key,
    )


def signature_for(spec: dict, flaw_names: list[str]) -> str:
    op_part = ">".join(op["kind"] + "(" + ",".join(f"{k}={canon(v)}" for k, v in op.items() if k != "kind") + ")" for op in spec["ops"])
    q = spec["query"]
    q_part = q["kind"] + "(" + ",".join(f"{k}={canon(v)}" for k, v in q.items() if k != "kind") + ")"
    return f"fam={spec['family']}|ops={op_part}|q={q_part}|misreads={','.join(flaw_names)}"


# ---------------------------------------------------------------------------
# Misreading-based distractors and explanation support
# ---------------------------------------------------------------------------

ROMAN = ["I", "II", "III", "IV", "V", "VI"]


def available_flaws(spec: dict) -> list[dict]:
    flaws: list[dict] = []
    for j, op in enumerate(spec["ops"]):
        step = f"Step {ROMAN[j]}"
        kind = op["kind"]
        if kind in {"alpha_sort", "word_sort"}:
            flaws.append(dict(kind="flip_order", stage=j, why=f"it reverses the ordering direction fixed in {step}"))
        if kind == "word_sort":
            flaws.append(dict(kind="flip_key", stage=j, why=f"it uses a different ordering key in {step}"))
        if kind == "alpha_sort":
            flaws.append(dict(kind="flip_units", stage=j, why=f"it sorts a different class of letters in {step}"))
        if kind in {"caesar_class", "caesar_parity", "cond_shift", "stream_shift"}:
            flaws.append(dict(kind="flip_shift", stage=j, why=f"it moves the letters the opposite way in {step}"))
        if kind == "cond_shift":
            flaws.append(dict(kind="flip_trigger", stage=j, why=f"it applies {step}'s shift to the positions where the stated trigger is false"))
        if kind == "word_filter":
            flaws.append(dict(kind="flip_keep", stage=j, why=f"it keeps the groups that {step} says to remove"))
        if kind == "class_group":
            flaws.append(dict(kind="flip_vowel_first", stage=j, why=f"it swaps the two blocks specified in {step}"))
        if kind == "swap":
            flaws.append(dict(kind="flip_swap", stage=j, why=f"it exchanges a different pair of positions in {step}"))
        if kind == "rotate":
            flaws.append(dict(kind="flip_rotate", stage=j, why=f"it rotates the groups the other way in {step}"))
        if kind == "drop_pos":
            flaws.append(dict(kind="flip_drop", stage=j, why=f"it deletes a different position in {step}"))
        if kind in {"drop_pos", "swap", "rotate", "word_reverse", "symbol_swap", "digit_map", "atbash"}:
            flaws.append(dict(kind="skip", stage=j, why=f"it omits {step} altogether"))
    flaws.extend([
        dict(kind="extra_swap", why="it introduces an extra exchange that the rule list never states"),
        dict(kind="extra_rotate", why="it turns every group once more although no such turn is stated"),
        dict(kind="extra_atbash", why="it mirrors every letter once more although no mirror is stated"),
        dict(kind="extra_caesar", why="it shifts the final letters although no such shift is stated"),
        dict(kind="extra_class_shift", why="it shifts vowels and consonants by different amounts although no such move is stated"),
    ])
    for stop in range(1, len(spec["ops"])):
        flaws.append(dict(kind="truncate", stage=stop,
                          why=f"it stops after {ROMAN[stop - 1]} and ignores the later printed steps"))
    if any(op["kind"] == "swap" for op in spec["ops"]):
        flaws.append(dict(kind="remove_swaps", why="it ignores every exchange that the rule list states"))
    if spec["query"]["kind"] == "unchanged_count":
        flaws.append(dict(kind="wrong_reference", why="it compares each final group with the original group in the same row instead of with its own label"))
    if spec["query"]["kind"] == "value_operation":
        flaws.extend([
            dict(kind="bump_pos_a", why="it reads a neighbouring letter for the first place value"),
            dict(kind="bump_pos_b", why="it reads a neighbouring letter for the second place value"),
            dict(kind="flip_rank_a", why="it selects the first cited group from the opposite end"),
        ])
    q = spec["query"]
    if "rank_side" in q or "side" in q:
        flaws.append(dict(kind="flip_rank_side", why="it counts the requested rank from the opposite end"))
    if "rank" in q:
        flaws.append(dict(kind="bump_rank", why="it takes a neighbouring rank instead of the one asked for"))
    if "pos_side" in q or q["kind"] in {"stream_letter", "word_at_rank", "rank_after_sort"}:
        flaws.append(dict(kind="flip_pos_side", why="it counts the inner letter position from the opposite end"))
    if q["kind"] in {"extract_letter", "stream_letter"}:
        flaws.append(dict(kind="flip_query_shift", why="it applies the final letter move in the wrong direction"))
        flaws.append(dict(kind="alt_query_shift", why="it uses a different final shift from the one printed"))
    if q["kind"] == "count_compound":
        flaws.append(dict(kind="flip_pattern", why="it counts the opposite adjacency pattern"))
        flaws.append(dict(kind="alt_pattern", why="it applies a different adjacency test from the one printed"))
    if q["kind"] == "word_at_rank":
        flaws.append(dict(kind="flip_out", why="it reports the group in a form the question does not ask for"))
    if q["kind"] == "value_operation":
        flaws.append(dict(kind="flip_value_op", why="it combines the two place values with a different operation"))
    return flaws


def flawed_spec(spec: dict, flaw: dict) -> dict:
    out = json.loads(json.dumps(spec))
    if flaw["kind"] == "skip":
        out["ops"].pop(flaw["stage"])
        return out
    if flaw["kind"] == "extra_swap":
        out["ops"].append(dict(kind="swap", pairs=[(1, 3)]))
        return out
    if flaw["kind"] == "extra_rotate":
        out["ops"].append(dict(kind="rotate", direction="left", k=1))
        return out
    if flaw["kind"] == "extra_atbash":
        out["ops"].append(dict(kind="atbash"))
        return out
    if flaw["kind"] == "extra_caesar":
        out["ops"].append(dict(kind="caesar_parity", odd=1, even=-1))
        return out
    if flaw["kind"] == "extra_class_shift":
        out["ops"].append(dict(kind="caesar_class", v=3, c=-3))
        return out
    if flaw["kind"] == "truncate":
        out["ops"] = out["ops"][:flaw["stage"]]
        return out
    if flaw["kind"] == "remove_swaps":
        out["ops"] = [op for op in out["ops"] if op["kind"] != "swap"]
        return out
    if flaw["kind"] == "wrong_reference":
        out["query"]["kind"] = "unchanged_rank"
        return out
    if "stage" in flaw:
        op = out["ops"][flaw["stage"]]
        k = flaw["kind"]
        if k == "flip_order":
            if "order" in op:
                op["order"] = "desc" if op["order"] == "asc" else "asc"
            if "vowel_order" in op:
                op["vowel_order"] = "desc" if op["vowel_order"] == "asc" else "asc"
                op["cons_order"] = "desc" if op["cons_order"] == "asc" else "asc"
        elif k == "flip_key":
            op["key"] = {
                "dict": "last", "last": "dict", "vowel_count": "span", "span": "vowel_count", "value_sum": "span"
            }[op["key"]]
        elif k == "flip_units":
            op["units"] = {"all": "vowels", "vowels": "consonants", "consonants": "all"}[op["units"]]
        elif k == "flip_shift":
            for field in ("v", "c", "odd", "even", "delta"):
                if field in op:
                    op[field] = -op[field]
        elif k == "flip_trigger":
            op["trigger"] = {
                "vowel_left": "consonant_left", "consonant_left": "vowel_left",
                "vowel_right": "consonant_right", "consonant_right": "vowel_right",
            }[op["trigger"]]
        elif k == "flip_keep":
            op["keep"] = not op["keep"]
        elif k == "flip_vowel_first":
            op["vowel_first"] = not op["vowel_first"]
        elif k == "flip_swap":
            op["pairs"] = [
                (p + 1, q) if q - p >= 2 else (p, q + 1) for p, q in op["pairs"]
            ]
        elif k == "flip_rotate":
            op["direction"] = "left" if op["direction"] == "right" else "right"
        elif k == "flip_drop":
            op["positions"] = [p + 1 if p < 4 else p - 1 for p in op["positions"]]
        return out
    q = out["query"]
    k = flaw["kind"]
    if k == "flip_rank_side":
        field = "rank_side" if "rank_side" in q else "side"
        q[field] = "right" if q[field] == "left" else "left"
    elif k == "bump_rank":
        q["rank"] = 2 if q["rank"] == 1 else q["rank"] - 1
    elif k == "flip_pos_side":
        if "pos_side" in q:
            q["pos_side"] = "right" if q["pos_side"] == "left" else "left"
        else:
            q["side"] = "right" if q["side"] == "left" else "left"
    elif k == "flip_query_shift":
        q["shift"] = -q["shift"]
    elif k == "alt_query_shift":
        q["shift"] = q["shift"] + 2 if q["shift"] < 0 else q["shift"] - 3
    elif k == "flip_pattern":
        q["pattern"] = {
            "v_cv": "c_vc", "c_vc": "v_cv", "v_then_c": "c_then_v", "c_then_v": "v_then_c",
            "up_pair": "down_pair", "down_pair": "up_pair", "parity_pair": "down_pair",
        }[q["pattern"]]
    elif k == "alt_pattern":
        q["pattern"] = {
            "v_cv": "parity_pair", "c_vc": "up_pair", "v_then_c": "down_pair",
            "c_then_v": "parity_pair", "parity_pair": "up_pair", "up_pair": "v_cv",
            "down_pair": "parity_pair",
        }[q["pattern"]]
    elif k == "flip_out":
        q["out"] = {"as_is": "reversed", "reversed": "mirrored", "mirrored": "as_is"}[q["out"]]
    elif k == "flip_value_op":
        q["op"] = {
            "sum_minus": "double_diff", "double_diff": "sum_minus",
            "gap": "wrap_sum", "wrap_sum": "gap",
        }[q["op"]]
    elif k in {"bump_pos_a", "bump_pos_b"}:
        key = "a" if k.endswith("_a") else "b"
        q[key]["pos"] = 1 if q[key]["pos"] == 2 else q[key]["pos"] - 1
    elif k == "flip_rank_a":
        q["a"]["rank_side"] = "right" if q["a"]["rank_side"] == "left" else "left"
    return out


def flaw_label(flaw: dict) -> str:
    return f"{flaw['kind']}@{flaw.get('stage', 'q')}"


# ---------------------------------------------------------------------------
# Instance generation, ambiguity screening and rendering
# ---------------------------------------------------------------------------


def make_instance(spec: dict, rng: random.Random) -> dict:
    if spec["mixed"]:
        template = rng.choice(MIXED_TOKENS)
        tokens = list(template)
        rng.shuffle(tokens)
    else:
        tokens = words_from_pool(spec["length"], rng)
    return dict(tokens=tokens, mixed=spec["mixed"], length=spec["length"])


def run_state(spec: dict, instance: dict) -> tuple[StateF, list[str]]:
    st = f_initial(instance["tokens"], instance["mixed"])
    trace = [f_snapshot(st)]
    for op in spec["ops"]:
        st = f_apply(st, op)
        trace.append(f_snapshot(st))
    return st, trace


def instance_ok(spec: dict, instance: dict, st: StateF) -> bool:
    if len(st.words) < 2:
        return False
    for idx, op in enumerate(spec["ops"]):
        kind = op["kind"]
        prefix = dict(spec, ops=spec["ops"][:idx + 1])
        pst, _ = run_state(prefix, instance)
        if kind == "word_sort":
            keys = [f_sort_key(w.chars, op["key"]) for w in pst.words]
            if len(set(keys)) != len(keys):
                return False
        if kind == "cond_shift":
            before, _ = run_state(dict(spec, ops=spec["ops"][:idx]), instance)
            hits = 0
            total = 0
            for w in before.words:
                for i, c in enumerate(w.chars):
                    total += 1
                    left = w.chars[i - 1] if i > 0 else ""
                    right = w.chars[i + 1] if i + 1 < len(w.chars) else ""
                    trigger = {
                        "vowel_left": is_vowel(left), "vowel_right": is_vowel(right),
                        "consonant_left": is_consonant(left), "consonant_right": is_consonant(right),
                    }[op["trigger"]]
                    if trigger:
                        hits += 1
            if not (0 < hits < total):
                return False
        if kind == "word_filter":
            kept = len(pst.words)
            if kept < 2 or kept > len(instance["tokens"]) - 1:
                return False
        if kind in {"swap", "drop_pos", "extract_stream"}:
            before, _ = run_state(dict(spec, ops=spec["ops"][:idx]), instance)
            for w in before.words:
                n = len(w.chars)
                if kind == "swap" and any(max(pair) > n for pair in op["pairs"]):
                    return False
                if kind == "drop_pos" and max(op["positions"]) > n:
                    return False
                if kind == "extract_stream" and op["p"] > n:
                    return False
        if any(len(w.chars) < 3 for w in pst.words):
            return False
    return True


STANDING_NOTE = (
    "For every letter movement use the cyclic alphabet: Z is followed by A and A is preceded by Z. "
    "For place-value work take A=1, B=2, ..., Z=26. The vowels are A, E, I, O, U."
)


def render_question(spec: dict, instance: dict) -> str:
    lines = ["Five groups are written from left to right as shown below."]
    lines.append("     ".join(f"{i}) {tok}" for i, tok in enumerate(instance["tokens"], 1)))
    lines.append("Apply the following steps in the order printed; each group keeps its original label throughout.")
    for i, op in enumerate(spec["ops"]):
        lines.append(f"Step {ROMAN[i]}. {op_desc(op)}")
    lines.append("Question. " + query_desc(spec["query"]))
    lines.append(STANDING_NOTE)
    return "\n".join(lines)


def render_explanation(spec: dict, trace: list[str], options: dict, correct_letter: str, value: str) -> str:
    parts: list[str] = []
    for i, op in enumerate(spec["ops"]):
        parts.append(f"Step {ROMAN[i]}: {op_desc(op)} This gives: {trace[i + 1]}.")
    parts.append(
        f"Applying the stated query to the final line yields {value}; hence option {correct_letter} is correct."
    )
    for letter in "ABCDE":
        if letter == correct_letter:
            continue
        parts.append(f"Option {letter} would follow only if {options[letter][1]}; that conflicts with the printed rule.")
    return " ".join(parts)


def independent_verify(spec: dict, instance: dict, options: dict, correct_letter: str) -> str | None:
    """Recompute from first principles with position tables; no renderer state is reused."""
    ist = i_initial(instance["tokens"])
    for op in spec["ops"]:
        ist = i_apply(ist, op)
    value = i_solve_query(ist, spec["query"], instance)
    matches = [letter for letter, (text, _) in options.items() if norm(text) == norm(value)]
    if matches != [correct_letter]:
        return None
    return value


# ---------------------------------------------------------------------------
# Strict anti-duplication screening (read-only)
# ---------------------------------------------------------------------------

STOP = set(
    "a an the and or of to in on at from with by for each every inside every group groups letters letter "
    "step steps question apply following order left right alphabet cyclic place value vowels vowel "
    "consonants consonant written as below shown printed stated use take which how many what report "
    "sequences sequence final original label labels up down after before comes comes".split()
)


def shingles(text: str) -> set[str]:
    tokens = [t for t in norm(text).split() if t not in STOP]
    if len(tokens) < 4:
        return set()
    return {" ".join(tokens[i:i + 4]) for i in range(len(tokens) - 3)}


def load_reference_items() -> tuple[list[tuple[str, str]], set[str], set[str]]:
    refs: list[tuple[str, str]] = []
    structures: set[str] = set()
    signatures: set[str] = set()
    base = BASE
    db = base / "all_db_questions.json"
    if db.exists():
        for q in json.loads(db.read_text(encoding="utf-8")).get("questions", []):
            text = q.get("question_text", "")
            if text:
                refs.append(("db", text))
    clerk = base / "existing_clerk_questions.json"
    if clerk.exists():
        for q in json.loads(clerk.read_text(encoding="utf-8")):
            if isinstance(q, dict) and q.get("question_text"):
                refs.append(("clerk", q["question_text"]))
    pdf = base / "pdf_questions_batch6.json"
    if pdf.exists():
        for q in json.loads(pdf.read_text(encoding="utf-8")).get("candidates", []):
            if q.get("question_text"):
                refs.append(("pdf", q["question_text"]))
    summary = base / "existing_summary.md"
    if summary.exists():
        for line in summary.read_text(encoding="utf-8", errors="replace").splitlines():
            if len(line.strip()) > 80 and ("?" in line or "alphabet" in line.lower()):
                refs.append(("summary", line))
    for parent in ("reasoning_batch", "reasoning_batch2", "reasoning_batch4", "reasoning_batch5"):
        folder = BASE.parent / parent
        if not folder.exists():
            continue
        for path in sorted(folder.glob("generated_ch*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                continue
            for row in data.get("questions", []):
                if row.get("question_text"):
                    refs.append((path.name, row["question_text"]))
                meta = row.get("source_meta") or {}
                if meta.get("structure_key"):
                    structures.add(meta["structure_key"])
                if meta.get("logic_signature"):
                    signatures.add(meta["logic_signature"])
    return refs, structures, signatures


def anti_dup_check(rows: list[dict]) -> list[str]:
    refs, structures, signatures = load_reference_items()
    index: dict[str, list[int]] = defaultdict(list)
    ref_shingles: list[set[str]] = []
    ref_norm: list[str] = []
    for i, (_, text) in enumerate(refs):
        sh = shingles(text)
        ref_shingles.append(sh)
        ref_norm.append(norm(text))
        for gram in sh:
            index[gram].append(i)
    problems: list[str] = []
    for row in rows:
        sid = row["source_id"]
        meta = row["source_meta"]
        if meta["structure_key"] in structures:
            problems.append(f"{sid}: structure_key reused from prior batch")
        if meta["logic_signature"] in signatures:
            problems.append(f"{sid}: logic_signature reused from prior batch")
        nt = norm(row["question_text"])
        sh = shingles(row["question_text"])
        candidates: Counter[int] = Counter()
        for gram in sh:
            for i in index.get(gram, ()):
                candidates[i] += 1
        for i, shared in candidates.items():
            if nt == ref_norm[i]:
                problems.append(f"{sid}: exact text match with reference {refs[i][0]}")
                break
            denom = min(len(sh), len(ref_shingles[i])) or 1
            if shared >= 8 and shared / denom >= 0.45:
                problems.append(f"{sid}: near-duplicate of {refs[i][0]} (shingle overlap {shared}/{denom})")
                break
    return problems


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------


def build_rows() -> list[dict]:
    rows: list[dict] = []
    used_signatures: set[str] = set()
    for exam, total in (("banking-clerk", 60), ("banking-po", 100)):
        for index in range(1, total + 1):
            family_idx = (index - 1) % len(FAMILY_DEFS)
            variant = ((index - 1) // len(FAMILY_DEFS)) + (0 if exam == "banking-clerk" else 6)
            spec = build_spec(family_idx, variant)
            difficulty = "MEDIUM" if (variant <= 2 if exam == "banking-clerk" else variant == 15) else "HARD"
            row = None
            for attempt in range(80):
                rng = random.Random(seed_for(exam, index, attempt))
                instance = make_instance(spec, rng)
                st, trace = run_state(spec, instance)
                if not instance_ok(spec, instance, st):
                    continue
                try:
                    correct_value = f_solve_query(st, spec["query"], instance)
                except (ValueError, IndexError, KeyError):
                    continue
                if not correct_value or norm(correct_value) in {"", "none"}:
                    continue
                flaws = available_flaws(spec)
                shift = attempt % len(flaws)
                ordered_flaws = flaws[shift:] + flaws[:shift]
                chosen: list[dict] = []
                wrong_values: list[str] = []
                for flaw in ordered_flaws:
                    fs = flawed_spec(spec, flaw)
                    try:
                        fst, _ = run_state(fs, instance)
                        wrong = f_solve_query(fst, fs["query"], instance)
                    except (ValueError, IndexError, KeyError):
                        continue
                    if norm(wrong) == norm(correct_value) or any(norm(wrong) == norm(v) for v in wrong_values):
                        continue
                    chosen.append(flaw)
                    wrong_values.append(wrong)
                    if len(chosen) == 4:
                        break
                if len(chosen) != 4:
                    continue
                flaw_names = sorted(flaw_label(f) for f in chosen)
                signature = signature_for(spec, flaw_names)
                if signature in used_signatures:
                    continue
                correct_letter = "ABCDE"[rng.randrange(5)]
                letters = [c for c in "ABCDE" if c != correct_letter]
                options: dict[str, tuple[str, str]] = {correct_letter: (correct_value, "")}
                for letter, flaw, wrong in zip(letters, chosen, wrong_values):
                    options[letter] = (wrong, flaw["why"])
                if len({norm(v[0]) for v in options.values()}) != 5:
                    continue
                try:
                    verified = independent_verify(spec, instance, options, correct_letter)
                except (ValueError, IndexError, KeyError):
                    verified = None
                if verified is None:
                    continue
                row = make_row(
                    chapter_no=CHAPTER_NO,
                    exam=exam,
                    index=index,
                    question_text=render_question(spec, instance),
                    options={letter: options[letter][0] for letter in "ABCDE"},
                    correct_option=correct_letter,
                    explanation=render_explanation(spec, trace, options, correct_letter, verified),
                    difficulty=difficulty,
                    logical_family=spec["family"],
                    structure_key=spec["structure_key"],
                    logic_signature=signature,
                    verification_method="independent_position_table_recomputation_with_misreading_elimination",
                    independent_key=correct_letter,
                    unique_solution=True,
                    pattern_source_files=PATTERN_FILES,
                )
                used_signatures.add(signature)
                break
            if row is None:
                raise SystemExit(f"failed to build {exam} {index}: {spec['family']} v{spec['variant']}")
            rows.append(row)
    return rows


def main() -> int:
    rows = build_rows()
    problems = anti_dup_check(rows)
    if problems:
        for p in problems[:20]:
            print("DEDUP FAIL", p)
        raise SystemExit(f"anti-duplication screening failed for {len(problems)} rows")
    write_dataset(CHAPTER_NO, rows)
    print("counts", dict(Counter(r["exam_slug"] for r in rows)))
    print("difficulty", dict(Counter((r["exam_slug"], r["difficulty"]) for r in rows)))
    print("families", len({r["source_meta"]["logical_family"] for r in rows}))
    print("structures", len({r["source_meta"]["structure_key"] for r in rows}))
    print("signatures", len({r["source_meta"]["logic_signature"] for r in rows}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
