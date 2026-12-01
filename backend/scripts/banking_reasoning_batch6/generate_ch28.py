# -*- coding: utf-8 -*-
"""Original Mains-level Order & Ranking puzzles (Chapter 28).

Design notes
------------
Each item is built as a *multi-clue* ordering puzzle over 6-8 distinct people.
The published text is rendered from a formal clue description; a completely
separate routine then parses that published text back into constraints and
exhaustively enumerates every permutation to recompute the answer.  A question
is kept only when exactly one initial order survives the clues, so the answer
after the stated insertion / removal / swap / reversal / move / overtake is
forced.  This verifier never reuses the generator's clue objects.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import pathlib
import random
import re
import sys
from collections import Counter, defaultdict

BASE = pathlib.Path(__file__).resolve().parents[2] / "data" / "imports" / "reasoning" / "batch6"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from batch6_common import CHAPTERS, make_row, write_dataset  # noqa: E402

CHAPTER_NO = 28
SLUG, CHAPTER_NAME = CHAPTERS[CHAPTER_NO]

# Names verified to have zero occurrences in the supplied DB snapshot, the
# existing clerk pool and the supplied PDF candidates.
NAMES = [
    "Ritvik", "Saanvi", "Ishanvi", "Devansh", "Udbhav", "Yogit", "Ayaan",
    "Chhavi", "Falak", "Harini", "Kavini", "Madhvi", "Navneet", "Paarit",
    "Qureshi", "Rohini", "Tanuja", "Varsha", "Waman", "Yashvi", "Advait",
    "Charvi", "Eesha", "Gayatri", "Himanshu", "Indira", "Jasmeet", "Komal",
    "Lakshya", "Nandini", "Oshin", "Parinita", "Rachit", "Snehal", "Tanmay",
    "Vibhor", "Yagnik", "Zankhana", "Barkha", "Eshwar", "Foram", "Gargi",
    "Hardik", "Irsha", "Kanishk", "Lavni", "Oindrila", "Prarthana", "Sushant",
    "Udayant", "Vaibhavi", "Yashraj", "Aarush", "Chirayu", "Drishti",
    "Ekansh", "Fiona", "Gouri", "Hritik", "Ishita", "Jaivik", "Kaushik",
    "Nayan", "Pragya", "Tirth", "Vaishnavi", "Yuvraj",
]
NAME_SET = set(NAMES)
NUMWORD = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six",
           7: "Seven", 8: "Eight", 9: "Nine"}
WORDNUM = {v.lower(): k for k, v in NUMWORD.items()}

CONTEXTS = {
    "row": {"forward": "left", "backward": "right", "unit": "candidates"},
    "merit": {"forward": "top", "backward": "bottom", "unit": "candidates"},
    "queue": {"forward": "front", "backward": "back", "unit": "candidates"},
    "stack": {"forward": "top", "backward": "bottom", "unit": "files"},
}
FORWARD_SIDES = {"left", "top", "front"}
BACKWARD_SIDES = {"right", "bottom", "back"}

# Family -> structural recipe.  The variant changes slots, operations and the
# queried attribute, not merely the surface wording or the numbers.
FAMILIES = [
    dict(name="dual_anchor_two_side", context="row", n=(6, 7),
         types=["abs", "abs", "between", "imm", "before", "notadj"],
         ops=["swap", "none", "advance"], queries=["pos", "who", "between"]),
    dict(name="gap_chain_deduction", context="row", n=(6, 7),
         types=["between", "between", "gap_eq", "imm", "before", "abs"],
         ops=["swap", "advance", "none"], queries=["between", "pos", "diff"]),
    dict(name="insertion_shift_deduction", context="row", n=(6, 7),
         types=["abs", "between", "imm", "before", "notadj", "ends"],
         ops=["insert"], queries=["pos", "who", "count_before"]),
    dict(name="withdrawal_rank_deduction", context="merit", n=(6, 7),
         types=["abs", "between", "imm", "before", "ends", "parity"],
         ops=["remove"], queries=["pos", "count_before", "who"]),
    dict(name="two_stage_exchange", context="merit", n=(7, 8),
         types=["abs", "abs", "between", "between", "imm", "before"],
         ops=["swap", "move", "reverse"], queries=["pos", "between", "who"]),
    dict(name="reversal_case_analysis", context="row", n=(7, 8),
         types=["imm", "imm", "between", "before", "before", "case", "abs"],
         ops=["reverse"], queries=["who", "next", "pos"]),
    dict(name="move_reinsertion", context="row", n=(7, 8),
         types=["abs", "between", "between", "imm", "imm", "before", "parity"],
         ops=["move"], queries=["pos", "who", "between"]),
    dict(name="block_gap_equality", context="stack", n=(7, 8),
         types=["block", "gap_eq", "between", "abs", "before", "notadj"],
         ops=["advance", "swap", "move"], queries=["pos", "count_before", "who"]),
    dict(name="queue_departure_arrival", context="queue", n=(6, 7),
         types=["abs", "abs", "between", "imm", "before", "atleast"],
         ops=["remove", "insert", "swap"], queries=["pos", "count_before", "next"]),
    dict(name="multi_case_synthesis", context="merit", n=(7, 8),
         types=["case", "notadj", "parity", "abs", "between", "between", "imm", "before"],
         ops=["swap", "reverse", "insert", "move"], queries=["trio", "diff", "who"]),
]

EXTRA_TYPES = ["between", "imm", "before", "notadj", "gap_eq", "abs", "case", "parity"]


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def ordinal(k: int) -> str:
    if 10 <= k % 100 <= 20:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(k % 10, "th")
    return f"{k}{suffix}"


def seed_for(*parts: object) -> int:
    text = "|".join(str(p) for p in parts)
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:12], 16)


def side_index(p: int, n: int, side: str) -> int:
    """Convert a 1-based named-side position into a 0-based canonical index."""
    return p - 1 if side in FORWARD_SIDES else n - p


def index_side(idx: int, n: int, side: str) -> int:
    return idx + 1 if side in FORWARD_SIDES else n - idx


# ---------------------------------------------------------------------------
# Clue construction from one hidden solution (generator-side only)
# ---------------------------------------------------------------------------

def clue_key(c: dict) -> tuple:
    t = c["type"]
    if t == "abs":
        return ("abs", c["a"], c["side"])
    if t == "between":
        return ("between", c["a"], c["b"])
    if t in ("imm_before", "imm_after", "before", "after"):
        return (t, c["a"], c["b"])
    if t == "gap_eq":
        return ("gap_eq", tuple(sorted((c["a"], c["b"]))), tuple(sorted((c["c"], c["d"]))))
    if t == "notadj":
        return ("notadj", c["a"], c["b"])
    if t == "block":
        return ("block", c["a"], c["b"], c["c"])
    if t == "case":
        return ("case", c["a"], c["b"])
    if t == "parity":
        return ("parity", c["a"], c["even"])
    if t == "ends":
        return ("ends", c["a"], c["at_end"])
    if t == "atleast":
        return ("atleast", c["a"], c["b"])
    raise ValueError(t)


def make_clue(ctype: str, sol: list[int], rng: random.Random, used: set,
              context: str, force_side: str | None = None) -> dict | None:
    n = len(sol)
    pos = {p: i for i, p in enumerate(sol)}
    ctx = CONTEXTS[context]
    for _ in range(90):
        if ctype == "abs":
            a = rng.randrange(n)
            side = force_side or rng.choice([ctx["forward"], ctx["backward"]])
            p = index_side(pos[a], n, side)
            c = {"type": "abs", "a": a, "side": side, "p": p}
        elif ctype == "between":
            a, b = rng.sample(range(n), 2)
            k = abs(pos[a] - pos[b]) - 1
            if k < 1:
                continue
            c = {"type": "between", "a": a, "b": b, "k": k}
        elif ctype == "imm":
            i = rng.randrange(n - 1)
            a, b = sol[i], sol[i + 1]
            if rng.random() < 0.5:
                a, b = b, a
            c = {"type": "imm_before" if pos[a] + 1 == pos[b] else "imm_after", "a": a, "b": b}
        elif ctype == "before":
            a, b = rng.sample(range(n), 2)
            if pos[a] < pos[b]:
                c = {"type": "before", "a": a, "b": b}
            else:
                c = {"type": "after", "a": a, "b": b}
        elif ctype == "gap_eq":
            pairs = [(x, y) for x in range(n) for y in range(x + 1, n)]
            gaps = defaultdict(list)
            for x, y in pairs:
                gaps[abs(pos[x] - pos[y])].append((x, y))
            usable = [v for v in gaps.values() if len(v) >= 2]
            if not usable:
                continue
            group = rng.choice(usable)
            p1, p2 = rng.sample(group, 2)
            if len(set(p1 + p2)) < 4:
                continue
            c = {"type": "gap_eq", "a": p1[0], "b": p1[1], "c": p2[0], "d": p2[1]}
        elif ctype == "notadj":
            a, b = rng.sample(range(n), 2)
            if abs(pos[a] - pos[b]) <= 1:
                continue
            c = {"type": "notadj", "a": a, "b": b}
        elif ctype == "block":
            i = rng.randrange(n - 2)
            c = {"type": "block", "a": sol[i], "b": sol[i + 1], "c": sol[i + 2]}
        elif ctype == "case":
            k = rng.choice([3, 4, 5])
            candidates = [(x, y) for x in range(n) for y in range(n)
                          if x != y and pos[y] - pos[x] in (1, k)]
            if not candidates:
                continue
            a, b = rng.choice(candidates)
            c = {"type": "case", "a": a, "b": b, "k": k}
        elif ctype == "parity":
            a = rng.randrange(n)
            c = {"type": "parity", "a": a, "even": (pos[a] % 2 == 0)}
        elif ctype == "ends":
            a = rng.randrange(n)
            c = {"type": "ends", "a": a, "at_end": pos[a] in (0, n - 1)}
        elif ctype == "atleast":
            k = rng.choice([2, 3])
            a, b = rng.sample(range(n), 2)
            if abs(pos[a] - pos[b]) - 1 < k:
                continue
            c = {"type": "atleast", "a": a, "b": b, "k": k}
        else:
            raise ValueError(ctype)
        if clue_key(c) not in used:
            return c
    return None


def build_clues(config: dict, sol: list[int], rng: random.Random,
                exam: str, variant: int) -> list[dict]:
    clues: list[dict] = []
    used: set = set()
    for ctype in config["types"]:
        c = make_clue(ctype, sol, rng, used, config["context"])
        if c is not None:
            used.add(clue_key(c))
            clues.append(c)
    if exam == "banking-po":
        # PO items deliberately carry two additional independent constraint
        # families, making them richer than their clerk counterparts.
        pool = EXTRA_TYPES[variant % len(EXTRA_TYPES):] + EXTRA_TYPES[:variant % len(EXTRA_TYPES)]
        added = 0
        for ctype in pool + pool:
            if added >= 2:
                break
            c = make_clue(ctype, sol, rng, used, config["context"])
            if c is not None:
                used.add(clue_key(c))
                clues.append(c)
                added += 1
    return clues


# ---------------------------------------------------------------------------
# Rendering (published text)
# ---------------------------------------------------------------------------

def render_intro(config: dict, n: int, names: list[str]) -> str:
    ctx = config["context"]
    listing = ", ".join(names[:n])
    unit = CONTEXTS[ctx]["unit"]
    if ctx == "row":
        tail = f"They stand in one horizontal row; position 1 is the {CONTEXTS[ctx]['forward']} end."
    elif ctx == "merit":
        tail = f"Ranks are 1 (best) to {n} (last); position 1 is the {CONTEXTS[ctx]['forward']} of the list."
    elif ctx == "queue":
        tail = f"They form one queue; position 1 is the {CONTEXTS[ctx]['forward']} of the queue."
    else:
        tail = f"They form one vertical stack; position 1 is the {CONTEXTS[ctx]['forward']}."
    return f"{NUMWORD[n]} {unit} — {listing} — are placed in one ordering. All positions are distinct. {tail}"


def render_clue(c: dict, names: list[str]) -> str:
    a = names[c["a"]]
    t = c["type"]
    if t == "abs":
        return f"{a} is {ordinal(c['p'])} from the {c['side']}."
    if t == "between":
        phrase = "person stands" if c["k"] == 1 else "people stand"
        return f"Exactly {c['k']} {phrase} between {a} and {names[c['b']]}."
    if t == "imm_before":
        return f"{a} is immediately before {names[c['b']]}."
    if t == "imm_after":
        return f"{a} is immediately after {names[c['b']]}."
    if t == "before":
        return f"{a} is somewhere before {names[c['b']]}."
    if t == "after":
        return f"{a} is somewhere after {names[c['b']]}."
    if t == "gap_eq":
        return (f"The number of people between {a} and {names[c['b']]} equals the number "
                f"of people between {names[c['c']]} and {names[c['d']]}.")
    if t == "notadj":
        return f"{a} is not immediately next to {names[c['b']]}."
    if t == "block":
        return f"{a}, {names[c['b']]} and {names[c['c']]} occupy three consecutive positions in that order."
    if t == "case":
        return f"{a} is either immediately before {names[c['b']]} or exactly {c['k']} positions before {names[c['b']]}."
    if t == "parity":
        return f"The number of people before {a} is {'even' if c['even'] else 'odd'}."
    if t == "ends":
        return (f"{a} occupies one of the two ends." if c["at_end"]
                else f"{a} does not occupy either end.")
    if t == "atleast":
        return f"At least {c['k']} people stand between {a} and {names[c['b']]}."
    raise ValueError(t)


def render_op(op: dict, names: list[str]) -> str:
    t = op["type"]
    if t == "none":
        return "No further change is made to the arrangement."
    if t == "insert":
        return (f"{names[op['x']]} is inserted immediately {op['dir']} {names[op['a']]}; "
                f"every position from {names[op['a']]} onward shifts by one.")
    if t == "remove":
        return f"{names[op['a']]} withdraws; everyone after {names[op['a']]} moves one place forward."
    if t == "swap":
        return f"{names[op['a']]} and {names[op['b']]} exchange their positions."
    if t == "reverse":
        return f"The block from {names[op['a']]} to {names[op['b']]}, inclusive, is reversed."
    if t == "move":
        return (f"{names[op['a']]} is moved to stand immediately {op['dir']} {names[op['b']]}, "
                f"and the people in between close the gap.")
    if t == "advance":
        return f"{names[op['a']]} overtakes the {op['k']} people immediately before {names[op['a']]}."
    raise ValueError(t)


def render_query(q: dict, names: list[str]) -> str:
    t = q["type"]
    if t == "pos":
        return f"After the changes, what is {names[q['a']]}'s position from the {q['side']}?"
    if t == "who":
        return f"After the changes, who is at position {ordinal(q['p'])} from the {q['side']}?"
    if t == "between":
        return f"After the changes, how many people are between {names[q['a']]} and {names[q['b']]}?"
    if t == "next":
        return f"After the changes, who is immediately before {names[q['a']]}?"
    if t == "count_before":
        return f"After the changes, how many people are before {names[q['a']]}?"
    if t == "trio":
        return (f"After the changes, which order lists {names[q['a']]}, {names[q['b']]} "
                f"and {names[q['c']]} from first to last?")
    if t == "diff":
        return f"After the changes, how many positions apart are {names[q['a']]} and {names[q['b']]}?"
    raise ValueError(t)


def render_question(config: dict, n: int, names: list[str], clues: list[dict],
                    op: dict, q: dict) -> str:
    numbered = "\n".join(f"{i + 1}. {render_clue(c, names)}" for i, c in enumerate(clues))
    return "\n\n".join([
        render_intro(config, n, names),
        "Clues (all of them apply to the initial arrangement):\n" + numbered,
        "Change made after the arrangement is fixed:\n" + render_op(op, names),
        "Question:\n" + render_query(q, names),
    ])


# ---------------------------------------------------------------------------
# Independent verifier: parse the published text, enumerate all permutations
# ---------------------------------------------------------------------------

TOKEN_RE = re.compile(r"[A-Z][a-z]+")
SIDE_CHOICE = "(?:left|right|top|bottom|front|back)"
ORD = "(?:st|nd|rd|th)"


def parse_question(text: str) -> dict:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    names: list[str] = []
    for line in lines:
        for token in TOKEN_RE.findall(line):
            if token in NAME_SET and token not in names:
                names.append(token)
    m = re.match(r"^(\w+) ", lines[0])
    if not m or m.group(1).lower() not in WORDNUM:
        raise ValueError("cannot parse headcount")
    n = WORDNUM[m.group(1).lower()]

    clue_lines = [re.sub(r"^\d+\.\s*", "", ln) for ln in lines if re.match(r"^\d+\.\s", ln)]
    clues: list[dict] = []
    for line in clue_lines:
        c = parse_clue(line)
        if c is None:
            raise ValueError(f"unparsed clue: {line}")
        clues.append(c)

    ci = next(i for i, ln in enumerate(lines) if ln.startswith("Change made after"))
    oi = next(i for i, ln in enumerate(lines) if ln == "Question:")
    op = parse_op(lines[ci + 1])
    q = parse_query(lines[oi + 1])
    return {"names": names, "n": n, "clues": clues, "op": op, "query": q}


def parse_clue(line: str) -> dict | None:
    patterns = [
        ("abs", rf"^([A-Z][a-z]+) is (\d+){ORD} from the ({SIDE_CHOICE})\.$",
         lambda m: {"type": "abs", "a": m[1], "p": int(m[2]), "side": m[3]}),
        ("between", r"^Exactly (\d+) (?:person stands|people stand) between ([A-Z][a-z]+) and ([A-Z][a-z]+)\.$",
         lambda m: {"type": "between", "a": m[2], "b": m[3], "k": int(m[1])}),
        ("imm_before", r"^([A-Z][a-z]+) is immediately before ([A-Z][a-z]+)\.$",
         lambda m: {"type": "imm_before", "a": m[1], "b": m[2]}),
        ("imm_after", r"^([A-Z][a-z]+) is immediately after ([A-Z][a-z]+)\.$",
         lambda m: {"type": "imm_after", "a": m[1], "b": m[2]}),
        ("before", r"^([A-Z][a-z]+) is somewhere before ([A-Z][a-z]+)\.$",
         lambda m: {"type": "before", "a": m[1], "b": m[2]}),
        ("after", r"^([A-Z][a-z]+) is somewhere after ([A-Z][a-z]+)\.$",
         lambda m: {"type": "after", "a": m[1], "b": m[2]}),
        ("gap_eq", r"^The number of people between ([A-Z][a-z]+) and ([A-Z][a-z]+) "
                   r"equals the number of people between ([A-Z][a-z]+) and ([A-Z][a-z]+)\.$",
         lambda m: {"type": "gap_eq", "a": m[1], "b": m[2], "c": m[3], "d": m[4]}),
        ("notadj", r"^([A-Z][a-z]+) is not immediately next to ([A-Z][a-z]+)\.$",
         lambda m: {"type": "notadj", "a": m[1], "b": m[2]}),
        ("block", r"^([A-Z][a-z]+), ([A-Z][a-z]+) and ([A-Z][a-z]+) occupy three "
                  r"consecutive positions in that order\.$",
         lambda m: {"type": "block", "a": m[1], "b": m[2], "c": m[3]}),
        ("case", r"^([A-Z][a-z]+) is either immediately before ([A-Z][a-z]+) or exactly "
                 r"(\d+) positions before ([A-Z][a-z]+)\.$",
         lambda m: {"type": "case", "a": m[1], "b": m[2], "k": int(m[3])
                    if m[2] == m[4] else None}),
        ("parity", r"^The number of people before ([A-Z][a-z]+) is (even|odd)\.$",
         lambda m: {"type": "parity", "a": m[1], "even": m[2] == "even"}),
        ("ends_in", r"^([A-Z][a-z]+) occupies one of the two ends\.$",
         lambda m: {"type": "ends", "a": m[1], "at_end": True}),
        ("ends_out", r"^([A-Z][a-z]+) does not occupy either end\.$",
         lambda m: {"type": "ends", "a": m[1], "at_end": False}),
        ("atleast", r"^At least (\d+) people stand between ([A-Z][a-z]+) and ([A-Z][a-z]+)\.$",
         lambda m: {"type": "atleast", "a": m[2], "b": m[3], "k": int(m[1])}),
    ]
    for _, pattern, build in patterns:
        m = re.fullmatch(pattern, line)
        if m:
            c = build(m)
            if c is not None:
                return c
    return None


def parse_op(line: str) -> dict:
    patterns = [
        ("none", r"^No further change is made to the arrangement\.$",
         lambda m: {"type": "none"}),
        ("insert", rf"^([A-Z][a-z]+) is inserted immediately (before|after) ([A-Z][a-z]+); "
                   rf"every position from \3 onward shifts by one\.$",
         lambda m: {"type": "insert", "x": m[1], "dir": m[2], "a": m[3]}),
        ("remove", r"^([A-Z][a-z]+) withdraws; everyone after \1 moves one place forward\.$",
         lambda m: {"type": "remove", "a": m[1]}),
        ("swap", r"^([A-Z][a-z]+) and ([A-Z][a-z]+) exchange their positions\.$",
         lambda m: {"type": "swap", "a": m[1], "b": m[2]}),
        ("reverse", r"^The block from ([A-Z][a-z]+) to ([A-Z][a-z]+), inclusive, is reversed\.$",
         lambda m: {"type": "reverse", "a": m[1], "b": m[2]}),
        ("move", rf"^([A-Z][a-z]+) is moved to stand immediately (before|after) ([A-Z][a-z]+), "
                 rf"and the people in between close the gap\.$",
         lambda m: {"type": "move", "a": m[1], "dir": m[2], "b": m[3]}),
        ("advance", r"^([A-Z][a-z]+) overtakes the (\d+) people immediately before \1\.$",
         lambda m: {"type": "advance", "a": m[1], "k": int(m[2])}),
    ]
    for _, pattern, build in patterns:
        m = re.fullmatch(pattern, line)
        if m:
            c = build(m)
            if c is not None:
                return c
    raise ValueError(f"unparsed operation: {line}")


def parse_query(line: str) -> dict:
    patterns = [
        ("pos", rf"^After the changes, what is ([A-Z][a-z]+)'s position from the ({SIDE_CHOICE})\?$",
         lambda m: {"type": "pos", "a": m[1], "side": m[2]}),
        ("who", rf"^After the changes, who is at position (\d+){ORD} from the ({SIDE_CHOICE})\?$",
         lambda m: {"type": "who", "p": int(m[1]), "side": m[2]}),
        ("between", r"^After the changes, how many people are between ([A-Z][a-z]+) and ([A-Z][a-z]+)\?$",
         lambda m: {"type": "between", "a": m[1], "b": m[2]}),
        ("next", r"^After the changes, who is immediately before ([A-Z][a-z]+)\?$",
         lambda m: {"type": "next", "a": m[1]}),
        ("count_before", r"^After the changes, how many people are before ([A-Z][a-z]+)\?$",
         lambda m: {"type": "count_before", "a": m[1]}),
        ("trio", r"^After the changes, which order lists ([A-Z][a-z]+), ([A-Z][a-z]+) "
                 r"and ([A-Z][a-z]+) from first to last\?$",
         lambda m: {"type": "trio", "a": m[1], "b": m[2], "c": m[3]}),
        ("diff", r"^After the changes, how many positions apart are ([A-Z][a-z]+) and ([A-Z][a-z]+)\?$",
         lambda m: {"type": "diff", "a": m[1], "b": m[2]}),
    ]
    for _, pattern, build in patterns:
        m = re.fullmatch(pattern, line)
        if m:
            return build(m)
    raise ValueError(f"unparsed query: {line}")


def clue_holds(c: dict, perm: list[int], name_to_slot: dict[str, int] | None = None) -> bool:
    pos = {person: i for i, person in enumerate(perm)}
    n = len(perm)

    def s(x):
        if isinstance(x, str) and name_to_slot is not None:
            return name_to_slot[x]
        return x

    a, b, c3, d = s(c.get("a")), s(c.get("b")), s(c.get("c")), s(c.get("d"))
    t = c["type"]
    if t == "abs":
        return pos[a] == side_index(c["p"], n, c["side"])
    if t == "between":
        return abs(pos[a] - pos[b]) - 1 == c["k"]
    if t == "imm_before":
        return pos[a] + 1 == pos[b]
    if t == "imm_after":
        return pos[a] - 1 == pos[b]
    if t == "before":
        return pos[a] < pos[b]
    if t == "after":
        return pos[a] > pos[b]
    if t == "gap_eq":
        return abs(pos[a] - pos[b]) == abs(pos[c3] - pos[d])
    if t == "notadj":
        return abs(pos[a] - pos[b]) != 1
    if t == "block":
        return pos[b] == pos[a] + 1 and pos[c3] == pos[a] + 2
    if t == "case":
        return pos[b] - pos[a] in (1, c["k"])
    if t == "parity":
        return (pos[a] % 2 == 0) == c["even"]
    if t == "ends":
        return (pos[a] in (0, n - 1)) == c["at_end"]
    if t == "atleast":
        return abs(pos[a] - pos[b]) - 1 >= c["k"]
    raise ValueError(t)


def apply_op(parsed: dict, perm: list[int]) -> list[int]:
    op = parsed["op"]
    idx = {name: i for i, name in enumerate(parsed["names"])}
    final = list(perm)
    t = op["type"]
    if t == "none":
        return final
    a = idx[op["a"]]
    if t == "insert":
        x = idx[op["x"]]
        at = final.index(a) + (0 if op["dir"] == "before" else 1)
        final.insert(at, x)
    elif t == "remove":
        final.pop(final.index(a))
    elif t == "swap":
        b = idx[op["b"]]
        i, j = final.index(a), final.index(b)
        final[i], final[j] = final[j], final[i]
    elif t == "reverse":
        b = idx[op["b"]]
        i, j = sorted((final.index(a), final.index(b)))
        final[i:j + 1] = reversed(final[i:j + 1])
    elif t == "move":
        b = idx[op["b"]]
        final.pop(final.index(a))
        at = final.index(b) + (0 if op["dir"] == "before" else 1)
        final.insert(at, a)
    elif t == "advance":
        i = final.index(a)
        final.insert(i - op["k"], final.pop(i))
    else:
        raise ValueError(t)
    return final


def answer_from_final(parsed: dict, final: list[int]) -> str | None:
    q = parsed["query"]
    names = parsed["names"]
    idx = {name: i for i, name in enumerate(names)}
    n = len(final)
    t = q["type"]
    if t == "pos":
        a = idx[q["a"]]
        p = index_side(final.index(a), n, q["side"])
        return f"{ordinal(p)} from the {q['side']}"
    if t == "who":
        p = q["p"]
        i = side_index(p, n, q["side"])
        return names[final[i]] if 0 <= i < n else None
    if t == "between":
        return str(abs(final.index(idx[q["a"]]) - final.index(idx[q["b"]])) - 1)
    if t == "next":
        i = final.index(idx[q["a"]])
        return names[final[i - 1]] if i > 0 else None
    if t == "count_before":
        return str(final.index(idx[q["a"]]))
    if t == "trio":
        slots = [idx[q["a"]], idx[q["b"]], idx[q["c"]]]
        return ", ".join(names[x] for x in final if x in slots)
    if t == "diff":
        return str(abs(final.index(idx[q["a"]]) - final.index(idx[q["b"]])))
    raise ValueError(t)


def brute_force_from_text(text: str) -> dict:
    """Completely independent solve: parse published text, enumerate, recompute."""
    parsed = parse_question(text)
    n = parsed["n"]
    name_to_slot = {name: i for i, name in enumerate(parsed["names"])}
    answer_counts: Counter = Counter()
    survivors: list[tuple[list[int], list[int]]] = []
    for perm in itertools.permutations(range(n)):
        if all(clue_holds(c, list(perm), name_to_slot) for c in parsed["clues"]):
            final = apply_op(parsed, list(perm))
            ans = answer_from_final(parsed, final)
            if ans is not None:
                survivors.append((list(perm), final))
                answer_counts[ans] += 1
    return {
        "parsed": parsed,
        "survivors": survivors,
        "answers": answer_counts,
        "permutations": math.factorial(n),
    }


# ---------------------------------------------------------------------------
# Building a concrete puzzle spec
# ---------------------------------------------------------------------------

def choose_op(kind: str, sol: list[int], rng: random.Random, n: int) -> dict:
    if kind == "none":
        return {"type": "none"}
    if kind == "insert":
        a = rng.randrange(n)
        return {"type": "insert", "x": n, "a": a, "dir": rng.choice(["before", "after"])}
    if kind == "remove":
        return {"type": "remove", "a": rng.randrange(n)}
    if kind == "swap":
        a, b = rng.sample(range(n), 2)
        return {"type": "swap", "a": a, "b": b}
    if kind == "reverse":
        i, j = sorted(rng.sample(range(n), 2))
        if j - i < 1:
            j = min(n - 1, i + 2)
        return {"type": "reverse", "a": sol[i], "b": sol[j]}
    if kind == "move":
        a, b = rng.sample(range(n), 2)
        return {"type": "move", "a": a, "b": b, "dir": rng.choice(["before", "after"])}
    if kind == "advance":
        a = rng.randint(1, n - 1)
        k = rng.randint(1, min(3, a))
        return {"type": "advance", "a": a, "k": k}
    raise ValueError(kind)


def hidden_final(sol: list[int], op: dict) -> list[int]:
    highest = max((op[k] for k in ("a", "b", "x") if k in op), default=-1)
    fake = {"op": op, "names": list(range(max(highest + 1, len(sol))))}
    return apply_op(fake, list(sol))


def choose_query(kind: str, sol: list[int], op: dict, rng: random.Random,
                 config: dict) -> dict | None:
    final = hidden_final(sol, op)
    n_final = len(final)
    ctx = config["context"]
    if kind == "pos":
        return {"type": "pos", "a": rng.randrange(len(sol)),
                "side": rng.choice([CONTEXTS[ctx]["forward"], CONTEXTS[ctx]["backward"]])}
    if kind == "who":
        return {"type": "who", "p": rng.randint(1, n_final),
                "side": rng.choice([CONTEXTS[ctx]["forward"], CONTEXTS[ctx]["backward"]])}
    if kind == "between":
        if n_final < 3:
            return None
        a, b = rng.sample(range(len(sol)), 2)
        return {"type": "between", "a": a, "b": b}
    if kind == "next":
        options = [person for person in final if final.index(person) > 0]
        if not options:
            return None
        return {"type": "next", "a": rng.choice(options)}
    if kind == "count_before":
        return {"type": "count_before", "a": rng.randrange(len(sol))}
    if kind == "trio":
        a, b, c = rng.sample(range(len(sol)), 3)
        return {"type": "trio", "a": a, "b": b, "c": c}
    if kind == "diff":
        a, b = rng.sample(range(len(sol)), 2)
        return {"type": "diff", "a": a, "b": b}
    raise ValueError(kind)


def canonical_structure(config: dict, clues: list[dict], op: dict, q: dict,
                        n: int) -> tuple[str, str]:
    def slot(x: int) -> str:
        return f"S{x}"

    def num() -> str:
        return "#"

    pieces: list[tuple] = []
    for c in clues:
        t = c["type"]
        if t == "abs":
            pieces.append(("abs", slot(c["a"]), c["side"], num()))
        elif t == "between":
            pieces.append(("between", slot(c["a"]), slot(c["b"]), num()))
        elif t in ("imm_before", "imm_after", "before", "after"):
            pieces.append((t, slot(c["a"]), slot(c["b"])))
        elif t == "gap_eq":
            pieces.append(("gap_eq", slot(c["a"]), slot(c["b"]), slot(c["c"]), slot(c["d"])))
        elif t == "notadj":
            pieces.append(("notadj", slot(c["a"]), slot(c["b"])))
        elif t == "block":
            pieces.append(("block", slot(c["a"]), slot(c["b"]), slot(c["c"])))
        elif t == "case":
            pieces.append(("case", slot(c["a"]), slot(c["b"]), num()))
        elif t == "parity":
            pieces.append(("parity", slot(c["a"]), "even" if c["even"] else "odd"))
        elif t == "ends":
            pieces.append(("ends", slot(c["a"]), c["at_end"]))
        elif t == "atleast":
            pieces.append(("atleast", slot(c["a"]), slot(c["b"]), num()))
    ot = op["type"]
    if ot == "insert":
        op_sig = ("op_insert", slot(op["x"]), slot(op["a"]), op["dir"])
    elif ot == "remove":
        op_sig = ("op_remove", slot(op["a"]))
    elif ot == "swap":
        op_sig = ("op_swap", slot(op["a"]), slot(op["b"]))
    elif ot == "reverse":
        op_sig = ("op_reverse", slot(op["a"]), slot(op["b"]))
    elif ot == "move":
        op_sig = ("op_move", slot(op["a"]), slot(op["b"]), op["dir"])
    elif ot == "advance":
        op_sig = ("op_advance", slot(op["a"]), num())
    else:
        op_sig = ("op_none",)
    qt = q["type"]
    if qt == "pos":
        q_sig = ("query_pos", slot(q["a"]), q["side"])
    elif qt == "who":
        q_sig = ("query_who", num(), q["side"])
    elif qt == "between":
        q_sig = ("query_between", slot(q["a"]), slot(q["b"]))
    elif qt == "next":
        q_sig = ("query_next", slot(q["a"]))
    elif qt == "count_before":
        q_sig = ("query_count_before", slot(q["a"]))
    elif qt == "trio":
        q_sig = ("query_trio", slot(q["a"]), slot(q["b"]), slot(q["c"]))
    else:
        q_sig = ("query_diff", slot(q["a"]), slot(q["b"]))
    canonical = [config["name"], CONTEXTS[config["context"]]["forward"],
                 sorted(pieces, key=lambda x: repr(x)), op_sig, q_sig, f"n{n}"]
    signature = hashlib.sha256(json.dumps(canonical, sort_keys=True).encode("utf-8")).hexdigest()
    structure = (f"{config['name']}|{ot}|{qt}|n{n}|c{len(clues)}|{signature[:14]}")
    return structure, signature


# ---------------------------------------------------------------------------
# Option construction
# ---------------------------------------------------------------------------

def build_options(q: dict, answer: str, names: list[str], final: list[int],
                  rng: random.Random, context: str) -> dict[str, str]:
    t = q["type"]
    values: list[str] = []
    if t == "pos":
        p = int(re.match(r"(\d+)", answer).group(1))
        side = q["side"]
        offsets = [1, -1, 2, -2, 3, -3, 4, -4]
        for d in offsets:
            cand = p + d
            if 1 <= cand <= len(final):
                values.append(f"{ordinal(cand)} from the {side}")
    elif t == "who":
        i = side_index(q["p"], len(final), q["side"])
        for d in [1, -1, 2, -2, 3, -3]:
            j = i + d
            if 0 <= j < len(final):
                values.append(names[final[j]])
    elif t == "next":
        i = final.index(names.index(answer))
        for d in [-1, 1, -2, 2, -3, 3]:
            j = i + d
            if 0 <= j < len(final):
                values.append(names[final[j]])
    elif t in ("between", "diff", "count_before"):
        base = int(answer)
        high = len(final) - 1
        for d in [-2, -1, 1, 2, 3, -3, 4]:
            cand = base + d
            if 0 <= cand <= high:
                values.append(str(cand))
    elif t == "trio":
        trio = [x.strip() for x in answer.split(",")]
        target = [names.index(x) for x in trio]
        for perm in itertools.permutations(target):
            candidate = ", ".join(names[x] for x in perm)
            if candidate != answer:
                values.append(candidate)
    else:
        raise ValueError(t)
    deduped: list[str] = []
    for v in values:
        if v != answer and v not in deduped:
            deduped.append(v)
    if len(deduped) < 4:
        raise ValueError("not enough plausible distractors")
    picked = rng.sample(deduped, 4)
    all_values = picked + [answer]
    rng.shuffle(all_values)
    return dict(zip("ABCDE", all_values))


def failure_reason(q: dict, answer: str, option: str, names: list[str]) -> str:
    t = q["type"]
    if t == "pos":
        return f"it assigns a different slot to the named person than the forced slot in {answer}"
    if t == "who":
        return f"the forced occupant of that position is {answer}"
    if t == "next":
        return f"the forced immediate predecessor is {answer}"
    if t == "between":
        return f"the surviving order leaves exactly {answer} people between them"
    if t == "diff":
        return f"the surviving order separates them by exactly {answer} positions"
    if t == "count_before":
        return f"the surviving order places exactly {answer} people before the named person"
    if t == "trio":
        return f"the surviving order gives the trio as {answer}"
    return "it contradicts the single surviving order"


# ---------------------------------------------------------------------------
# Anti-duplication corpus (read-only)
# ---------------------------------------------------------------------------

REFERENCE_PATHS = [
    BASE / "all_db_questions.json",
    BASE / "existing_clerk_questions.json",
    BASE / "pdf_questions_batch6.json",
]
for _batch in (2, 4, 5):
    _dir = BASE.parent / f"reasoning_batch{_batch}"
    if _dir.exists():
        REFERENCE_PATHS.extend(sorted(_dir.glob("generated_*.json")))


def extract_reference_texts() -> list[str]:
    texts: list[str] = []
    for path in REFERENCE_PATHS:
        try:
            data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            continue
        docs: list = []
        if isinstance(data, list):
            docs = data
        elif isinstance(data, dict):
            docs = list(data.get("questions") or data.get("candidates") or [])
        for doc in docs:
            if isinstance(doc, dict):
                text = doc.get("question_text") or doc.get("text") or ""
            else:
                text = str(doc)
            if text:
                texts.append(str(text))
    summary = BASE / "existing_summary.md"
    if summary.exists():
        texts.extend(line.strip() for line in summary.read_text(encoding="utf-8", errors="replace").splitlines()
                     if len(line.strip()) > 80)
    return texts


def masked_tokens(text: str) -> list[str]:
    text = re.sub(r"\d+", "#", text.lower())
    tokens = re.findall(r"[a-z]+|#", text)
    return [("NAME" if t in {n.lower() for n in NAMES} else t) for t in tokens]


def shingles(text: str, width: int = 5) -> set[str]:
    tokens = masked_tokens(text)
    return {" ".join(tokens[i:i + width]) for i in range(max(0, len(tokens) - width + 1))}


class DuplicateGuard:
    KEYWORDS = ("rank", "position", "between", "before", "after", "left", "right",
                "top", "bottom", "front", "back", "row", "queue", "order")

    def __init__(self) -> None:
        self.index: dict[str, set[int]] = defaultdict(set)
        self.sets: dict[int, set[str]] = {}
        texts = extract_reference_texts()
        for i, text in enumerate(texts):
            low = text.lower()
            if not any(k in low for k in self.KEYWORDS):
                continue
            sh = shingles(text)
            if len(sh) < 3:
                continue
            self.sets[i] = sh
            for g in sh:
                self.index[g].add(i)
        self.texts = texts

    def is_duplicate(self, text: str, threshold: float = 0.72) -> bool:
        sh = shingles(text)
        counts: Counter = Counter()
        for g in sh:
            for i in self.index.get(g, ()):
                counts[i] += 1
        for i, shared in counts.most_common(60):
            if shared < 4:
                break
            other = self.sets[i]
            containment = shared / min(len(sh), len(other))
            if containment >= threshold:
                return True
        return False


# ---------------------------------------------------------------------------
# Full generation
# ---------------------------------------------------------------------------

def generate_one(exam: str, idx: int, used_signatures: set[str],
                 guard: DuplicateGuard) -> dict:
    family_idx = idx % len(FAMILIES)
    variant = idx // len(FAMILIES)
    config = FAMILIES[family_idx]
    n = config["n"][0] if exam == "banking-clerk" else config["n"][1]
    for attempt in range(220):
        rng = random.Random(seed_for("ch28", exam, idx, attempt))
        chosen = rng.sample(NAMES, n + 1)
        names = chosen[:n] + [chosen[n]]  # last name is available for insertion
        sol = rng.sample(range(n), n)
        op_kind = config["ops"][variant % len(config["ops"])]
        op = choose_op(op_kind, sol, rng, n)
        q = choose_query(config["queries"][variant % len(config["queries"])], sol, op, rng, config)
        if q is None:
            continue
        clues = build_clues(config, sol, rng, exam, variant)
        extra_pool = EXTRA_TYPES[attempt % len(EXTRA_TYPES):] + EXTRA_TYPES[:attempt % len(EXTRA_TYPES)]
        for extra_type in extra_pool:
            solved = brute_force_text_helper(config, n, names, clues, op, q)
            if solved is not None and len(solved["survivors"]) == 1:
                break
            c = make_clue(extra_type, sol, rng, clue_set(clues), config["context"])
            if c is not None:
                clues.append(c)
        solved = brute_force_text_helper(config, n, names, clues, op, q)
        if solved is None or len(solved["survivors"]) != 1:
            continue
        if len(solved["answers"]) != 1:
            continue
        text = render_question(config, n, names, clues, op, q)
        structure, signature = canonical_structure(config, clues, op, q, n)
        if signature in used_signatures:
            continue
        if guard.is_duplicate(text):
            continue
        answer = next(iter(solved["answers"]))
        final = solved["survivors"][0][1]
        try:
            options = build_options(q, answer, names, final, rng, config["context"])
        except ValueError:
            continue
        correct = next(k for k, v in options.items() if v == answer)
        used_signatures.add(signature)
        return dict(config=config, n=n, names=names, clues=clues, op=op, query=q,
                    text=text, structure=structure, signature=signature,
                    solved=solved, answer=answer, options=options, correct=correct,
                    variant=variant, attempt=attempt)
    raise RuntimeError(f"could not build a unique puzzle for {exam} {idx}")


def clue_set(clues: list[dict]) -> set:
    return {clue_key(c) for c in clues}


def brute_force_text_helper(config: dict, n: int, names: list[str], clues: list[dict],
                            op: dict, q: dict) -> dict | None:
    text = render_question(config, n, names, clues, op, q)
    try:
        return brute_force_from_text(text)
    except (ValueError, IndexError):
        return None


def explanation_for(item: dict) -> str:
    solved = item["solved"]
    n = item["n"]
    names = item["names"]
    final = solved["survivors"][0][1]
    order = " > ".join(names[i] for i in solved["survivors"][0][0])
    final_order = " > ".join(names[i] for i in final)
    answer = item["answer"]
    wrong = [(k, v) for k, v in item["options"].items() if v != answer]
    reasons = "; ".join(
        f"{k} ({v}) fails because {failure_reason(item['query'], answer, v, names)}"
        for k, v in wrong
    )
    change = item["op"]["type"].replace("_", " ")
    return (
        f"Enumerating all {n}! = {solved['permutations']} possible initial orders and applying all "
        f"{len(item['clues'])} stated clues leaves exactly one arrangement: {order}. Applying the "
        f"{change} stage gives {final_order}, so the required value is {answer}. The other options "
        f"are eliminated: {reasons}."
    )


def main() -> None:
    guard = DuplicateGuard()
    used_signatures: set[str] = set()
    rows: list[dict] = []
    for exam, count in (("banking-clerk", 60), ("banking-po", 100)):
        for idx in range(count):
            item = generate_one(exam, idx, used_signatures, guard)
            difficulty = "MEDIUM" if exam == "banking-clerk" and item["n"] == 6 and len(item["clues"]) <= 6 else "HARD"
            explanation = explanation_for(item)
            method = (
                f"Independent regex parse of published clues and change, exhaustive enumeration of all "
                f"{item['n']}! = {item['solved']['permutations']} permutations, {len(item['solved']['survivors'])} "
                f"surviving order; answer recomputed from the post-change state"
            )
            rows.append(make_row(
                chapter_no=CHAPTER_NO,
                exam=exam,
                index=idx,
                question_text=item["text"],
                options=item["options"],
                correct_option=item["correct"],
                explanation=explanation,
                difficulty=difficulty,
                logical_family=item["config"]["name"],
                structure_key=item["structure"],
                logic_signature=item["signature"],
                verification_method=method,
                independent_key=item["correct"],
                unique_solution=True,
            ))
    write_dataset(CHAPTER_NO, rows)
    print("FAMILIES", len({r["source_meta"]["logical_family"] for r in rows}))
    print("DIFFICULTY", dict(Counter((r["exam_slug"], r["difficulty"]) for r in rows)))


if __name__ == "__main__":
    main()
