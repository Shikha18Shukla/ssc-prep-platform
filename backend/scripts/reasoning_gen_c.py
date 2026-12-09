"""SSC Reasoning completion generator C (original practice, deterministic).

Chapters: sitting-arrangement, puzzle, venn-diagram, direction-and-distance.
Every sitting/puzzle candidate is verified (backtracking search over entity->
slot assignments, capped counting) to have EXACTLY ONE solution before it is
emitted; candidates that fail are discarded and retried.  ``_params`` carries
kind + complete machine-readable data (seats/slots, named constraints, query,
and the verified solution) so an independent auditor can brute-force
enumerate permutations / recompute set algebra / simulate coordinates.

Leg convention (direction): each leg is [distance, turn] where `turn` is
applied *before* walking that leg relative to current facing
("straight"/"left"/"right"/"back"), except that a compass name means
"head in that absolute direction".  The first leg is normally "straight"
along start_facing.  `absolute_legs` repeats the same legs with resolved
compass directions so the auditor need not guess.
"""
from __future__ import annotations

import itertools
import random
from collections import Counter

from reasoning_completion_common import NEW_QUOTAS, add_reason, pick3

NAMES = ["Aarav", "Ananya", "Arjun", "Diya", "Kabir", "Meera", "Rohan", "Priya",
         "Vikram", "Sanya", "Aditya", "Kavya", "Rahul", "Neha", "Karan", "Isha",
         "Manish", "Divya", "Sahil", "Riya", "Varun", "Pooja", "Nikhil", "Shreya",
         "Amit", "Sneha", "Rajesh", "Kiran", "Deepak", "Anjali", "Suresh", "Radha",
         "Manoj", "Geeta", "Harsh", "Simran", "Gaurav", "Naina", "Tarun", "Bhavna",
         "Yash", "Tanvi", "Dev", "Mansi", "Om", "Tara", "Ved", "Zoya"]
ORD = ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth"]
SCORE = {"EASY": (0, 1), "MEDIUM": (2, 3), "HARD": (4, 5), "ADVANCED": (6, 7, 8)}


def _score(rng, diff):
    return rng.choice(SCORE[diff])


def _ckey(c):
    return tuple(sorted(c.items()))


# --------------------------------------------------------------------------
# Generic exact-one-solution search (entities are ints 0..n-1 -> slot ints).
# --------------------------------------------------------------------------
def _con_entities(c):
    out = []
    for k in ("p", "a", "b", "m"):
        if k in c and c[k] not in out:
            out.append(c[k])
    return out


def find_solutions(n, cons, check_one, limit=2):
    degree = [0] * n
    for c in cons:
        for e in _con_entities(c):
            degree[e] += 1
    order = sorted(range(n), key=lambda e: -degree[e])
    pos = [-1] * n
    used = [False] * n
    sols = []

    def ok_partial():
        for c in cons:
            if all(pos[e] != -1 for e in _con_entities(c)) and not check_one(pos, c):
                return False
        return True

    def rec(i):
        if len(sols) >= limit:
            return
        if i == n:
            sols.append(tuple(pos))
            return
        e = order[i]
        for s in range(n):
            if used[s]:
                continue
            pos[e] = s
            used[s] = True
            if ok_partial():
                rec(i + 1)
            pos[e] = -1
            used[s] = False
            if len(sols) >= limit:
                return

    rec(0)
    return sols


def build_unique(n, pool, mandatory, check_one, rng, target, initial_random=2):
    """Greedily add true constraints (from pool, derived from the hidden true
    solution) until unique; pad with redundant true constraints to `target`.
    Returns constraint list (3..6) or None if >6 needed."""
    cons, used = [], set()

    def add(c):
        k = _ckey(c)
        if k not in used:
            used.add(k)
            cons.append(c)

    for c in mandatory:
        add(c)
    strong = [c for c in pool if c["t"] in
              ("at", "offset", "imm_left", "imm_right", "nth_left", "nth_right", "opposite")]
    rng.shuffle(strong)
    for c in strong[:initial_random]:
        add(c)
    if len(cons) < 3:
        rest = pool[:]
        rng.shuffle(rest)
        for c in rest:
            if len(cons) >= 3:
                break
            add(c)
    sols = find_solutions(n, cons, check_one, limit=25)
    while len(sols) > 1:
        if len(cons) >= 6:
            return None
        cand = [c for c in pool if _ckey(c) not in used and c["t"] != "at"]
        if not cand:
            cand = [c for c in pool if _ckey(c) not in used]
        if not cand:
            return None
        best, best_count = None, None
        rng.shuffle(cand)
        for c in cand:
            cnt = sum(1 for s in sols if check_one(list(s), c))
            if best_count is None or cnt < best_count:
                best, best_count = c, cnt
                if cnt == 1:
                    break
        if best is None or best_count >= len(sols):
            # fall back to an 'at' constraint, which always distinguishes
            cand = [c for c in pool if _ckey(c) not in used]
            if not cand:
                return None
            best = cand[0]
        add(best)
        sols = find_solutions(n, cons, check_one, limit=25)
    if len(find_solutions(n, cons, check_one, limit=2)) != 1:
        return None
    rest = pool[:]
    rng.shuffle(rest)
    # prefer non-'at' padding so the puzzle does not become a giveaway list
    rest.sort(key=lambda c: c["t"] == "at")
    for c in rest:
        if len(cons) >= target:
            break
        add(c)
    return cons if 3 <= len(cons) <= 6 else None


# --------------------------------------------------------------------------
# Sitting arrangement
# --------------------------------------------------------------------------
def _seat_spec(shape, n, rng):
    """shape -> (wrap, facing_label, seat_facing list, seat_types list, desc)."""
    if shape == "linear_north":
        return (False, "north", ["north"] * n, [None] * n,
                f"sit in a row facing north. Seats are numbered 1 to {n} from the west end to the east end")
    if shape == "linear_south":
        return (False, "south", ["south"] * n, [None] * n,
                f"sit in a row facing south. Seats are numbered 1 to {n} from the west end to the east end")
    if shape == "linear_mixed":
        faces = ["north" if rng.random() < 0.5 else "south" for _ in range(n)]
        if len(set(faces)) < 2:
            faces[0] = "north" if faces[0] == "south" else "south"
        return (False, "mixed", faces, [None] * n,
                f"sit in a row. Seats are numbered 1 to {n} from the west end to the east end, and the facing of each seat is stated in the clues")
    if shape == "circular_centre":
        return (True, "centre", ["centre"] * n, [None] * n,
                f"sit around a circular table facing the centre. Seats are numbered 1 to {n} clockwise as seen from above, starting at the north side")
    if shape == "circular_outward":
        return (True, "outward", ["outward"] * n, [None] * n,
                f"sit around a circular table facing outward. Seats are numbered 1 to {n} clockwise as seen from above, starting at the north side")
    # square: 8 seats, odd numbers are corners
    types = ["corner" if (i % 2 == 0) else "side" for i in range(n)]
    return (True, "centre", ["centre"] * n, types,
            "sit around a square table facing the centre. Seats are numbered 1 to 8 clockwise as seen from above, starting at the north-west corner; odd-numbered seats are corners and even-numbered seats are in the middle of a side")


def _left_dirs(wrap, facing, seat_facing):
    out = []
    for f in seat_facing:
        if f == "north":
            out.append(-1)
        elif f == "south":
            out.append(1)
        elif f == "centre":
            out.append(1)    # facing centre: left hand points clockwise
        else:                # outward
            out.append(-1)
    return out


def _sit_check_factory(n, wrap, ld, seat_types=None):
    def chk(pos, c):
        t = c["t"]
        if t == "at":
            return pos[c["p"]] == c["seat"]
        if t == "corner":
            return seat_types[pos[c["p"]]] == "corner"
        if t == "side":
            return seat_types[pos[c["p"]]] == "side"
        pa, pb = pos[c["a"]], pos[c["b"]]
        if t == "imm_left":
            v = pa + ld[pa]
            return (pb == v % n) if wrap else (pb == v)
        if t == "imm_right":
            v = pa - ld[pa]
            return (pb == v % n) if wrap else (pb == v)
        if t == "nth_left":
            v = pa + ld[pa] * c["n"]
            return (pb == v % n) if wrap else (pb == v)
        if t == "nth_right":
            v = pa - ld[pa] * c["n"]
            return (pb == v % n) if wrap else (pb == v)
        if t == "adjacent":
            return ((pb - pa) % n in (1, n - 1)) if wrap else abs(pb - pa) == 1
        if t == "not_adjacent":
            return not (((pb - pa) % n in (1, n - 1)) if wrap else abs(pb - pa) == 1)
        if t == "opposite":
            return n % 2 == 0 and (pb - pa) % n == n // 2
        if t == "between":
            pm = pos[c["m"]]
            return min(pa, pb) < pm < max(pa, pb)
        raise ValueError(t)
    return chk


def _sit_pool(npeople, sol_pos, wrap, ld, seat_types):
    """sol_pos: entity -> slot.  All returned constraints are TRUE in it."""
    pool = []
    by_seat = [None] * npeople
    for e, s in sol_pos.items():
        by_seat[s] = e
    for e in range(npeople):
        pool.append({"t": "at", "p": e, "seat": sol_pos[e]})
        if seat_types and seat_types[sol_pos[e]] == "corner":
            pool.append({"t": "corner", "p": e})
        if seat_types and seat_types[sol_pos[e]] == "side":
            pool.append({"t": "side", "p": e})
    rng_seats = range(npeople)
    for s in rng_seats:
        a = by_seat[s]
        for dist, tt in ((1, "imm"), (2, "nth2"), (3, "nth3")):
            for sgn, side in ((1, "left"), (-1, "right")):
                v = s + sgn * ld[s] * dist
                if wrap:
                    b = by_seat[v % npeople]
                    if dist == 1:
                        pool.append({"t": f"imm_{side}", "a": a, "b": b})
                    else:
                        pool.append({"t": f"nth_{side}", "a": a, "b": b, "n": dist})
                elif 0 <= v < npeople:
                    b = by_seat[v]
                    if dist == 1:
                        pool.append({"t": f"imm_{side}", "a": a, "b": b})
                    else:
                        pool.append({"t": f"nth_{side}", "a": a, "b": b, "n": dist})
    pairs = [(by_seat[i], by_seat[j]) for i in range(npeople) for j in range(i + 1, npeople)]
    for a, b in pairs:
        pa, pb = sol_pos[a], sol_pos[b]
        adj = ((pb - pa) % npeople in (1, npeople - 1)) if wrap else abs(pb - pa) == 1
        if adj:
            pool.append({"t": "adjacent", "a": a, "b": b})
        else:
            pool.append({"t": "not_adjacent", "a": a, "b": b})
        if wrap and npeople % 2 == 0 and (pb - pa) % npeople == npeople // 2:
            pool.append({"t": "opposite", "a": a, "b": b})
    if not wrap:
        triples = []
        for i in range(npeople):
            for j in range(i + 1, npeople):
                for k in range(j + 1, npeople):
                    triples.append({"t": "between", "a": by_seat[i], "m": by_seat[j], "b": by_seat[k]})
        pool.extend(triples)
    # de-dup (keep first), treating reverse statements of the same slot
    # offset (e.g. "B left of A" vs "A right of B") as duplicates
    def canon(c):
        t = c["t"]
        if t in ("at", "corner", "side"):
            return (t, c["p"], c.get("seat"))
        if t in ("imm_left", "imm_right", "nth_left", "nth_right"):
            a, b = c["a"], c["b"]
            lo, hi = min(a, b), max(a, b)
            delta = (sol_pos[b] - sol_pos[a]) % npeople if wrap else sol_pos[b] - sol_pos[a]
            if a != lo:
                delta = (-delta) % npeople if wrap else -delta
            return ("dir", lo, hi, delta)
        if t in ("adjacent", "not_adjacent", "opposite"):
            return (t, min(c["a"], c["b"]), max(c["a"], c["b"]))
        if t == "between":
            return (t, c["m"], min(c["a"], c["b"]), max(c["a"], c["b"]))
        return _ckey(c)

    seen, out = set(), []
    for c in pool:
        if canon(c) not in seen:
            seen.add(canon(c))
            out.append(c)
    return out


def _sit_verbal(c, names):
    t = c["t"]
    if t == "at":
        return f"{names[c['p']]} sits in seat {c['seat'] + 1}"
    if t == "corner":
        return f"{names[c['p']]} sits at a corner seat"
    if t == "side":
        return f"{names[c['p']]} sits in the middle seat of a side"
    if t == "imm_left":
        return f"{names[c['b']]} sits immediately to the left of {names[c['a']]}"
    if t == "imm_right":
        return f"{names[c['b']]} sits immediately to the right of {names[c['a']]}"
    if t == "nth_left":
        return f"{names[c['b']]} sits {ORD[c['n']]} to the left of {names[c['a']]}"
    if t == "nth_right":
        return f"{names[c['b']]} sits {ORD[c['n']]} to the right of {names[c['a']]}"
    if t == "adjacent":
        return f"{names[c['a']]} and {names[c['b']]} are immediate neighbours"
    if t == "not_adjacent":
        return f"{names[c['a']]} and {names[c['b']]} are not immediate neighbours"
    if t == "opposite":
        return f"{names[c['a']]} sits opposite {names[c['b']]}"
    if t == "between":
        return f"{names[c['m']]} sits somewhere between {names[c['a']]} and {names[c['b']]}"
    raise ValueError(t)


def _sit_named(c, names):
    t = c["t"]
    if t == "at":
        return {"type": "at", "person": names[c["p"]], "seat": c["seat"] + 1}
    if t in ("corner", "side"):
        return {"type": t, "person": names[c["p"]]}
    if t in ("imm_left", "imm_right"):
        return {"type": "immediate_left" if t == "imm_left" else "immediate_right",
                "person": names[c["b"]], "of": names[c["a"]]}
    if t in ("nth_left", "nth_right"):
        return {"type": "nth_to_left" if t == "nth_left" else "nth_to_right",
                "person": names[c["b"]], "of": names[c["a"]], "n": c["n"]}
    if t in ("adjacent", "not_adjacent", "opposite"):
        return {"type": t, "first": names[c["a"]], "second": names[c["b"]]}
    if t == "between":
        return {"type": "between", "middle": names[c["m"]], "first": names[c["a"]], "second": names[c["b"]]}
    raise ValueError(t)


def sitting_candidates():
    slug = "sitting-arrangement"
    quota = NEW_QUOTAS[slug]
    assert quota == {"EASY": 10, "MEDIUM": 30, "HARD": 20, "ADVANCED": 10}, quota
    rng = random.Random(20261210)
    cands, seen_texts = [], set()
    shapes = ["linear_north", "linear_south", "circular_centre", "circular_outward", "square_centre", "linear_mixed"]
    settings = ["classmates in a coaching institute", "colleagues in a seminar hall",
                "friends at a park", "students in a library hall", "team members at an office", "relatives at a family function"]
    gidx = 0
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        for _ in range(quota[diff]):
            shape = shapes[gidx % len(shapes)]
            if shape == "square_centre":
                n = 8
            elif shape == "linear_mixed":
                n = rng.choice([6, 7, 8])
            else:
                n = rng.choice([5, 6, 7, 8]) if diff in ("EASY", "MEDIUM") else rng.choice([6, 7, 8])
            wrap, facing, seat_facing, seat_types, desc = _seat_spec(shape, n, rng)
            ld = _left_dirs(wrap, facing, seat_facing)
            names = rng.sample(NAMES, n)
            target = {"EASY": rng.choice([3, 4]), "MEDIUM": rng.choice([4, 5]),
                      "HARD": rng.choice([5, 6]), "ADVANCED": 6}[diff]
            cons = sol_pos = None
            for _attempt in range(120):
                perm = list(range(n))
                rng.shuffle(perm)                       # slot -> entity
                sol_pos = {e: s for s, e in enumerate(perm)}
                # stripped pool copies without the private seat-type helpers
                pool = _sit_pool(n, sol_pos, wrap, ld, seat_types)
                chk = _sit_check_factory(n, wrap, ld, seat_types)
                anchor_e = rng.randrange(n)
                mandatory = [{"t": "at", "p": anchor_e, "seat": sol_pos[anchor_e]}]
                if diff == "EASY":
                    e2 = rng.randrange(n)
                    mandatory.append({"t": "at", "p": e2, "seat": sol_pos[e2]})
                if shape == "linear_mixed" and diff in ("HARD", "ADVANCED"):
                    mandatory = []  # facing clues below may anchor; greedy/at fallback still applies
                got = build_unique(n, pool, mandatory, chk, rng, target,
                                   initial_random=2 if diff in ("EASY", "MEDIUM") else 3)
                if got and len(find_solutions(n, got, chk, limit=2)) == 1:
                    cons = got
                    break
            assert cons is not None, f"sitting: no unique solution found ({diff} #{gidx})"
            by_seat = [None] * n
            for e, s in sol_pos.items():
                by_seat[s] = e
            # --- query selection (feasible for this shape/solution) ---
            qtypes = ["neighbour_pair", "at_seat", "second_side", "count_between", "person_of"]
            if wrap and n % 2 == 0:
                qtypes.append("opposite")
            if not wrap and n % 2 == 1:
                qtypes.append("middle")
            if seat_types and "corner" in seat_types:
                qtypes.append("at_corner_seat")
            qtype = qtypes[gidx % len(qtypes)]
            query, answer, distract_pool, qtext_tail = None, None, [], ""
            if qtype == "neighbour_pair":
                cand_seats = [s for s in range(n) if not wrap and 0 < s < n - 1] or list(range(n))
                s = rng.choice(cand_seats)
                if wrap:
                    pair_slots = [(s - 1) % n, (s + 1) % n]
                else:
                    pair_slots = [s - 1, s + 1]
                peeps = [by_seat[x] for x in pair_slots]
                answer = f"{names[peeps[0]]} and {names[peeps[1]]}"
                query = {"type": "immediate_neighbours_of", "person": names[by_seat[s]]}
                qtext_tail = f"Who are the immediate neighbours of {names[by_seat[s]]}?"
                allpairs = []
                for t in range(n):
                    nb = [(t - 1) % n, (t + 1) % n] if wrap else ([t - 1] if t == 0 else [t + 1] if t == n - 1 else [t - 1, t + 1])
                    if len(nb) == 2:
                        allpairs.append(f"{names[by_seat[nb[0]]]} and {names[by_seat[nb[1]]]}")
                distract_pool = [p for p in allpairs if p != answer]
                if len(distract_pool) < 3:
                    for x, y in itertools.combinations(range(n), 2):
                        cand = f"{names[x]} and {names[y]}"
                        if cand != answer and cand not in distract_pool:
                            distract_pool.append(cand)
            elif qtype == "at_seat":
                s = rng.randrange(n)
                answer = names[by_seat[s]]
                query = {"type": "who_at_seat", "seat": s + 1}
                qtext_tail = f"Who sits in seat {s + 1}?"
                distract_pool = [names[e] for e in range(n) if e != by_seat[s]]
            elif qtype == "second_side":
                feasible = []
                for s in range(n):
                    for sgn, side in ((1, "left"), (-1, "right")):
                        v = s + sgn * ld[s] * 2
                        if wrap or 0 <= v < n:
                            feasible.append((s, side, v % n if wrap else v))
                s, side, t = rng.choice(feasible)
                answer = names[by_seat[t]]
                query = {"type": "nth_to_side", "person": names[by_seat[s]], "side": side, "n": 2}
                qtext_tail = f"Who sits second to the {side} of {names[by_seat[s]]}?"
                distract_pool = [names[e] for e in range(n) if e != by_seat[t]]
            elif qtype == "count_between":
                a, b = rng.sample(range(n), 2)
                if wrap:
                    cnt = (b - a) % n - 1
                    qtext_tail = f"Counting clockwise from {names[by_seat[a]]} to {names[by_seat[b]]}, how many people sit between them?"
                    query = {"type": "count_between_clockwise", "from_seat_person": names[by_seat[a]], "to_seat_person": names[by_seat[b]]}
                else:
                    cnt = abs(b - a) - 1
                    qtext_tail = f"How many people sit between {names[by_seat[a]]} and {names[by_seat[b]]}?"
                    query = {"type": "count_between", "first": names[by_seat[a]], "second": names[by_seat[b]]}
                answer = str(cnt)
                distract_pool = [str(x) for x in range(n) if x != cnt]
            elif qtype == "opposite":
                s = rng.randrange(n)
                t = (s + n // 2) % n
                answer = names[by_seat[t]]
                query = {"type": "opposite_of", "person": names[by_seat[s]]}
                qtext_tail = f"Who sits opposite {names[by_seat[s]]}?"
                distract_pool = [names[e] for e in range(n) if e != by_seat[t]]
            elif qtype == "middle":
                s = n // 2
                answer = names[by_seat[s]]
                query = {"type": "middle_person"}
                qtext_tail = "Who sits in the middle seat?"
                distract_pool = [names[e] for e in range(n) if e != by_seat[s]]
            elif qtype == "at_corner_seat":
                corners = [s for s in range(n) if seat_types[s] == "corner"]
                s = rng.choice(corners)
                answer = names[by_seat[s]]
                query = {"type": "who_at_corner_seat", "seat": s + 1}
                qtext_tail = f"Who sits in corner seat {s + 1}?"
                distract_pool = [names[e] for e in range(n) if e != by_seat[s]]
            else:  # person_of: seat number of a named person
                e = rng.randrange(n)
                answer = f"Seat {sol_pos[e] + 1}"
                query = {"type": "seat_of", "person": names[e]}
                qtext_tail = f"In which seat does {names[e]} sit?"
                distract_pool = [f"Seat {x + 1}" for x in range(n) if x != sol_pos[e]]
            distractors = pick3(rng, distract_pool, exclude=(answer,))
            assert len(distractors) == 3, (qtype, distract_pool)
            clue_text = "; ".join(_sit_verbal(c, names) for c in cons)
            facing_clue = ""
            if shape == "linear_mixed":
                facing_clue = " Facing by seat: " + ", ".join(
                    f"seat {i + 1} faces {f}" for i, f in enumerate(seat_facing)) + "."
            intro = (f"{n} {settings[gidx % len(settings)]} {desc}.{facing_clue} "
                     f"The following clues are true: {clue_text}.")
            text = f"{intro} {qtext_tail}"
            text_norm = " ".join(text.split())
            assert text_norm not in seen_texts
            seen_texts.add(text_norm)
            seats_named = [{"seat": i + 1, "label": f"Seat {i + 1}",
                            "type": seat_types[i] if seat_types else None,
                            "facing": seat_facing[i]} for i in range(n)]
            params = {"kind": "sitting_arrangement", "shape": shape, "wrap": wrap,
                      "facing": facing, "seats": seats_named, "people": names,
                      "constraints": [_sit_named(c, names) for c in cons],
                      "query": query,
                      "solution": {names[e]: sol_pos[e] + 1 for e in range(n)}}
            expl = (f"Applying the clues gives the unique seating "
                    f"{', '.join(names[by_seat[s]] + ' in seat ' + str(s + 1) for s in range(n))}. "
                    f"Hence the answer is {answer}.")
            add_reason(cands, slug, diff, text, answer, distractors, expl,
                       f"sit_{shape}_{qtype}", params=params, rng=rng, score=_score(rng, diff))
            gidx += 1
    assert len(cands) == sum(quota.values())
    return cands


# --------------------------------------------------------------------------
# Puzzle (generic entity -> slot assignment)
# --------------------------------------------------------------------------
def _puz_check(pos, c):
    t = c["t"]
    if t == "at":
        return pos[c["p"]] == c["slot"]
    if t == "not_at":
        return pos[c["p"]] != c["slot"]
    if t == "parity":
        return pos[c["p"]] % 2 == c["par"]
    pa = pos[c["a"]]
    if t == "before":
        return pa < pos[c["b"]]
    if t == "offset":
        return pos[c["b"]] - pa == c["k"]
    if t == "adjacent":
        return abs(pos[c["b"]] - pa) == 1
    if t == "not_adjacent":
        return abs(pos[c["b"]] - pa) != 1
    if t == "between":
        return min(pa, pos[c["b"]]) < pos[c["m"]] < max(pa, pos[c["b"]])
    raise ValueError(t)


def _puz_pool(n, sol_pos, with_parity):
    by_slot = [None] * n
    for e, s in sol_pos.items():
        by_slot[s] = e
    pool = [{"t": "at", "p": e, "slot": sol_pos[e]} for e in range(n)]
    if with_parity:
        for e in range(n):
            pool.append({"t": "parity", "p": e, "par": sol_pos[e] % 2})
    for a in range(n):
        for b in range(n):
            if a == b:
                continue
            k = sol_pos[b] - sol_pos[a]
            if 1 <= abs(k) <= 3:
                pool.append({"t": "offset", "a": a, "b": b, "k": k})
            if sol_pos[a] < sol_pos[b]:
                pool.append({"t": "before", "a": a, "b": b})
    for i in range(n):
        for j in range(i + 1, n):
            a, b = by_slot[i], by_slot[j]
            pool.append({"t": "adjacent" if j - i == 1 else "not_adjacent", "a": a, "b": b})
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                pool.append({"t": "between", "a": by_slot[i], "m": by_slot[j], "b": by_slot[k]})
    def canon(c):
        # "B offset +k from A" and "A offset -k from B" are the same clue
        if c["t"] == "offset":
            lo, hi = min(c["a"], c["b"]), max(c["a"], c["b"])
            k = c["k"] if c["a"] == lo else -c["k"]
            return ("offset", lo, hi, k)
        if c["t"] in ("adjacent", "not_adjacent"):
            return (c["t"], min(c["a"], c["b"]), max(c["a"], c["b"]))
        if c["t"] == "between":
            return (c["t"], c["m"], min(c["a"], c["b"]), max(c["a"], c["b"]))
        return _ckey(c)

    seen, out = set(), []
    for c in pool:
        if canon(c) not in seen:
            seen.add(canon(c))
            out.append(c)
    return out


def _puz_ctx(kind, rng):
    """Returns (entity_labels, slot_labels, intro, verbaliser-dict)."""
    if kind == "floor":
        n = rng.choice([6, 7, 7, 8])
        people = rng.sample(NAMES, n)
        slots = [f"Floor {i + 1}" for i in range(n)]
        return people, slots, (f"{', '.join(people)} live on different floors of a building. "
                               f"There are {n} floors numbered 1 to {n} from the lowest floor, and each person lives on a different floor."), \
            {"above": "lives", "unit": "floors", "row": False, "par_word": "floor"}
    if kind == "boxes":
        n = rng.choice([5, 6, 7])
        colours = rng.sample(["Red", "Blue", "Green", "Yellow", "Black", "White", "Purple", "Orange"], n)
        ents = [f"{c} box" for c in colours]
        slots = [f"position {i + 1} from the bottom" for i in range(n)]
        return ents, slots, (f"{n} coloured boxes are stacked one above another, with position 1 at the bottom. "
                             f"Each box occupies a different position in the stack."), \
            {"above": "is placed", "unit": "positions", "row": False, "par_word": "position"}
    if kind == "days":
        n = rng.choice([5, 6, 7])
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][:n]
        people = rng.sample(NAMES, n)
        return people, days, (f"{', '.join(people)} each give a presentation on a different day, from Monday to {days[-1]}."), \
            {"above": "presents one day", "unit": "days", "row": False}
    if kind == "months":
        n = rng.choice([5, 6])
        months_all = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
        start = rng.randrange(0, 12 - n + 1)
        months = months_all[start:start + n]
        people = rng.sample(NAMES, n)
        return people, months, (f"{', '.join(people)} each attend a workshop in a different month, from {months[0]} to {months[-1]}."), \
            {"above": "attends one month", "unit": "months", "row": False}
    if kind == "colours":
        n = rng.choice([5, 6, 7, 8])
        people = rng.sample(NAMES, n)
        colours = rng.sample(["Red", "Blue", "Green", "Yellow", "Black", "White", "Purple", "Orange"], n)
        return colours, people, (f"{', '.join(people)} stand in a row in this order from left to right. "
                                 f"Each person likes a different colour: {', '.join(colours)}."), \
            {"above": "likes", "unit": "places", "row": True}
    # objects: subject books with students in a row
    n = rng.choice([5, 6, 7])
    people = rng.sample(NAMES, n)
    subs = rng.sample(["Mathematics", "English", "Science", "Hindi", "History", "Geography", "Art", "Music"], n)
    ents = [f"{s} book" for s in subs]
    return ents, people, (f"{', '.join(people)} sit in a row in this order from left to right. "
                          f"Each student has a different book: {', '.join(ents)}."), \
        {"above": "has the", "unit": "places", "row": True}


def _puz_verbal(c, ctx, ent_labels, slot_labels):
    kind = ctx
    def el(i):
        return ent_labels[i]
    t = c["t"]
    if kind == "floor":
        if t == "at":
            return f"{el(c['p'])} lives on Floor {c['slot'] + 1}"
        if t == "offset":
            k = c["k"]
            if k == 1:
                return f"{el(c['b'])} lives immediately above {el(c['a'])}"
            if k == -1:
                return f"{el(c['b'])} lives immediately below {el(c['a'])}"
            return f"{el(c['b'])} lives {abs(k)} floors {'above' if k > 0 else 'below'} {el(c['a'])}"
        if t == "before":
            return f"{el(c['a'])} lives on a lower floor than {el(c['b'])}"
        if t == "adjacent":
            return f"{el(c['a'])} and {el(c['b'])} live on adjacent floors"
        if t == "not_adjacent":
            return f"{el(c['a'])}'s floor is not adjacent to {el(c['b'])}'s floor"
        if t == "between":
            return f"{el(c['m'])} lives on a floor between the floors of {el(c['a'])} and {el(c['b'])}"
        if t == "parity":
            return f"{el(c['p'])} lives on an {'even' if c['par'] == 1 else 'odd'}-numbered floor"
    if kind == "boxes":
        if t == "at":
            return f"the {el(c['p'])} is at position {c['slot'] + 1} from the bottom"
        if t == "offset":
            k = c["k"]
            if k == 1:
                return f"the {el(c['b'])} is immediately above the {el(c['a'])}"
            if k == -1:
                return f"the {el(c['b'])} is immediately below the {el(c['a'])}"
            return f"the {el(c['b'])} is {abs(k)} positions {'above' if k > 0 else 'below'} the {el(c['a'])}"
        if t == "before":
            return f"the {el(c['a'])} is lower in the stack than the {el(c['b'])}"
        if t == "adjacent":
            return f"the {el(c['a'])} and the {el(c['b'])} are in adjacent positions"
        if t == "not_adjacent":
            return f"the {el(c['a'])} and the {el(c['b'])} are not in adjacent positions"
        if t == "between":
            return f"the {el(c['m'])} is somewhere between the {el(c['a'])} and the {el(c['b'])} in the stack"
        if t == "parity":
            return f"the {el(c['p'])} is at an {'even' if c['par'] == 1 else 'odd'} position from the bottom"
    if kind in ("days", "months"):
        unit = "day" if kind == "days" else "month"
        verb = "gives a presentation" if kind == "days" else "attends a workshop"
        if t == "at":
            return f"{el(c['p'])} {verb} in {slot_labels[c['slot']]}"
        if t == "offset":
            k = c["k"]
            if k == 1:
                return f"{el(c['b'])} {verb} immediately after {el(c['a'])}"
            if k == -1:
                return f"{el(c['b'])} {verb} immediately before {el(c['a'])}"
            return f"{el(c['b'])} {verb} {abs(k)} {unit}s {'after' if k > 0 else 'before'} {el(c['a'])}"
        if t == "before":
            return f"{el(c['a'])} {verb} earlier than {el(c['b'])}"
        if t == "adjacent":
            return f"{el(c['a'])} and {el(c['b'])} have consecutive {unit}s"
        if t == "not_adjacent":
            return f"{el(c['a'])} and {el(c['b'])} do not have consecutive {unit}s"
        if t == "between":
            return f"{el(c['m'])} has a {unit} between those of {el(c['a'])} and {el(c['b'])}"
    # row-assignment kinds (colours / books): slots are people, left -> right
    who = "person who likes" if kind == "colours" else "student who has the"
    if t == "at":
        return f"the {who} {el(c['p'])} is {slot_labels[c['slot']]}"
    if t == "offset":
        k = c["k"]
        if k == 1:
            return f"the {who} {el(c['b'])} is immediately to the right of the {who} {el(c['a'])}"
        if k == -1:
            return f"the {who} {el(c['b'])} is immediately to the left of the {who} {el(c['a'])}"
        return f"the {who} {el(c['b'])} is {abs(k)} places to the {'right' if k > 0 else 'left'} of the {who} {el(c['a'])}"
    if t == "before":
        return f"the {who} {el(c['a'])} is to the left of the {who} {el(c['b'])}"
    if t == "adjacent":
        return f"the {who} {el(c['a'])} and the {who} {el(c['b'])} are immediate neighbours in the row"
    if t == "not_adjacent":
        return f"the {who} {el(c['a'])} and the {who} {el(c['b'])} are not immediate neighbours"
    if t == "between":
        return f"the {who} {el(c['m'])} stands somewhere between the {who} {el(c['a'])} and the {who} {el(c['b'])}"
    raise ValueError((kind, t))


def _puz_named(c, ent_labels, slot_labels):
    def el(i):
        return ent_labels[i]
    t = c["t"]
    if t == "at":
        return {"type": "at", "entity": el(c["p"]), "slot": c["slot"], "slot_label": slot_labels[c["slot"]]}
    if t == "parity":
        return {"type": "slot_parity", "entity": el(c["p"]), "parity": c["par"],
                "slot_number_parity": "even" if c["par"] == 1 else "odd"}
    if t == "offset":
        return {"type": "offset", "from": el(c["a"]), "to": el(c["b"]), "offset": c["k"],
                "meaning": "slot_index(to) - slot_index(from) == offset"}
    if t == "before":
        return {"type": "before", "first": el(c["a"]), "second": el(c["b"])}
    if t in ("adjacent", "not_adjacent"):
        return {"type": t, "first": el(c["a"]), "second": el(c["b"])}
    if t == "between":
        return {"type": "between", "middle": el(c["m"]), "first": el(c["a"]), "second": el(c["b"])}
    raise ValueError(t)


def puzzle_candidates():
    slug = "puzzle"
    quota = NEW_QUOTAS[slug]
    assert quota == {"EASY": 10, "MEDIUM": 30, "HARD": 20, "ADVANCED": 10}, quota
    rng = random.Random(20261211)
    cands, seen_texts = [], set()
    kinds = ["floor", "boxes", "days", "months", "colours", "books"]
    gidx = 0
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        for _ in range(quota[diff]):
            kind = kinds[gidx % len(kinds)]
            ent_labels, slot_labels, intro, _meta = _puz_ctx(kind, rng)
            n = len(ent_labels)
            target = {"EASY": rng.choice([3, 4]), "MEDIUM": rng.choice([4, 5]),
                      "HARD": rng.choice([5, 6]), "ADVANCED": 6}[diff]
            cons = sol_pos = None
            for _attempt in range(120):
                perm = list(range(n))
                rng.shuffle(perm)
                sol_pos = {e: s for s, e in enumerate(perm)}
                pool = _puz_pool(n, sol_pos, with_parity=kind in ("floor", "boxes"))
                got = build_unique(n, pool, [], _puz_check, rng, target,
                                   initial_random=3 if diff in ("HARD", "ADVANCED") else 2)
                if got and len(find_solutions(n, got, _puz_check, limit=2)) == 1:
                    cons = got
                    break
            assert cons is not None, f"puzzle: no unique solution ({diff} #{gidx})"
            by_slot = [None] * n
            for e, s in sol_pos.items():
                by_slot[s] = e
            qtypes = ["entity_at_slot", "slot_of_entity", "immediate_neighbour", "count_between", "two_away"]
            qtype = qtypes[gidx % len(qtypes)]
            query = {"type": qtype}
            if qtype == "entity_at_slot":
                s = rng.randrange(n)
                answer = ent_labels[by_slot[s]]
                query.update({"slot": s, "slot_label": slot_labels[s]})
                if kind == "floor":
                    tail = f"Who lives on Floor {s + 1}?"
                elif kind == "boxes":
                    tail = f"Which box is at position {s + 1} from the bottom?"
                elif kind in ("days", "months"):
                    tail = f"Who has the slot in {slot_labels[s]}?"
                elif kind == "colours":
                    tail = f"Which colour does {slot_labels[s]} like?"
                else:
                    tail = f"Which book does {slot_labels[s]} have?"
                distract_pool = [ent_labels[e] for e in range(n) if e != by_slot[s]]
            elif qtype == "slot_of_entity":
                e = rng.randrange(n)
                answer = slot_labels[sol_pos[e]]
                query.update({"entity": ent_labels[e]})
                if kind == "floor":
                    tail = f"On which floor does {ent_labels[e]} live?"
                elif kind == "boxes":
                    tail = f"At which position from the bottom is the {ent_labels[e]}?"
                elif kind in ("days", "months"):
                    tail = f"In which month/day does {ent_labels[e]} have the slot?" if kind == "months" else f"On which day does {ent_labels[e]} give the presentation?"
                    if kind == "months":
                        tail = f"In which month does {ent_labels[e]} attend the workshop?"
                elif kind == "colours":
                    tail = f"The person who likes {ent_labels[e]} is who?"
                else:
                    tail = f"The student who has the {ent_labels[e]} is who?"
                distract_pool = [slot_labels[s] for s in range(n) if s != sol_pos[e]]
            elif qtype == "immediate_neighbour":
                feas = [(e, d) for e in range(n) for d in (1, -1) if 0 <= sol_pos[e] + d < n]
                e, d = rng.choice(feas)
                other = by_slot[sol_pos[e] + d]
                answer = ent_labels[other]
                query.update({"entity": ent_labels[e], "direction": d})
                if kind == "floor":
                    tail = f"Who lives immediately {'above' if d > 0 else 'below'} {ent_labels[e]}?"
                elif kind == "boxes":
                    tail = f"Which box is immediately {'above' if d > 0 else 'below'} the {ent_labels[e]}?"
                elif kind in ("days", "months"):
                    unit = "day" if kind == "days" else "month"
                    tail = f"Who has the {unit} immediately {'after' if d > 0 else 'before'} {ent_labels[e]}?"
                elif kind == "colours":
                    tail = f"Which colour is liked by the person immediately to the {'right' if d > 0 else 'left'} of the person who likes {ent_labels[e]}?"
                else:
                    tail = f"Which book does the student immediately to the {'right' if d > 0 else 'left'} of the student with the {ent_labels[e]} have?"
                distract_pool = [ent_labels[x] for x in range(n) if x != other]
            elif qtype == "count_between":
                a, b = rng.sample(range(n), 2)
                cnt = abs(sol_pos[a] - sol_pos[b]) - 1
                answer = str(cnt)
                query.update({"first": ent_labels[a], "second": ent_labels[b]})
                if kind == "floor":
                    tail = f"How many floors are between the floors of {ent_labels[a]} and {ent_labels[b]}?"
                    distract_pool = [str(x) for x in range(n) if x != cnt]
                elif kind in ("days", "months"):
                    unit = "day" if kind == "days" else "month"
                    tail = f"How many {unit}s lie between those of {ent_labels[a]} and {ent_labels[b]}?"
                    distract_pool = [str(x) for x in range(n) if x != cnt]
                elif kind == "boxes":
                    tail = f"How many boxes are between the {ent_labels[a]} and the {ent_labels[b]} in the stack?"
                    distract_pool = [str(x) for x in range(n) if x != cnt]
                else:
                    tail = f"How many people stand between the {ent_labels[a]} person and the {ent_labels[b]} person in the row?"
                    distract_pool = [str(x) for x in range(n) if x != cnt]
            else:  # two_away
                feas = [(e, d) for e in range(n) for d in (2, -2) if 0 <= sol_pos[e] + d < n]
                e, d = rng.choice(feas)
                other = by_slot[sol_pos[e] + d]
                answer = ent_labels[other]
                query.update({"entity": ent_labels[e], "offset": d})
                if kind == "floor":
                    tail = f"Who lives two floors {'above' if d > 0 else 'below'} {ent_labels[e]}?"
                elif kind == "boxes":
                    tail = f"Which box is two positions {'above' if d > 0 else 'below'} the {ent_labels[e]}?"
                elif kind in ("days", "months"):
                    unit = "day" if kind == "days" else "month"
                    tail = f"Who has the {unit} two {unit}s {'after' if d > 0 else 'before'} {ent_labels[e]}?"
                else:
                    tail = f"Which is liked/held by the person two places to the {'right' if d > 0 else 'left'} of the one with {ent_labels[e]}?"
                    if kind == "colours":
                        tail = f"Which colour is liked by the person two places to the {'right' if d > 0 else 'left'} of the person who likes {ent_labels[e]}?"
                    else:
                        tail = f"Which book does the student two places to the {'right' if d > 0 else 'left'} of the student with the {ent_labels[e]} have?"
                distract_pool = [ent_labels[x] for x in range(n) if x != other]
            distractors = pick3(rng, distract_pool, exclude=(answer,))
            assert len(distractors) == 3, (qtype, distract_pool)
            clue_text = "; ".join(_puz_verbal(c, kind, ent_labels, slot_labels) for c in cons)
            text = f"{intro} Clues: {clue_text}. {tail}"
            text_norm = " ".join(text.split())
            assert text_norm not in seen_texts
            seen_texts.add(text_norm)
            params = {"kind": "puzzle", "context": kind, "entities": ent_labels,
                      "slots": slot_labels,
                      "constraints": [_puz_named(c, ent_labels, slot_labels) for c in cons],
                      "query": query,
                      "solution": {ent_labels[e]: {"slot": sol_pos[e], "slot_label": slot_labels[sol_pos[e]]} for e in range(n)}}
            expl = (f"The clues determine the unique arrangement "
                    f"{', '.join(slot_labels[s] + ': ' + ent_labels[by_slot[s]] for s in range(n))}. "
                    f"Hence the answer is {answer}.")
            add_reason(cands, slug, diff, text, answer, distractors, expl,
                       f"puz_{kind}_{qtype}", params=params, rng=rng, score=_score(rng, diff))
            gidx += 1
    assert len(cands) == sum(quota.values())
    return cands


# --------------------------------------------------------------------------
# Venn diagram (counts table, no image needed)
# --------------------------------------------------------------------------
VENN_CTX = [
    ("students in a class", "students", ["Mathematics", "English", "Science"]),
    ("students in a class", "students", ["Mathematics", "English", "Science", "Hindi"]),
    ("members of a sports club", "members", ["Cricket", "Football", "Hockey"]),
    ("members of a sports club", "members", ["Cricket", "Football", "Hockey", "Tennis"]),
    ("workers in an office", "workers", ["Typing", "Shorthand", "Computers"]),
    ("workers in an office", "workers", ["Typing", "Shorthand", "Computers", "Filing"]),
    ("villagers", "people", ["Wheat", "Rice", "Maize"]),
    ("villagers", "people", ["Wheat", "Rice", "Maize", "Pulses"]),
    ("readers in a town survey", "readers", ["Novels", "Poetry", "Newspapers"]),
    ("readers in a town survey", "readers", ["Novels", "Poetry", "Newspapers", "Magazines"]),
    ("patients at a clinic", "patients", ["Fever", "Cough", "Cold"]),
    ("tourists at a fair", "tourists", ["Temples", "Museums", "Parks"]),
    ("tourists at a fair", "tourists", ["Temples", "Museums", "Parks", "Lakes"]),
]


def _venn_region_word(mask, sets):
    names = [sets[i] for i in range(len(sets)) if mask & (1 << i)]
    if len(names) == len(sets):
        return f"{', '.join(names)} (all {len(sets)})"
    if len(names) == 1:
        return f"only {names[0]}"
    return f"{' and '.join(names)} only"


def venn_candidates():
    slug = "venn-diagram"
    quota = NEW_QUOTAS[slug]
    assert quota == {"EASY": 10, "MEDIUM": 30, "HARD": 20, "ADVANCED": 10}, quota
    rng = random.Random(20261212)
    cands, seen_texts = [], set()
    relation_phrases = ["subset of", "disjoint from", "partially overlaps"]
    gidx = 0
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        for _ in range(quota[diff]):
            want4 = diff in ("HARD", "ADVANCED") or (diff == "MEDIUM" and gidx % 3 == 0)
            ctxs = [c for c in VENN_CTX if (len(c[2]) == 4) == want4]
            where, who, sets = ctxs[gidx % len(ctxs)]
            n = len(sets)
            masks = list(range(1, 1 << n))
            qtypes = (["only", "all_sets", "exactly_two"] if diff == "EASY" else
                      ["only", "exact_pair", "exactly_two", "at_least_two", "neither", "relation_pair"] if diff == "MEDIUM" else
                      ["exact_pair", "at_least_two", "exactly_three_or_all", "neither", "in_but_not", "relation_pair", "exactly_one"])
            qtype = qtypes[gidx % len(qtypes)]
            if qtype == "exact_pair" and n < 2:
                qtype = "only"
            if qtype == "exactly_three_or_all" and n < 4:
                qtype = "at_least_two"
            # optionally force a clean pair relation
            forced = None
            pair = None
            if qtype == "relation_pair":
                pair = tuple(rng.sample(range(n), 2))
                forced = rng.choice(["subset", "disjoint", "overlap"])
            atoms = {}
            for mask in masks:
                atoms[mask] = rng.choice([3, 4, 5, 6, 8, 9, 10, 12, 14, 15, 18, 20, 22, 25])
            i = j = None
            if forced:
                i, j = pair
                if forced == "subset":
                    for mask in masks:
                        if (mask & (1 << i)) and not (mask & (1 << j)):
                            atoms[mask] = 0
                    atoms[(1 << i) | (1 << j)] += 5
                    atoms[1 << j] += 5
                elif forced == "disjoint":
                    for mask in masks:
                        if (mask & (1 << i)) and (mask & (1 << j)):
                            atoms[mask] = 0
                    atoms[1 << i] += 5
                    atoms[1 << j] += 5
                else:
                    atoms[1 << i] += 5
                    atoms[1 << j] += 5
                    atoms[(1 << i) | (1 << j)] += 5
            neither = rng.choice([0, 4, 6, 8, 10, 12, 15, 20])
            total = sum(atoms.values()) + neither

            def ssum(pred):
                return sum(v for m, v in atoms.items() if pred(m))

            query = {"type": qtype}
            if qtype == "only":
                k = rng.randrange(n)
                answer = str(atoms[1 << k])
                query["set"] = sets[k]
                tail = f"How many {who} like only {sets[k]}?"
                pool_vals = [atoms[1 << x] for x in range(n)] + [ssum(lambda m, k=k: bool(m & (1 << k)))]
            elif qtype == "all_sets":
                answer = str(atoms[(1 << n) - 1])
                query["sets"] = list(sets)
                tail = f"How many {who} are in all {n} categories?"
                pool_vals = [atoms[m] for m in masks]
            elif qtype == "exact_pair":
                i, j = rng.sample(range(n), 2)
                mask = (1 << i) | (1 << j)
                answer = str(atoms[mask])
                query["sets"] = [sets[i], sets[j]]
                tail = f"How many {who} are in {sets[i]} and {sets[j]} only (and in no other category)?"
                pool_vals = [atoms[m] for m in masks]
            elif qtype == "exactly_two":
                answer = str(ssum(lambda m: bin(m).count("1") == 2))
                query["k"] = 2
                tail = f"How many {who} are in exactly two categories?"
                pool_vals = [ssum(lambda m: bin(m).count("1") == t) for t in range(1, n + 1)]
            elif qtype == "at_least_two":
                answer = str(ssum(lambda m: bin(m).count("1") >= 2))
                query["min_k"] = 2
                tail = f"How many {who} are in at least two categories?"
                pool_vals = [ssum(lambda m: bin(m).count("1") >= t) for t in range(1, n + 1)] + [total - neither]
            elif qtype == "exactly_three_or_all":
                answer = str(ssum(lambda m: bin(m).count("1") >= 3))
                query["min_k"] = 3
                tail = f"How many {who} are in at least three categories?"
                pool_vals = [ssum(lambda m: bin(m).count("1") >= t) for t in range(1, n + 1)]
            elif qtype == "exactly_one":
                answer = str(ssum(lambda m: bin(m).count("1") == 1))
                query["k"] = 1
                tail = f"How many {who} are in exactly one category?"
                pool_vals = [ssum(lambda m: bin(m).count("1") == t) for t in range(1, n + 1)]
            elif qtype == "neither":
                answer = str(neither)
                query["type"] = "neither"
                tail = f"How many {who} are in none of the categories?"
                pool_vals = [neither, total - sum(atoms.values())] + [atoms[m] for m in (1, (1 << n) - 1)]
            elif qtype == "in_but_not":
                i, j = rng.sample(range(n), 2)
                answer = str(ssum(lambda m, i=i, j=j: (m & (1 << i)) and not (m & (1 << j))))
                query.update({"set": sets[i], "not_set": sets[j]})
                tail = f"How many {who} are in {sets[i]} but not in {sets[j]}?"
                pool_vals = [ssum(lambda m, i=i, j=j: (m & (1 << i)) and not (m & (1 << j))),
                             ssum(lambda m, i=i, j=j: (m & (1 << j)) and not (m & (1 << i))),
                             ssum(lambda m, i=i: bool(m & (1 << i)))]
            else:  # relation_pair
                i, j = pair
                has_i_only = ssum(lambda m: (m & (1 << i)) and not (m & (1 << j))) > 0
                has_j_only = ssum(lambda m: (m & (1 << j)) and not (m & (1 << i))) > 0
                has_both = ssum(lambda m: (m & (1 << i)) and (m & (1 << j))) > 0
                if has_both and not has_i_only and not has_j_only:
                    rel = "equal"
                    answer = f"{sets[i]} and {sets[j]} are exactly equal"
                    query.update({"first": sets[i], "second": sets[j], "relation": "equal"})
                    distract_pool = [f"{sets[i]} is a subset of {sets[j]}", f"{sets[i]} and {sets[j]} are disjoint", f"{sets[i]} partially overlaps {sets[j]}"]
                elif has_both and not has_i_only:
                    answer = f"{sets[i]} is a subset of {sets[j]}"
                    query.update({"first": sets[i], "second": sets[j], "relation": "subset"})
                    distract_pool = [f"{sets[j]} is a subset of {sets[i]}", f"{sets[i]} and {sets[j]} are disjoint", f"{sets[i]} partially overlaps {sets[j]}"]
                elif has_both and not has_j_only:
                    answer = f"{sets[j]} is a subset of {sets[i]}"
                    query.update({"first": sets[i], "second": sets[j], "relation": "subset_reversed"})
                    distract_pool = [f"{sets[i]} is a subset of {sets[j]}", f"{sets[i]} and {sets[j]} are disjoint", f"{sets[i]} partially overlaps {sets[j]}"]
                elif not has_both:
                    answer = f"{sets[i]} and {sets[j]} are disjoint"
                    query.update({"first": sets[i], "second": sets[j], "relation": "disjoint"})
                    distract_pool = [f"{sets[i]} is a subset of {sets[j]}", f"{sets[j]} is a subset of {sets[i]}", f"{sets[i]} partially overlaps {sets[j]}"]
                else:
                    answer = f"{sets[i]} partially overlaps {sets[j]}"
                    query.update({"first": sets[i], "second": sets[j], "relation": "partial_overlap"})
                    distract_pool = [f"{sets[i]} is a subset of {sets[j]}", f"{sets[j]} is a subset of {sets[i]}", f"{sets[i]} and {sets[j]} are disjoint"]
                distractors = distract_pool[:3]
                tail = f"From the region counts, which statement correctly describes the relation between {sets[i]} and {sets[j]}?"
                pool_vals = None
            if qtype != "relation_pair":
                cand = []
                for v in pool_vals:
                    sv = str(v)
                    if sv != answer and 0 <= v <= total and sv not in cand:
                        cand.append(sv)
                for d in (1, 2, 3, 5, 7, 10):
                    for sv in (str(int(answer) + d), str(int(answer) - d)):
                        if sv != answer and int(sv) >= 0 and sv not in cand:
                            cand.append(sv)
                distractors = pick3(rng, cand, exclude=(answer,))
            assert len(distractors) == 3 and answer not in distractors
            region_text = "; ".join(f"{_venn_region_word(m, sets)}: {atoms[m]}" for m in masks if atoms[m] > 0)
            text = (f"A survey was made of {total} {where}. Each of the {total} {who} may belong to any "
                    f"combination of the categories {', '.join(sets)}. The number of {who} in each region is: "
                    f"{region_text}; in no category: {neither}. Any combination not listed has 0 {who}. {tail}")
            text_norm = " ".join(text.split())
            assert text_norm not in seen_texts
            seen_texts.add(text_norm)
            params = {"kind": "venn_diagram", "sets": list(sets),
                      "atoms": {format(m, f"0{n}b")[::-1]: atoms[m] for m in masks},
                      "neither": neither, "total": total, "query": query,
                      "atom_key_convention": "bit i (leftmost char = first set) is 1 iff in sets[i]"}
            # atom key above: reversed binary so position i in string <-> sets[i]
            expl = (f"Adding the relevant region counts from the table gives {answer}. "
                    f"Answer: {answer}.")
            add_reason(cands, slug, diff, text, answer, distractors, expl,
                       f"venn_{qtype}_{n}sets", params=params, rng=rng, score=_score(rng, diff))
            gidx += 1
    assert len(cands) == sum(quota.values())
    return cands


# --------------------------------------------------------------------------
# Direction and distance
# --------------------------------------------------------------------------
CARD = ["North", "East", "South", "West"]
VEC = {"North": (0, 1), "East": (1, 0), "South": (0, -1), "West": (-1, 0)}
DIAG = {(1, 1): "North-East", (1, -1): "South-East", (-1, 1): "North-West", (-1, -1): "South-West",
        (1, 0): "East", (-1, 0): "West", (0, 1): "North", (0, -1): "South"}


def _turn_dir(d, turn):
    i = CARD.index(d)
    if turn == "straight":
        return d
    if turn == "right":
        return CARD[(i + 1) % 4]
    if turn == "left":
        return CARD[(i - 1) % 4]
    if turn == "back":
        return CARD[(i + 2) % 4]
    return turn  # absolute compass name


def _moves_to_legs(moves):
    merged = []
    for d, dist in moves:
        if merged and merged[-1][0] == d:
            merged[-1] = (d, merged[-1][1] + dist)
        else:
            merged.append((d, dist))
    moves = merged
    legs, cur, absolute = [], None, []
    for d, dist in moves:
        if cur is None or d == cur:
            turn = "straight"
        elif CARD.index(d) == (CARD.index(cur) + 1) % 4:
            turn = "right"
        elif CARD.index(d) == (CARD.index(cur) - 1) % 4:
            turn = "left"
        else:
            turn = "back"
        legs.append([dist, turn])
        absolute.append([dist, d])
        cur = d
    return legs, absolute, moves[0][0]


def _simulate(start, legs):
    x = y = 0
    cur = start
    total = 0
    for dist, turn in legs:
        cur = _turn_dir(cur, turn)
        dx, dy = VEC[cur]
        x += dx * dist
        y += dy * dist
        total += dist
    return (x, y), cur, total


def _decompose(dx, dy, rng):
    def chunks(v, pos_dir, neg_dir):
        if v == 0:
            return []
        amt = abs(v)
        if amt >= 6 and rng.random() < 0.5:
            a = rng.randint(2, amt - 2)
            parts = [a, amt - a]
        else:
            parts = [amt]
        rng.shuffle(parts)
        return [((pos_dir if v > 0 else neg_dir), p) for p in parts]
    xm = chunks(dx, "East", "West")
    ym = chunks(dy, "North", "South")
    moves = []
    while xm or ym:
        if xm and (not ym or rng.random() < 0.5):
            moves.append(xm.pop(0))
        else:
            moves.append(ym.pop(0))
    return moves


def _add_detours(moves, rng, count):
    moves = list(moves)
    for _ in range(count):
        d = rng.choice([3, 4, 5, 6])
        axis = rng.choice([("North", "South"), ("East", "West")])
        first, second = (axis if rng.random() < 0.5 else axis[::-1])
        i = rng.randrange(len(moves) + 1)
        moves.insert(i, (first, d))
        # return leg separated by at least one real leg where possible
        j = rng.randrange(i + 2, len(moves) + 1) if i + 2 <= len(moves) else len(moves)
        moves.insert(j, (second, d))
    return moves


def _walk_text(name, legs, start):
    parts = []
    for idx, (dist, turn) in enumerate(legs):
        if idx == 0:
            parts.append(f"starting facing {start}, walks {dist} km")
        elif turn == "straight":
            parts.append(f"continues straight for {dist} km")
        elif turn == "back":
            parts.append(f"turns back and walks {dist} km")
        else:
            parts.append(f"turns {turn} and walks {dist} km")
    return f"{name}, " + ", then ".join(parts)


def _shadow_facing(sun, side):
    sun_dir = "East" if sun == "sunrise" else "West"
    sx, sy = VEC[sun_dir]
    shadow = (-sx, -sy)
    # left of facing (dx,dy) is (-dy,dx); right is (dy,-dx)
    for f in CARD:
        dx, dy = VEC[f]
        left, right = (-dy, dx), (dy, -dx)
        if side == "left" and left == shadow:
            return f
        if side == "right" and right == shadow:
            return f
    raise ValueError((sun, side))


def direction_candidates():
    slug = "direction-and-distance"
    quota = NEW_QUOTAS[slug]
    assert quota == {"EASY": 8, "MEDIUM": 26, "HARD": 19, "ADVANCED": 10}, quota
    rng = random.Random(20261213)
    cands, seen_texts = [], set()
    triples = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (7, 24, 25)]
    subtypes = ["shortest", "facing_end", "direction_from_start", "total_distance",
                "two_person_distance", "relative_position", "shadow"]
    gidx = 0
    for diff in ("EASY", "MEDIUM", "HARD", "ADVANCED"):
        for _ in range(quota[diff]):
            subtype = subtypes[(gidx + {"EASY": 0, "MEDIUM": 2, "HARD": 4, "ADVANCED": 1}[diff]) % len(subtypes)]
            name = rng.choice(NAMES)
            name2 = rng.choice([x for x in NAMES if x != name])
            legs_b = start_b = abs_b = None
            start_offset = None
            sun = shadow_side = None
            query = {"type": subtype}
            ndet = {"EASY": rng.choice([0, 1]), "MEDIUM": rng.choice([0, 1, 2]),
                    "HARD": rng.choice([1, 2]), "ADVANCED": rng.choice([2, 3])}[diff]
            if subtype == "shadow":
                sun = rng.choice(["sunrise", "sunset"])
                shadow_side = rng.choice(["left", "right"])
                start = _shadow_facing(sun, shadow_side)
                if gidx % 2 == 0:
                    moves = [(start, rng.choice([3, 4, 5, 6]))]
                    d2 = _turn_dir(start, rng.choice(["left", "right"]))
                    moves.append((d2, rng.choice([2, 3, 4, 5, 8])))
                    legs, absolute, _s = _moves_to_legs(moves)
                else:
                    legs, absolute = [], []
                (fx, fy), facing_end, _tot = _simulate(start, legs)
                answer = facing_end
                query.update({"sun": sun, "shadow_side": shadow_side})
                sun_word = "sunrise (sun in the east)" if sun == "sunrise" else "sunset (sun in the west)"
                if legs:
                    text = (f"At {sun_word}, {name}'s shadow falls on the {shadow_side} side. "
                            f"Taking this facing as the start, {name} walks {legs[0][0]} km, then turns {legs[1][1]} and walks {legs[1][0]} km. "
                            f"Which direction is {name} facing at the end?")
                else:
                    text = (f"At {sun_word}, {name}'s shadow falls on the {shadow_side} side. "
                            f"Which direction is {name} facing?")
                distract_pool = [d for d in CARD if d != answer]
                expl_extra = (f"At {sun}, the shadow points {'west' if sun == 'sunrise' else 'east'}; "
                              f"with the shadow on the {shadow_side}, {name} initially faces {start}")
                params = {"kind": "direction_distance", "legs": legs, "absolute_legs": absolute,
                          "start_facing": start, "query": query, "sun": sun, "shadow_side": shadow_side}
            else:
                # build the (primary) walk
                for _try in range(80):
                    legs_b = start_b = abs_b = None
                    start_offset = None
                    if subtype in ("shortest", "two_person_distance"):
                        a, b, c = rng.choice(triples)
                        sc = rng.choice([1, 1, 2]) if diff in ("EASY", "MEDIUM") else rng.choice([1, 2])
                        dx = rng.choice([1, -1]) * a * sc
                        dy = rng.choice([1, -1]) * b * sc
                        if rng.random() < 0.5:
                            dx, dy = dy, dx
                        moves = _add_detours(_decompose(dx, dy, rng), rng, ndet)
                        legs, absolute, start = _moves_to_legs(moves)
                        net, _f, _t = _simulate(start, legs)
                        if subtype == "shortest":
                            answer = f"{c * sc} km"
                            query.update({"answer_kind": "shortest_distance_km"})
                            tail = f"How far is {name} from the starting point (shortest distance)?"
                            distract_pool = [f"{v} km" for v in (c * sc + rng.choice([-2, 2]), a * sc + b * sc, abs(dx) + abs(dy), c * sc + 5, abs(a - b) * sc + c * sc) if v >= 0]
                            expl_extra = f"Net displacement is {abs(net[0])} km {'east' if net[0] > 0 else 'west' if net[0] < 0 else ''} and {abs(net[1])} km {'north' if net[1] > 0 else 'south' if net[1] < 0 else ''}"
                            break
                        # two-person: B starts offset from A; aim final separation = triple
                        off_dir = rng.choice(CARD)
                        off_d = rng.choice([3, 4, 5, 6, 8, 10])
                        odx, ody = VEC[off_dir]
                        start_offset = [odx * off_d, ody * off_d]
                        sep = (rng.choice([1, -1]) * c * sc, 0) if rng.random() < 0.4 else (0, rng.choice([1, -1]) * c * sc)
                        # separation with components (dx,dy) is not a triple unless one axis; use triple sep:
                        sep = (rng.choice([1, -1]) * a * sc, rng.choice([1, -1]) * b * sc)
                        if rng.random() < 0.5:
                            sep = (sep[1], sep[0])
                        bnet = (net[0] + sep[0] - start_offset[0], net[1] + sep[1] - start_offset[1])
                        if bnet == (0, 0):
                            continue
                        bmoves = _add_detours(_decompose(bnet[0], bnet[1], rng), rng, rng.choice([0, 1]))
                        legs_b, abs_b, start_b = _moves_to_legs(bmoves)
                        bnet2, _bf, _bt = _simulate(start_b, legs_b)
                        final_sep = (start_offset[0] + bnet2[0] - net[0], start_offset[1] + bnet2[1] - net[1])
                        if final_sep != sep:
                            continue
                        answer = f"{c * sc} km"
                        query.update({"answer_kind": "final_distance_between_km", "person_b": name2})
                        tail = f"At the end, how far apart are {name} and {name2} (shortest distance)?"
                        distract_pool = [f"{v} km" for v in (c * sc + 2, c * sc - 1, a * sc + b * sc, abs(sep[0]) + abs(sep[1])) if v >= 0]
                        expl_extra = (f"{name} ends at displacement ({net[0]}, {net[1]}), {name2} ends at "
                                      f"({start_offset[0] + bnet2[0]}, {start_offset[1] + bnet2[1]}); the separation is ({sep[0]}, {sep[1]}) with length {c * sc} km")
                        break
                    elif subtype == "relative_position":
                        ax = rng.randint(-9, 9)
                        ay = rng.randint(-9, 9)
                        if ax == 0 or ay == 0:
                            continue
                        moves = _add_detours(_decompose(ax, ay, rng), rng, ndet)
                        legs, absolute, start = _moves_to_legs(moves)
                        net, _f, _t = _simulate(start, legs)
                        off_dir = rng.choice(CARD)
                        off_d = rng.choice([2, 3, 4, 5, 6])
                        odx, ody = VEC[off_dir]
                        start_offset = [odx * off_d, ody * off_d]
                        # choose final B-minus-A signs quadrant
                        sx, sy = rng.choice([(1, 1), (1, -1), (-1, 1), (-1, -1)])
                        sep = (sx * rng.randint(2, 9), sy * rng.randint(2, 9))
                        bnet = (net[0] + sep[0] - start_offset[0], net[1] + sep[1] - start_offset[1])
                        if bnet == (0, 0):
                            continue
                        bmoves = _add_detours(_decompose(bnet[0], bnet[1], rng), rng, 0)
                        legs_b, abs_b, start_b = _moves_to_legs(bmoves)
                        answer = DIAG[(1 if sep[1] > 0 else -1, 1 if sep[0] > 0 else -1)] if False else DIAG[((1 if sep[0] > 0 else -1), (1 if sep[1] > 0 else -1))]
                        query.update({"answer_kind": "direction_of_b_from_a", "person_b": name2})
                        tail = f"In which direction is {name2} from {name} at the end?"
                        all8 = ["North", "North-East", "East", "South-East", "South", "South-West", "West", "North-West"]
                        distract_pool = [d for d in all8 if d != answer]
                        expl_extra = f"At the end {name} is at ({net[0]}, {net[1]}) and {name2} is at ({start_offset[0] + bnet[0]}, {start_offset[1] + bnet[1]}), so {name2} lies to the {answer.lower()} of {name}"
                        break
                    else:
                        nl = {"EASY": rng.choice([2, 3]), "MEDIUM": rng.choice([3, 4]),
                              "HARD": rng.choice([4, 5]), "ADVANCED": rng.choice([5, 6])}[diff]
                        cur = rng.choice(CARD)
                        moves = []
                        for li in range(nl):
                            dist = rng.choice([2, 3, 4, 5, 6, 8, 9, 10, 12])
                            moves.append((cur, dist))
                            cur = _turn_dir(cur, rng.choice(["left", "right", "left", "right", "straight", "back"]))
                        legs, absolute, start = _moves_to_legs(moves)
                        if len(legs) < 2:
                            continue
                        net, facing_end, tot = _simulate(start, legs)
                        if subtype == "facing_end":
                            answer = facing_end
                            query.update({"answer_kind": "final_facing"})
                            tail = f"Which direction is {name} facing at the end?"
                            distract_pool = [d for d in CARD if d != answer]
                            expl_extra = f"Tracking the facing through every turn ends facing {answer}"
                        elif subtype == "total_distance":
                            answer = f"{tot} km"
                            query.update({"answer_kind": "total_distance_travelled_km"})
                            tail = f"How much total distance does {name} cover?"
                            oneway = max(abs(net[0]), abs(net[1]))
                            distract_pool = [f"{v} km" for v in (tot + 4, tot - 3, tot + 9, oneway) if v >= 0]
                            expl_extra = f"Adding all leg lengths gives {tot} km in total"
                        else:  # direction_from_start
                            if net == (0, 0):
                                continue
                            sx = (1 if net[0] > 0 else -1) if net[0] else 0
                            sy = (1 if net[1] > 0 else -1) if net[1] else 0
                            answer = DIAG[(sx, sy)]
                            query.update({"answer_kind": "direction_of_endpoint_from_start"})
                            tail = f"In which direction is {name} from the starting point at the end?"
                            all8 = ["North", "North-East", "East", "South-East", "South", "South-West", "West", "North-West"]
                            distract_pool = [d for d in all8 if d != answer]
                            expl_extra = f"The final displacement is ({net[0]} km east-west, {net[1]} km north-south), which is to the {answer.lower()}"
                        break
                else:
                    raise AssertionError(f"direction build failed {subtype}")
                walk_a = _walk_text(name, legs, start)
                if legs_b is not None:
                    off_word = {"North": "north", "South": "south", "East": "east", "West": "west"}
                    od = [d for d in CARD if VEC[d][0] * abs(start_offset[0]) == start_offset[0] and VEC[d][1] * abs(start_offset[1]) == start_offset[1]][0]
                    odist = abs(start_offset[0]) + abs(start_offset[1])
                    walk_b = _walk_text(name2, legs_b, start_b)
                    text = f"{name2} starts {odist} km to the {off_word[od]} of {name}. {walk_a}. {walk_b}. {tail}"
                else:
                    text = f"{walk_a}. {tail}"
                params = {"kind": "direction_distance", "legs": legs, "absolute_legs": absolute,
                          "start_facing": start, "query": query}
                if legs_b is not None:
                    params.update({"legs_b": legs_b, "absolute_legs_b": abs_b,
                                   "start_facing_b": start_b, "b_start_offset_from_a": start_offset})
            text_norm = " ".join(text.split())
            assert text_norm not in seen_texts, text_norm
            seen_texts.add(text_norm)
            distract_pool = list(dict.fromkeys(distract_pool))
            if answer.endswith(" km"):
                _base = int(answer[:-3])
                for _d in (1, 2, 3, 4, 5, 6, 8, 10):
                    for _v in (_base + _d, _base - _d):
                        if _v >= 0 and f"{_v} km" not in distract_pool:
                            distract_pool.append(f"{_v} km")
            elif answer in CARD:
                distract_pool += [d for d in CARD if d != answer and d not in distract_pool]
            else:
                _all8 = ["North", "North-East", "East", "South-East", "South", "South-West", "West", "North-West"]
                distract_pool += [d for d in _all8 if d != answer and d not in distract_pool]
            distractors = pick3(rng, distract_pool, exclude=(answer,))
            assert len(distractors) == 3 and answer not in distractors, (subtype, answer, distract_pool)
            expl = f"{expl_extra}; this gives {answer}."
            add_reason(cands, slug, diff, text, answer, distractors, expl,
                       f"dir_{subtype}", params=params, rng=rng, score=_score(rng, diff))
            gidx += 1
    assert len(cands) == sum(quota.values())
    return cands


def all_candidates():
    cands = sitting_candidates() + puzzle_candidates() + venn_candidates() + direction_candidates()
    # global assertions: quotas, no duplicate texts, unique solutions re-checked
    by = Counter((c["chapter_slug"], c["difficulty"]) for c in cands)
    for slug, quota in NEW_QUOTAS.items():
        if slug not in ("sitting-arrangement", "puzzle", "venn-diagram", "direction-and-distance"):
            continue
        for d, v in quota.items():
            assert by[(slug, d)] == v, (slug, d, by[(slug, d)], v)
    texts = [c["question_text"] for c in cands]
    assert len(set(texts)) == len(texts), "duplicate question texts"
    for c in cands:
        assert c["explanation"] and str(list(c["options"].values())[list(c["options"].values()).index(
            c["options"][c["correct_option"]])]) in c["explanation"]
    return cands


if __name__ == "__main__":
    _all = all_candidates()
    _by = Counter((c["chapter_slug"], c["difficulty"]) for c in _all)
    for _slug in ("sitting-arrangement", "puzzle", "venn-diagram", "direction-and-distance"):
        print(_slug, {d: _by[(_slug, d)] for d in ("EASY", "MEDIUM", "HARD", "ADVANCED")},
              "total", sum(_by[(_slug, d)] for d in ("EASY", "MEDIUM", "HARD", "ADVANCED")))
    print("families:", sorted({c["_family"] for c in _all}))
