"""SSC Reasoning generator D: ranking, blood relation, word building, inequality.

Deterministic original practice rows via reasoning_completion_common.add_reason.
Every row carries _params with kind + full recomputable data:
- ranking: {"kind", "order_desc"|rank spec, "query", ...}
- blood: links are [a, rel, b] meaning "a is rel of b" (father_of, mother_of,
  wife_of, husband_of, brother_of, sister_of, son_of, daughter_of); query
  {from,to}; coded items also carry symbols {code: rel}.
- word: source word / word list / operations; auditor uses Counter/sorted().
- inequality: chain_tokens alternating variable/relation (coded symbol if
  coded, with symbols map code->relation), conclusions [{label,tokens}], follows.
"""
from __future__ import annotations

import random
from collections import Counter

from reasoning_completion_common import NEW_QUOTAS, add_reason, pick3

SCORE_RANGES = {"EASY": (0, 1), "MEDIUM": (2, 3), "HARD": (4, 5), "ADVANCED": (6, 7)}
ORDS = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th", 7: "7th",
        8: "8th", 9: "9th", 10: "10th", 11: "11th", 12: "12th", 13: "13th",
        14: "14th", 15: "15th", 16: "16th", 17: "17th", 18: "18th", 19: "19th",
        20: "20th", 21: "21st", 22: "22nd", 23: "23rd", 24: "24th", 25: "25th",
        26: "26th", 27: "27th", 28: "28th", 29: "29th", 30: "30th", 31: "31st",
        32: "32nd", 33: "33rd", 34: "34th", 35: "35th", 36: "36th", 37: "37th",
        38: "38th", 39: "39th", 40: "40th", 41: "41st", 42: "42nd", 43: "43rd",
        44: "44th", 45: "45th", 46: "46th", 47: "47th", 48: "48th", 49: "49th", 50: "50th"}


def ord_n(n):
    return ORDS.get(n, f"{n}th")


def num_distractors(rng, ans, lo=1):
    cands = []
    for d in (1, -1, 2, -2, 3, -3, 10, -10, 5):
        v = ans + d
        if v >= lo and v != ans and str(v) not in cands:
            cands.append(str(v))
    rng.shuffle(cands)
    return cands[:3]


def try_add(cands, used, rng, slug, diff, text, answer, distractors, expl, family, params):
    text = " ".join(str(text).split())
    if text in used:
        return False
    lo, hi = SCORE_RANGES[diff]
    row = add_reason(cands, slug, diff, text, answer, distractors, expl, family,
                     params=params, rng=rng, score=rng.randint(lo, hi))
    if row is None:
        return False
    used.add(row["question_text"])
    return True


MALE = ["Aarav", "Aditya", "Akash", "Amit", "Anil", "Arjun", "Ashok", "Dev", "Farhan",
        "Gautam", "Harish", "Kunal", "Manoj", "Nikhil", "Pranav", "Rahul", "Rajesh",
        "Rohan", "Sachin", "Sameer", "Tarun", "Varun", "Vikram", "Vinay", "Yash"]
FEMALE = ["Ananya", "Anita", "Divya", "Kavita", "Kiran", "Meena", "Neha", "Pooja",
          "Priya", "Radha", "Rekha", "Ritu", "Sara", "Seema", "Sheetal", "Shreya",
          "Sunita", "Swati", "Tara", "Uma", "Vaishali", "Veena", "Vidya"]
ALL_NAMES = MALE + FEMALE


# ---------------------------------------------------------------- ranking ---
CONTEXTS = [("row of students", "row"), ("queue at a ticket counter", "queue"),
            ("line of passengers", "line"), ("row of candidates", "row"),
            ("queue outside a hall", "queue"), ("row of runners", "row")]


def _rank_both(cands, used, rng, diff):
    ctx, noun = rng.choice(CONTEXTS)
    a, b = rng.sample(ALL_NAMES, 1)[0], None
    name = rng.choice(ALL_NAMES)
    left, right = rng.randint(4, 20), rng.randint(4, 20)
    total = left + right - 1
    text = (f"In a {ctx}, {name} is {ord_n(left)} from the left end and {ord_n(right)} "
            f"from the right end. How many people are there in the {noun}")
    distr = num_distractors(rng, total)
    expl = (f"Total = left rank + right rank - 1 = {left} + {right} - 1 = {total}. "
            f"Answer: {total}.")
    params = {"kind": "rank_both_ends", "person": name, "left_rank": left,
              "right_rank": right, "total": total, "query": {"type": "total"}}
    return try_add(cands, used, rng, "ranking-and-order", diff, text, str(total),
                   distr, expl, "rank_both_ends", params)


def _rank_other(cands, used, rng, diff):
    ctx, noun = rng.choice(CONTEXTS)
    name = rng.choice(ALL_NAMES)
    total, left = rng.randint(15, 45), None
    left = rng.randint(2, total - 2)
    right = total - left + 1
    text = (f"In a {ctx} of {total} people, {name} is {ord_n(left)} from the left end. "
            f"What is the rank of {name} from the right end")
    distr = [ord_n(v) for v in (right + d for d in (-2, -1, 1, 2, 3)) if v > 0 and v != right][:3]
    rng.shuffle(distr)
    expl = (f"Rank from right = {total} - {left} + 1 = {ord_n(right)}. Answer: {ord_n(right)}.")
    params = {"kind": "rank_other_end", "person": name, "total": total, "left_rank": left,
              "right_rank": right, "query": {"type": "rank_from_right"}}
    return try_add(cands, used, rng, "ranking-and-order", diff, text, ord_n(right),
                   distr[:3], expl, "rank_other_end", params)


def _rank_between(cands, used, rng, diff):
    ctx, noun = rng.choice(CONTEXTS)
    a_name, b_name = rng.sample(ALL_NAMES, 2)
    if rng.random() < 0.5:  # total from two ranks + stated between count
        la, rb, between = rng.randint(3, 15), rng.randint(3, 15), rng.randint(1, 9)
        total = la + rb + between
        between_phrase = "1 person" if between == 1 else f"{between} people"
        text = (f"In a {ctx}, {a_name} is {ord_n(la)} from the left end and {b_name} is "
                f"{ord_n(rb)} from the right end. There are {between_phrase} between them. "
                f"How many people are there in the {noun}")
        expl = (f"Total = {la} + {between} + {rb} = {total}. Answer: {total}.")
        params = {"kind": "total_two_ranks_between", "left_person": a_name, "right_person": b_name,
                  "left_rank": la, "right_rank": rb, "between": between, "total": total,
                  "query": {"type": "total"}}
        ans = total
    else:  # between count from total
        total = rng.randint(20, 45)
        la = rng.randint(3, 12)
        rb = rng.randint(3, 12)
        between = total - la - rb
        if between <= 0:
            return False
        text = (f"In a {ctx} of {total} people, {a_name} is {ord_n(la)} from the left end "
                f"and {b_name} is {ord_n(rb)} from the right end. How many people are "
                f"between {a_name} and {b_name}")
        expl = (f"People between = {total} - {la} - {rb} = {between}. Answer: {between}.")
        params = {"kind": "persons_between", "left_person": a_name, "right_person": b_name,
                  "left_rank": la, "right_rank": rb, "between": between, "total": total,
                  "query": {"type": "persons_between"}}
        ans = between
    return try_add(cands, used, rng, "ranking-and-order", diff, text, str(ans),
                   num_distractors(rng, ans), expl, "persons_between_ranks", params)


def _rank_interchange(cands, used, rng, diff, advanced=False):
    ctx, noun = rng.choice(CONTEXTS)
    a_name, b_name = rng.sample(ALL_NAMES, 2)
    total = rng.randint(28, 50)
    a_left = rng.randint(5, 14)
    b_left = rng.randint(a_left + 6, total - 8)
    b_right = total - b_left + 1
    if not advanced and rng.random() < 0.5:
        # ask total from after-swap left rank of A (= b_left) and B's right rank
        text = (f"In a {ctx}, {a_name} is {ord_n(a_left)} from the left end and {b_name} is "
                f"{ord_n(b_right)} from the right end. They interchange positions. After the "
                f"interchange, {a_name} becomes {ord_n(b_left)} from the left end. "
                f"How many people are there in the {noun}")
        expl = (f"After interchange {a_name} is at {b_name}'s old place, which is "
                f"{ord_n(b_left)} from left and {ord_n(b_right)} from right, so total = "
                f"{b_left} + {b_right} - 1 = {total}. Answer: {total}.")
        params = {"kind": "interchange_total", "total": total,
                  "positions_before_left": {a_name: a_left, b_name: b_left},
                  "position_after_left": {a_name: b_left},
                  "right_rank_before": {b_name: b_right}, "query": {"type": "total"}}
        return try_add(cands, used, rng, "ranking-and-order", diff, text, str(total),
                       num_distractors(rng, total), expl, "interchange_total", params)
    # ask B's rank from right after swap (= total - a_left + 1) or A's from right
    if advanced:
        ask_b_right = total - a_left + 1
        text = (f"In a {ctx} of {total} people, {a_name} is {ord_n(a_left)} from the left "
                f"end and {b_name} is {ord_n(b_right)} from the right end. They interchange "
                f"positions. After the interchange, what is {b_name}'s rank from the right end")
        expl = (f"{b_name} moves to {a_name}'s old place, {ord_n(a_left)} from left in a "
                f"row of {total}; rank from right = {total} - {a_left} + 1 = {ord_n(ask_b_right)}. "
                f"Answer: {ord_n(ask_b_right)}.")
        params = {"kind": "interchange_rank", "total": total,
                  "positions_before_left": {a_name: a_left, b_name: b_left},
                  "right_rank_before": {b_name: b_right},
                  "query": {"type": "rank_from_right_after", "person": b_name}}
        ans_ord = ord_n(ask_b_right)
        distr = [ord_n(ask_b_right + d) for d in (-2, -1, 1, 2) if ask_b_right + d > 0]
        return try_add(cands, used, rng, "ranking-and-order", diff, text, ans_ord,
                       distr[:3], expl, "interchange_rank", params)
    a_right_after = total - b_left + 1
    text = (f"In a {ctx} of {total} people, {a_name} is {ord_n(a_left)} from the left end "
            f"and {b_name} is {ord_n(b_left)} from the left end. They interchange positions. "
            f"After the interchange, what is {a_name}'s rank from the right end")
    expl = (f"{a_name} moves to {b_name}'s old place, {ord_n(b_left)} from left; rank from "
            f"right = {total} - {b_left} + 1 = {ord_n(a_right_after)}. Answer: {ord_n(a_right_after)}.")
    params = {"kind": "interchange_rank", "total": total,
              "positions_before_left": {a_name: a_left, b_name: b_left},
              "query": {"type": "rank_from_right_after", "person": a_name}}
    distr = [ord_n(a_right_after + d) for d in (-2, -1, 1, 2) if a_right_after + d > 0]
    return try_add(cands, used, rng, "ranking-and-order", diff, text, ord_n(a_right_after),
                   distr[:3], expl, "interchange_rank", params)


def _rank_order(cands, used, rng, diff):
    n = rng.choice([5, 5, 6]) if diff == "MEDIUM" else (6 if diff == "HARD" else rng.choice([6, 7, 7]))
    order = rng.sample(ALL_NAMES, n)  # tallest first
    clauses = [f"{order[i]} is taller than {order[i+1]}" for i in range(n - 1)]
    rng.shuffle(clauses)
    if clauses == [f"{order[i]} is taller than {order[i+1]}" for i in range(n - 1)] and n > 2:
        clauses[0], clauses[1] = clauses[1], clauses[0]
    qtype = rng.choice(["tallest", "shortest", "position", "immediate_taller",
                        "immediate_shorter", "between_count", "middle_or_rank"])
    query, answer, distr, expl_extra = {}, None, None, ""
    if qtype == "tallest":
        answer, query = order[0], {"type": "tallest"}
        distr = pick3(rng, order[1:])
        qtxt = "Who is the tallest among them"
    elif qtype == "shortest":
        answer, query = order[-1], {"type": "shortest"}
        distr = pick3(rng, order[:-1])
        qtxt = "Who is the shortest among them"
    elif qtype == "position":
        pos = rng.randrange(n)
        answer, query = ord_n(pos + 1), {"type": "position_from_tallest", "person": order[pos]}
        distr = [ord_n(pos + 1 + d) for d in (-2, -1, 1, 2, 3) if 1 <= pos + 1 + d <= n]
        qtxt = f"What is the position of {order[pos]} from the tallest end (1st = tallest)"
        expl_extra = f"{order[pos]} is {ord_n(pos+1)}. "
    elif qtype == "immediate_taller":
        pos = rng.randrange(1, n)
        answer, query = order[pos - 1], {"type": "immediate_taller", "person": order[pos]}
        distr = pick3(rng, [x for x in order if x != answer])
        qtxt = f"Who is immediately taller than {order[pos]}"
    elif qtype == "immediate_shorter":
        pos = rng.randrange(0, n - 1)
        answer, query = order[pos + 1], {"type": "immediate_shorter", "person": order[pos]}
        distr = pick3(rng, [x for x in order if x != answer])
        qtxt = f"Who is immediately shorter than {order[pos]}"
    elif qtype == "between_count":
        i, j = sorted(rng.sample(range(n), 2))
        cnt = j - i - 1
        answer, query = str(cnt), {"type": "persons_between", "between": [order[i], order[j]]}
        distr = num_distractors(rng, cnt, lo=0)
        qtxt = f"How many persons are between {order[i]} and {order[j]} in height"
    else:  # k-th tallest (named person)
        k = rng.randrange(2, n)  # 2nd..n-1th tallest index1..n-2 plus allow
        k = rng.randint(1, n - 2)
        answer, query = order[k], {"type": "kth_tallest", "k": k + 1}
        distr = pick3(rng, [x for x in order if x != answer])
        qtxt = f"Who is the {ord_n(k+1)} tallest among them"
    text = (f"Among {n} friends, the height comparisons are: {'; '.join(clauses)}. {qtxt}")
    chain = " > ".join(order)
    expl = (f"Arranging tallest to shortest: {chain}. {expl_extra}This gives {answer}. "
            f"Answer: {answer}.")
    params = {"kind": "order_chain_taller", "order_desc": order, "query": query, "total": n}
    return try_add(cands, used, rng, "ranking-and-order", diff, text, str(answer),
                   distr, expl, "order_chain", params)


def gen_ranking(cands, used, rng):
    slug = "ranking-and-order"
    fam_map = {
        "EASY": ["both", "other", "between"],
        "MEDIUM": ["interchange", "between", "order", "other", "both"],
        "HARD": ["order", "order", "interchange_total", "between"],
        "ADVANCED": ["order", "interchange_adv", "order", "interchange_total"],
    }
    for diff, quota in NEW_QUOTAS[slug].items():
        for slot in range(quota):
            for attempt in range(200):
                fam = fam_map[diff][(slot + attempt) % len(fam_map[diff])]
                if fam == "both":
                    ok = _rank_both(cands, used, rng, diff)
                elif fam == "other":
                    ok = _rank_other(cands, used, rng, diff)
                elif fam == "between":
                    ok = _rank_between(cands, used, rng, diff)
                elif fam == "interchange":
                    ok = _rank_interchange(cands, used, rng, diff)
                elif fam == "interchange_total":
                    ok = _rank_interchange(cands, used, rng, diff, advanced=False) or \
                        _rank_interchange(cands, used, rng, diff, advanced=True)
                elif fam == "interchange_adv":
                    ok = _rank_interchange(cands, used, rng, diff, advanced=True)
                else:
                    ok = _rank_order(cands, used, rng, diff)
                if ok:
                    break
            else:
                raise RuntimeError(f"ranking {diff} slot {slot} failed")


# ------------------------------------------------------------ blood relation
def _bt(roles, links, stem, qfrom, qto, ans, wrongs, levels, coded=False):
    return {"roles": roles, "links": links, "stem": stem, "qfrom": qfrom, "qto": qto,
            "ans": ans, "wrongs": wrongs, "levels": levels, "coded": coded}


REL_PHRASE = {"father_of": "father", "mother_of": "mother", "wife_of": "wife",
              "husband_of": "husband", "brother_of": "brother", "sister_of": "sister",
              "son_of": "son", "daughter_of": "daughter"}
BLOOD_TEMPLATES = [
    _bt([("A", "M"), ("B", "X")], [("A", "father_of", "B")],
        "{A} is the father of {B}. How is {A} related to {B}", "A", "B", "father",
        ["uncle", "brother", "grandfather"], "E"),
    _bt([("A", "F"), ("B", "X")], [("A", "mother_of", "B")],
        "{A} is the mother of {B}. How is {A} related to {B}", "A", "B", "mother",
        ["aunt", "sister", "grandmother"], "E"),
    _bt([("A", "M"), ("B", "X")], [("A", "brother_of", "B")],
        "{A} is the brother of {B}. How is {A} related to {B}", "A", "B", "brother",
        ["sister", "father", "son"], "E"),
    _bt([("A", "F"), ("B", "X")], [("A", "sister_of", "B")],
        "{A} is the sister of {B}. How is {A} related to {B}", "A", "B", "sister",
        ["brother", "mother", "wife"], "E"),
    _bt([("A", "F"), ("B", "M")], [("A", "wife_of", "B")],
        "{A} is the wife of {B}. How is {A} related to {B}", "A", "B", "wife",
        ["husband", "mother", "sister"], "E"),
    _bt([("A", "M"), ("B", "F")], [("A", "husband_of", "B")],
        "{A} is the husband of {B}. How is {A} related to {B}", "A", "B", "husband",
        ["wife", "father", "brother"], "E"),
    _bt([("G", "M"), ("F", "M"), ("C", "X")],
        [("G", "father_of", "F"), ("F", "father_of", "C")],
        "{G} is the father of {F}, and {F} is the father of {C}. How is {G} related to {C}",
        "G", "C", "paternal grandfather", ["maternal grandfather", "father", "uncle"], "EM"),
    _bt([("G", "F"), ("M", "F"), ("C", "X")],
        [("G", "mother_of", "M"), ("M", "mother_of", "C")],
        "{G} is the mother of {M}, and {M} is the mother of {C}. How is {G} related to {C}",
        "G", "C", "maternal grandmother", ["paternal grandmother", "mother", "aunt"], "EM"),
    _bt([("F", "M"), ("M", "F"), ("A", "M"), ("B", "X")],
        [("F", "father_of", "A"), ("F", "father_of", "B"), ("M", "mother_of", "A"),
         ("M", "mother_of", "B"), ("A", "brother_of", "B")],
        "{F} is the father of {A} and {B}. {M} is the mother of {A} and {B}. {A} is the "
        "brother of {B}. How is {A} related to {B}", "A", "B", "brother",
        ["sister", "father", "uncle"], "EM"),
    _bt([("G", "F"), ("D", "F"), ("C", "X")],
        [("G", "mother_of", "D"), ("D", "mother_of", "C")],
        "{G} is the mother of {D}, and {D} is the mother of {C}. How is {C} related to {G}",
        "C", "G", "grandchild", ["daughter", "niece", "sister"], "EM"),
    _bt([("G", "M"), ("M", "F"), ("C", "X")],
        [("G", "father_of", "M"), ("M", "mother_of", "C")],
        "{G} is the father of {M}, and {M} is the mother of {C}. How is {G} related to {C}",
        "G", "C", "maternal grandfather", ["paternal grandfather", "father", "uncle"], "M"),
    _bt([("G", "F"), ("F", "M"), ("C", "X")],
        [("G", "mother_of", "F"), ("F", "father_of", "C")],
        "{G} is the mother of {F}, and {F} is the father of {C}. How is {G} related to {C}",
        "G", "C", "paternal grandmother", ["maternal grandmother", "mother", "aunt"], "M"),
    _bt([("U", "M"), ("M", "F"), ("C", "X")],
        [("U", "brother_of", "M"), ("M", "mother_of", "C")],
        "{U} is the brother of {M}. {M} is the mother of {C}. How is {U} related to {C}",
        "U", "C", "maternal uncle", ["paternal uncle", "father", "grandfather"], "MH"),
    _bt([("A", "F"), ("F", "M"), ("C", "X")],
        [("A", "sister_of", "F"), ("F", "father_of", "C")],
        "{A} is the sister of {F}. {F} is the father of {C}. How is {A} related to {C}",
        "A", "C", "paternal aunt", ["maternal aunt", "mother", "grandmother"], "MH"),
    _bt([("P", "M"), ("S", "M"), ("W", "F")],
        [("P", "father_of", "S"), ("S", "son_of", "P"), ("W", "wife_of", "S")],
        "{S} is the son of {P}. {W} is the wife of {S}. How is {W} related to {P}",
        "W", "P", "daughter-in-law", ["daughter", "wife", "mother"], "MH"),
    _bt([("P", "F"), ("D", "F"), ("H", "M")],
        [("P", "mother_of", "D"), ("D", "daughter_of", "P"), ("H", "husband_of", "D")],
        "{D} is the daughter of {P}. {H} is the husband of {D}. How is {H} related to {P}",
        "H", "P", "son-in-law", ["son", "husband", "brother"], "MH"),
    _bt([("H", "M"), ("W", "F"), ("B", "M")],
        [("W", "wife_of", "H"), ("B", "brother_of", "W")],
        "{W} is the wife of {H}. {B} is the brother of {W}. How is {B} related to {H}",
        "B", "H", "brother-in-law", ["brother", "husband", "father"], "MH"),
    _bt([("W", "F"), ("H", "M"), ("S", "F")],
        [("H", "husband_of", "W"), ("S", "sister_of", "H")],
        "{H} is the husband of {W}. {S} is the sister of {H}. How is {S} related to {W}",
        "S", "W", "sister-in-law", ["sister", "wife", "mother"], "MH"),
    _bt([("E", "M"), ("S", "F"), ("N", "M")],
        [("E", "brother_of", "S"), ("N", "son_of", "S")],
        "{E} is the brother of {S}. {N} is the son of {S}. How is {N} related to {E}",
        "N", "E", "nephew", ["son", "brother", "grandson"], "MH"),
    _bt([("E", "F"), ("B", "M"), ("N", "F")],
        [("E", "sister_of", "B"), ("N", "daughter_of", "B")],
        "{E} is the sister of {B}. {N} is the daughter of {B}. How is {N} related to {E}",
        "N", "E", "niece", ["daughter", "sister", "granddaughter"], "MH"),
    _bt([("F", "M"), ("W", "F"), ("H", "M")],
        [("F", "father_of", "W"), ("W", "wife_of", "H")],
        "{F} is the father of {W}. {W} is the wife of {H}. How is {F} related to {H}",
        "F", "H", "father-in-law", ["father", "brother-in-law", "uncle"], "MH"),
    _bt([("M", "F"), ("H", "M"), ("W", "F")],
        [("M", "mother_of", "H"), ("H", "husband_of", "W")],
        "{M} is the mother of {H}. {H} is the husband of {W}. How is {M} related to {W}",
        "M", "W", "mother-in-law", ["mother", "sister-in-law", "aunt"], "MH"),
    _bt([("E", "M"), ("B", "M"), ("W", "F")],
        [("B", "brother_of", "E"), ("W", "wife_of", "B")],
        "{B} is the brother of {E}. {W} is the wife of {B}. How is {W} related to {E}",
        "W", "E", "sister-in-law", ["sister", "wife", "daughter"], "MH"),
    _bt([("E", "F"), ("S", "F"), ("H", "M")],
        [("S", "sister_of", "E"), ("H", "husband_of", "S")],
        "{S} is the sister of {E}. {H} is the husband of {S}. How is {H} related to {E}",
        "H", "E", "brother-in-law", ["brother", "husband", "son"], "MH"),
    _bt([("X", "F"), ("Y", "M"), ("Z", "X")],
        [("X", "mother_of", "Y"), ("Y", "father_of", "Z")],
        "", "X", "Z", "paternal grandmother",
        ["maternal grandmother", "mother", "aunt"], "HA", coded=True),
    _bt([("X", "M"), ("Y", "F"), ("Z", "X")],
        [("X", "father_of", "Y"), ("Y", "mother_of", "Z")],
        "", "X", "Z", "maternal grandfather",
        ["paternal grandfather", "father", "grandmother"], "HA", coded=True),
    _bt([("A", "F"), ("B", "M"), ("C", "M"), ("D", "X")],
        [("A", "wife_of", "B"), ("B", "son_of", "C"), ("C", "father_of", "D")],
        "", "A", "D", "sister-in-law", ["daughter-in-law", "wife", "sister"], "HA", coded=True),
    _bt([("M", "M"), ("Mo", "F"), ("W", "F")],
        [("M", "son_of", "Mo"), ("W", "daughter_of", "M")],
        "{M} says, pointing to {W}, 'She is the daughter of my mother's only son.' "
        "How is {M} related to {W}", "M", "W", "father",
        ["uncle", "brother", "grandfather"], "HA"),
    _bt([("M", "M"), ("Fa", "M"), ("W", "F")],
        [("M", "son_of", "Fa"), ("W", "wife_of", "M")],
        "{M} says, pointing to {W}, 'She is the wife of my father's only son.' "
        "How is {M} related to {W}", "M", "W", "husband",
        ["wife", "brother", "son"], "HA"),
    _bt([("W", "F"), ("Mo", "F"), ("M", "M")],
        [("W", "daughter_of", "Mo"), ("M", "brother_of", "W")],
        "{W} says, pointing to {M}, 'He is the brother of my mother's only daughter.' "
        "How is {M} related to {W}", "M", "W", "brother",
        ["sister", "father", "husband"], "HA"),
    _bt([("B", "M"), ("A", "F"), ("C", "X")],
        [("B", "brother_of", "A"), ("A", "mother_of", "C")],
        "{B} is the brother of {A}. {A} is the mother of {C}. How is {B} related to {C}",
        "B", "C", "maternal uncle", ["paternal uncle", "father", "grandfather"], "HA"),
    _bt([("F", "M"), ("H", "M"), ("W", "F"), ("C", "X")],
        [("F", "father_of", "H"), ("H", "husband_of", "W"), ("W", "mother_of", "C")],
        "{F} is the father of {H}. {H} is the husband of {W}. {W} is the mother of {C}. "
        "How is {F} related to {C}", "F", "C", "paternal grandfather",
        ["maternal grandfather", "father", "father-in-law"], "HA"),
    _bt([("A", "M"), ("B", "M"), ("C", "M"), ("D", "X")],
        [("A", "father_of", "B"), ("B", "father_of", "C"), ("C", "father_of", "D")],
        "{A} is the father of {B}. {B} is the father of {C}. {C} is the father of {D}. "
        "How is {A} related to {D}", "A", "D", "great-grandfather",
        ["grandfather", "paternal grandfather", "great-uncle"], "A"),
    _bt([("A", "F"), ("B", "F"), ("C", "F"), ("D", "X")],
        [("A", "mother_of", "B"), ("B", "mother_of", "C"), ("C", "mother_of", "D")],
        "{A} is the mother of {B}. {B} is the mother of {C}. {C} is the mother of {D}. "
        "How is {A} related to {D}", "A", "D", "maternal great-grandmother",
        ["maternal grandmother", "grandmother", "great-aunt"], "A"),
    _bt([("A", "M"), ("B", "M"), ("C", "M"), ("D", "X")],
        [("A", "father_of", "B"), ("B", "father_of", "C"), ("C", "father_of", "D")],
        "", "A", "D", "great-grandfather",
        ["grandfather", "father", "great-uncle"], "A", coded=True),
    _bt([("G", "M"), ("M", "F"), ("E", "F"), ("N", "M")],
        [("G", "father_of", "M"), ("N", "son_of", "G"), ("M", "mother_of", "E"),
         ("E", "sister_of", "N")],
        "{G} is the father of {M} and also the father of {N}. {M} is the mother of {E}. "
        "{E} says, introducing {N}, 'He is the son of my maternal grandfather.' "
        "How is {N} related to {E}", "N", "E", "maternal uncle",
        ["brother", "maternal grandfather", "father"], "A"),
    _bt([("W", "F"), ("H", "M"), ("S", "F"), ("C", "M")],
        [("W", "wife_of", "H"), ("S", "sister_of", "H"), ("C", "son_of", "S")],
        "{W} is the wife of {H}. {S} is the sister of {H}. {C} is the son of {S}. "
        "How is {H} related to {C}", "H", "C", "maternal uncle",
        ["paternal uncle", "father", "grandfather"], "A"),
]


def _blood_attempt(cands, used, rng, diff):
    pool = [t for t in BLOOD_TEMPLATES if diff[0] in t["levels"] or
            (diff == "HARD" and "H" in t["levels"])]
    if diff == "EASY":
        pool = [t for t in BLOOD_TEMPLATES if "E" in t["levels"]]
    elif diff == "MEDIUM":
        pool = [t for t in BLOOD_TEMPLATES if "M" in t["levels"]]
    elif diff == "HARD":
        pool = [t for t in BLOOD_TEMPLATES if "H" in t["levels"]]
    else:
        pool = [t for t in BLOOD_TEMPLATES if "A" in t["levels"]]
    if diff in ("HARD", "ADVANCED") and rng.random() < 0.35:
        coded_pool = [t for t in pool if t["coded"]]
        if coded_pool:
            pool = coded_pool
    tpl = rng.choice(pool)
    male, female = MALE[:], FEMALE[:]
    rng.shuffle(male); rng.shuffle(female)
    names = {}
    for key, gender in tpl["roles"]:
        if gender == "M":
            names[key] = male.pop()
        elif gender == "F":
            names[key] = female.pop()
        else:
            names[key] = (male if rng.random() < 0.5 else female).pop()
    links = [[names[a], rel, names[b]] for a, rel, b in tpl["links"]]
    symbols = {}
    if tpl["coded"]:
        sym_pool = list("@#$%&*")
        rng.shuffle(sym_pool)
        rel_to_sym = {}
        for _, rel, _ in tpl["links"]:
            if rel not in rel_to_sym:
                rel_to_sym[rel] = sym_pool.pop()
        symbols = {sym: rel for rel, sym in rel_to_sym.items()}
        defs = "; ".join(f"{symbols[s]} coded as '{s}'" for s in symbols)
        # definitions written explicitly with symbols
        defs = "; ".join(f"'{sym}' means {REL_PHRASE[rel]} of" for sym, rel in symbols.items())
        expr_parts = []
        for idx, (a, rel, b) in enumerate(tpl["links"]):
            if idx == 0:
                expr_parts.append(names[a])
            expr_parts.append(rel_to_sym[rel]); expr_parts.append(names[b])
        expr = " ".join(expr_parts)
        text = (f"In a code, {defs}. If {expr} is true, how is {names[tpl['qfrom']]} "
                f"related to {names[tpl['qto']]}")
        family = "blood_coded"
    else:
        text = tpl["stem"].format(**names)
        family = "blood_description"
    answer = tpl["ans"]
    distr = [d for d in tpl["wrongs"] if d != answer]
    expl = (f"Using the stated links {[tuple(x) for x in links]}, {names[tpl['qfrom']]} is "
            f"the {answer} of {names[tpl['qto']]}. Answer: {answer}.")
    params = {"kind": "blood_coded" if tpl["coded"] else "blood_relation",
              "links": links, "symbols": symbols,
              "query": {"from": names[tpl["qfrom"]], "to": names[tpl["qto"]],
                        "answer_relation": answer}}
    return try_add(cands, used, rng, "blood-relation", diff, text, answer, distr,
                   expl, family, params)


def gen_blood(cands, used, rng):
    for diff, quota in NEW_QUOTAS["blood-relation"].items():
        for slot in range(quota):
            for _ in range(200):
                if _blood_attempt(cands, used, rng, diff):
                    break
            else:
                raise RuntimeError(f"blood {diff} slot {slot} failed")


# ------------------------------------------------------------- word building
WORD_POOL = """train rain rate tear tone note road dirt artist radio ratio stain
action active animal answer apply argue arrow basic basket battle beauty begun
between bitter brain brave bridge bright bring brook button cabin cable cage
calendar camera canal candle canvas career carpet carry carton castle cattle cedar
center century certain chain chair chalk channel chapter charge charity charm chart
chase cheap cheese chemical chest chicken chief child choice choose circle citizen
civil claim cleaner clear clerk clever click client climate climb close cloth
cloud coach coast code coffee coin cold collar colour comfort command common
company compare contest control cook cool copper copy corner correct cottage cotton
country course cousin cover crack craft crash crazy cream create credit cricket
crisis critic crop cross crowd crown cruise crush culture cup cure curious
curtain curve custom cycle daily dairy damage danger dark data date daughter
dawn dealer dear debate debt decade decide decision decorate deep deer degree
demand dental department depend deposit desert design detail device diet differ difficult
digest dinner direct dirty discover discuss disease dismiss display distance divide doctor
dollar domain donate door double doubt dough dragon drama draw dream dress
drift drink drive drop dry duck dust duty eager eagle early earn
earth ease easily east eastern easy eat echo edge edit educate effort
either elder elect elegant element elephant employ empty enable enemy energy engine
enjoy enough enter entire entry envied equal equator equipment era error escape
essay essential estate estimate etch ethnic evaluate even evening event every evidence
evil exact examine example exceed exchange excuse exercise exist exit expand expect
expense expert explain explore export express extend extreme eye fabric factor fail
faint faith fall famous fancy farm fashion fast fate father fault favour
fear feather feature february feed feel fellow fence ferry festival fetch fever
fibre fiction field fierce fifth fifty fight figure file fill film final
finance find fine finger finish fire firm first fiscal fish fit fitness
fix flame flat flavour flee fleet flesh flexible flight float flood floor
flour flow fluid fly focus foe fog fold folk follow food fool
foot forbid force forest forget fork formal format former fortune forward foster
found frame free freeze frequent fresh friction friend frog from front frost
fruit fuel full fun function fund funny fur furniture further future gain
galaxy gallery game gap garment gas gather general gentle genuine gesture giant
gift girl give glad glance glare glass glide glimpse globe glory glove
goal goat gold golf good govern grab grace grade grain grant grape""".split()
# de-duplicate while keeping order
WORD_POOL = list(dict.fromkeys(w.lower() for w in WORD_POOL if w.isalpha() and len(w) >= 3))
SOURCES = ["administration", "environment", "international", "responsibility",
           "construction", "communication", "government", "management", "development",
           "understanding", "celebration", "educational", "information", "mathematics",
           "representation", "recommendation", "manufacturing", "opportunity",
           "personality", "availability", "significance", "characteristic",
           "entertainment", "independent", "contribution", "distribution", "generation",
           "superintendent", "organisation", "temperature", "experimentation",
           "discrimination", "concentration", "demonstration", "identification",
           "transportation", "classification", "investigation", "implementation",
           "imagination", "destination", "hospitality", "relationship", "scholarship",
           "membership", "leadership", "championship", "friendship", "ownership"]
DICT_CLUSTERS = [
    ["anchor", "angle", "animal", "answer", "apple"], ["band", "bank", "banner", "barely", "basic"],
    ["candle", "canvas", "career", "carpet", "carry"], ["delta", "desert", "design", "detail", "device"],
    ["eagle", "early", "earth", "easily", "eastern"], ["fabric", "factor", "famous", "fancy", "family"],
    ["garden", "garlic", "garment", "gather", "gentle"], ["harbor", "hardly", "harvest", "hazard", "health"],
    ["island", "issue", "item", "ivory", "ivory"], ["jungle", "junior", "justice", "justified"],
    ["kitchen", "knight", "kneel", "knock", "knot"], ["ladder", "lady", "lake", "lamp", "land"],
    ["magnet", "mango", "manor", "mantle", "maple"], ["needle", "neglect", "neighbour", "neither", "nerve"],
    ["ocean", "october", "offer", "officer", "often"], ["palace", "pale", "palm", "panel", "panic"],
    ["quartz", "quarter", "queen", "query", "quest"], ["ribbon", "ridge", "rifle", "rigid", "ring"],
    ["saddle", "sailor", "salad", "salary", "salmon"], ["timber", "timely", "tissue", "title", "toast"],
    ["umbrella", "uncle", "under", "union", "unique"], ["village", "vinegar", "violin", "virtual", "visible"],
    ["walnut", "wander", "wardrobe", "warmth", "warn"], ["yellow", "yield", "yoga", "yolk", "yonder"],
    ["zebra", "zenith", "zero", "zest", "zigzag"], ["baker", "balance", "ballad", "bamboo", "banana"],
    ["cobalt", "cobble", "cocoa", "coconut", "codify"], ["fossil", "foster", "fountain", "foxglove"],
    ["granite", "grape", "graph", "grasp", "grass"], ["harpoon", "harsh", "harvest", "haste", "hasty"],
]
DICT_CLUSTERS = [list(dict.fromkeys(c)) for c in DICT_CLUSTERS if len(set(c)) >= 4]
LETTER_PAIR_WORDS = ["background", "alphabet", "analysis", "bookkeeper", "celebrate",
                     "dictionary", "electric", "favourite", "garden", "harmony", "important",
                     "journey", "knowledge", "language", "mountain", "notebook", "opposite",
                     "particular", "question", "riverbank", "something", "together", "umbrella",
                     "vegetable", "waterfall", "yesterday", "zigzag", "training",
                     "pattern", "success", "committee", "mississippi", "responsible",
                     "environment", "character", "adventure", "breakfast", "chocolate", "dependent"]
REARRANGE_WORDS = ["orange", "garden", "silver", "planet", "winter", "bridge", "candle",
                   "dragon", "engine", "forest", "guitar", "harbor", "island", "jungle",
                   "kitten", "ladder", "market", "needle", "ocean", "pencil", "quartz",
                   "ribbon", "sunset", "tiger", "umbrella", "valley", "window", "yellow",
                   "zebra", "anchor", "basket", "castle", "desert", "eagle", "fabric"]


def _formable(source, word):
    return all(Counter(word)[c] <= Counter(source)[c] for c in Counter(word))


def _word_formable(cands, used, rng, diff, state, cannot=False):
    if state["src_idx"] >= len(state["sources"]):
        return False
    source = state["sources"][state["src_idx"]]; state["src_idx"] += 1
    sc = Counter(source)
    formable = [w for w in WORD_POOL if len(w) >= 4 and _formable(source, w)]
    non = [w for w in WORD_POOL if len(w) >= 4 and not _formable(source, w)]
    if len(formable) < 3 or len(non) < 3:
        return False
    # Close non-formable words: only 1-2 letter instances beyond the source,
    # so the violating word is not obvious by length alone.
    def excess(w):
        return sum((Counter(w) - sc).values())
    close_non = [w for w in non if 4 <= len(w) <= 8 and excess(w) <= 2]
    close_non.sort(key=lambda w: (excess(w), -sum((Counter(w) & sc).values()), w))
    non_pool = close_non if len(close_non) >= 3 else sorted(
        [w for w in non if len(w) <= 9],
        key=lambda w: (excess(w), -sum((Counter(w) & sc).values())))
    if cannot:
        answer = rng.choice(non_pool[:30])
        long_form = [w for w in formable if len(w) >= 5]
        distr = rng.sample(long_form if len(long_form) >= 3 else formable, 3)
        text = f"Which word cannot be formed from the letters of the word {source.upper()}"
        expl = (f"{answer.upper()} needs letters beyond {source.upper()} (letter counts "
                f"{dict(sorted(Counter(answer).items()))} exceed the source), while the "
                f"other words fit. Answer: {answer}.")
        kind = "word_not_formable"
    else:
        long_form = [w for w in formable if len(w) >= (6 if diff in ("HARD", "ADVANCED") else 5)]
        answer = rng.choice(long_form if long_form else formable)
        distr = rng.sample(non_pool[:30], 3)
        text = f"Which word can be formed from the letters of the word {source.upper()}"
        expl = (f"{answer.upper()} uses only letters available in {source.upper()} within "
                f"their counts. Answer: {answer}.")
        kind = "word_formable"
    params = {"kind": kind, "source": source.upper(), "source_letter_counts": dict(sorted(sc.items())),
              "options_words": [answer] + distr, "answer": answer,
              "query": {"type": "cannot_form" if cannot else "can_form"}}
    return try_add(cands, used, rng, "word-building", diff, text, answer, distr,
                   expl, kind, params)


def _word_dictionary(cands, used, rng, diff):
    cluster = rng.choice(DICT_CLUSTERS)
    words = rng.sample(cluster, 4)
    sorted_words = sorted(words)
    if diff == "EASY":
        pos = 1
    elif diff == "ADVANCED":
        pos = rng.choice([2, 3, 3, 4])
    elif diff == "HARD":
        pos = rng.choice([3, 4, 2])
    else:
        pos = rng.randint(1, 4)
    display = words[:]
    rng.shuffle(display)
    if display == sorted_words:
        display = display[1:] + display[:1]
    answer = sorted_words[pos - 1]
    distr = [w for w in words if w != answer]
    text = (f"Which word comes {ord_n(pos)} in dictionary order among the words "
            f"{', '.join(display)}")
    expl = (f"Dictionary order is {', '.join(sorted_words)}; the {ord_n(pos)} word is "
            f"{answer}. Answer: {answer}.")
    params = {"kind": "dictionary_order", "words": display, "sorted_words": sorted_words,
              "query": {"position": pos}}
    return try_add(cands, used, rng, "word-building", diff, text, answer, distr,
                   expl, "dictionary_order", params)


def _word_letter_pairs(cands, used, rng, diff, state):
    idx = state["lp_idx"]
    if idx >= len(state["lp_words"]):
        return False
    word = state["lp_words"][idx]; state["lp_idx"] += 1
    either = diff in ("ADVANCED",) or rng.random() < 0.5
    pairs = []
    for i in range(len(word) - 1):
        d = ord(word[i + 1]) - ord(word[i])
        if (abs(d) == 1) if either else (d == 1):
            pairs.append([word[i:i + 2], i])
    cnt = len(pairs)
    if either:
        rule = "differ by 1 in alphabetical position, in either order"
        kind = "letter_pairs_either"
    else:
        rule = "are consecutive in forward alphabetical order (second letter immediately follows the first)"
        kind = "letter_pairs_forward"
    text = (f"In the word {word.upper()}, how many adjacent letter pairs have letters that "
            f"{rule}")
    expl = (f"The qualifying adjacent pairs in {word.upper()} are "
            f"{[p[0] for p in pairs] or 'none'}, giving {cnt}. Answer: {cnt}.")
    params = {"kind": kind, "word": word.upper(), "pairs": pairs, "count": cnt,
              "either_order": either, "query": {"type": kind}}
    return try_add(cands, used, rng, "word-building", diff, text, str(cnt),
                   num_distractors(rng, cnt, lo=0), expl, kind, params)


_OPS = {
    "reverse": lambda w: w[::-1],
    "alphabetical": lambda w: "".join(sorted(w)),
    "alphabetical_descending": lambda w: "".join(sorted(w, reverse=True)),
    "swap_first_last": lambda w: w[-1] + w[1:-1] + w[0],
    "swap_first_two": lambda w: w[1] + w[0] + w[2:],
    "rotate_left": lambda w: w[1:] + w[:1],
}
_OP_PHRASE = {"reverse": "reversed", "alphabetical": "arranged in alphabetical order",
              "alphabetical_descending": "arranged in reverse alphabetical order",
              "swap_first_last": "with the first and last letters interchanged",
              "swap_first_two": "with the first two letters interchanged",
              "rotate_left": "shifted so the first letter moves to the end"}


def _word_rearrange(cands, used, rng, diff, state):
    idx = state["rr_idx"]
    if idx >= len(state["rr_words"]):
        return False
    word = state["rr_words"][idx].upper(); state["rr_idx"] += 1
    if diff == "EASY":
        ops = [rng.choice(["reverse", "alphabetical", "swap_first_last"])]
    elif diff == "MEDIUM":
        ops = [rng.choice(list(_OPS))]
    elif diff == "HARD":
        ops = rng.choice([["reverse", "swap_first_last"], ["rotate_left", "reverse"],
                          ["swap_first_two", "alphabetical"]])
    else:
        ops = rng.choice([["reverse", "alphabetical_descending"],
                          ["swap_first_last", "rotate_left"],
                          ["rotate_left", "swap_first_two", "reverse"]])
    result = word
    for op in ops:
        result = _OPS[op](result)
    if result == word:  # degenerate operation (e.g. EAGLE with equal ends swapped)
        return False
    distr, seen = [], {result}
    for op in rng.sample(list(_OPS), len(_OPS)):
        v = _OPS[op](word)
        if v not in seen:
            distr.append(v); seen.add(v)
        if len(distr) == 3:
            break
    if len(distr) < 3:
        for v in (word[::-1], "".join(sorted(word)), word[1:] + word[:1]):
            if v not in seen:
                distr.append(v); seen.add(v)
            if len(distr) == 3:
                break
    if len(distr) < 3:
        return False
    desc = ", then ".join(_OP_PHRASE[o] for o in ops)
    text = f"If the letters of the word {word} are {desc}, what word is obtained"
    expl = f"Applying the operations {_OP_PHRASE[ops[0]] if len(ops)==1 else ' in sequence'} to {word} gives {result}. Answer: {result}."
    params = {"kind": "rearrangement", "word": word, "operations": ops, "result": result,
              "query": {"type": "apply_operations"}}
    return try_add(cands, used, rng, "word-building", diff, text, result, distr[:3],
                   expl, "rearrangement", params)


def gen_word(cands, used, rng):
    state = {"sources": SOURCES[:], "src_idx": 0, "lp_words": LETTER_PAIR_WORDS[:],
             "lp_idx": 0, "rr_words": REARRANGE_WORDS[:], "rr_idx": 0}
    rng.shuffle(state["sources"]); rng.shuffle(state["lp_words"]); rng.shuffle(state["rr_words"])
    fam_map = {
        "EASY": ["formable", "dictionary", "letterpair", "rearrange"],
        "MEDIUM": ["formable", "cannot", "dictionary", "letterpair", "rearrange", "dictionary"],
        "HARD": ["cannot", "formable", "dictionary", "letterpair", "rearrange", "dictionary"],
        "ADVANCED": ["formable", "cannot", "dictionary", "letterpair", "rearrange"],
    }
    for diff, quota in NEW_QUOTAS["word-building"].items():
        for slot in range(quota):
            for attempt in range(200):
                fam = fam_map[diff][(slot + attempt) % len(fam_map[diff])]
                if fam == "formable":
                    ok = _word_formable(cands, used, rng, diff, state, cannot=False)
                elif fam == "cannot":
                    ok = _word_formable(cands, used, rng, diff, state, cannot=True)
                elif fam == "dictionary":
                    ok = _word_dictionary(cands, used, rng, diff)
                elif fam == "letterpair":
                    ok = _word_letter_pairs(cands, used, rng, diff, state)
                else:
                    ok = _word_rearrange(cands, used, rng, diff, state)
                if ok:
                    break
                # exhausted pools: reshuffle pointer families
                if state["src_idx"] >= len(state["sources"]):
                    state["src_idx"] = 0; rng.shuffle(state["sources"])
                if state["lp_idx"] >= len(state["lp_words"]):
                    state["lp_idx"] = 0; rng.shuffle(state["lp_words"])
                if state["rr_idx"] >= len(state["rr_words"]):
                    state["rr_idx"] = 0; rng.shuffle(state["rr_words"])
            else:
                raise RuntimeError(f"word {diff} slot {slot} failed")


# --------------------------------------------------------------- inequality
def _le_edges(chain_tokens):
    """Edges (x,y,strict) meaning x <= y (strict if x<y forced by that edge)."""
    variables = chain_tokens[0::2]; rels = chain_tokens[1::2]
    edges = []
    for a, rel, b in zip(variables, rels, variables[1:]):
        if rel == ">":
            edges.append((b, a, True))
        elif rel == ">=":
            edges.append((b, a, False))
        elif rel == "<":
            edges.append((a, b, True))
        elif rel == "<=":
            edges.append((a, b, False))
        elif rel == "=":
            edges.append((a, b, False)); edges.append((b, a, False))
    return edges


def _has_path(edges, src, dst, need_strict=False):
    # BFS over (node, used_strict)
    seen = {(src, False)}; stack = [(src, False)]
    while stack:
        node, st = stack.pop()
        if node == dst and (st or not need_strict):
            return True
        for x, y, s in edges:
            if x == node:
                ns = st or s
                if (y, ns) not in seen:
                    seen.add((y, ns)); stack.append((y, ns))
    return False


def _entails(edges, x, rel, y):
    if rel == "<":
        return _has_path(edges, x, y, need_strict=True)
    if rel == "<=":
        return _has_path(edges, x, y)
    if rel == ">":
        return _has_path(edges, y, x, need_strict=True)
    if rel == ">=":
        return _has_path(edges, y, x)
    if rel == "=":
        return _has_path(edges, x, y) and _has_path(edges, y, x)
    raise ValueError(rel)


def _inequality_attempt(cands, used, rng, diff, desired=None):
    if diff == "EASY":
        n = rng.choice([3, 4]); rel_pool = [">", "<", "=", ">", "<"]
    elif diff == "MEDIUM":
        n = rng.choice([4, 5]); rel_pool = [">", "<", ">=", "<=", "=", ">", "<"]
    elif diff == "HARD":
        n = rng.choice([5, 5, 6]); rel_pool = [">=", "<=", "=", ">", "<", ">=", "<="]
    else:
        n = rng.choice([5, 6]); rel_pool = [">", "<", ">=", "<=", "=", ">=", "<=", "="]
    variables = rng.sample(list("ABCDEFGH"), n)
    rels = [rng.choice(rel_pool) for _ in range(n - 1)]
    coded = (diff == "ADVANCED" and rng.random() < 0.65) or (diff == "HARD" and rng.random() < 0.35)
    symbols = {}
    display_rels = rels[:]
    if coded:
        syms = list("@#$%&"); rng.shuffle(syms)
        distinct = list(dict.fromkeys(rels)); rng.shuffle(distinct)
        # ensure at most 5 distinct (max rel types)
        mapping = {rel: syms[i] for i, rel in enumerate(distinct)}
        symbols = {sym: rel for rel, sym in mapping.items()}
        display_rels = [mapping[r] for r in rels]
    chain_tokens = []
    for i, v in enumerate(variables):
        chain_tokens.append(v)
        if i < len(display_rels):
            chain_tokens.append(display_rels[i])
    decoded_tokens = []
    for i, v in enumerate(variables):
        decoded_tokens.append(v)
        if i < len(rels):
            decoded_tokens.append(rels[i])
    edges = _le_edges(decoded_tokens)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    (i1, j1), (i2, j2) = rng.sample(pairs, 2)
    def make_concl(i, j):
        # random orientation
        if rng.random() < 0.5:
            x, y = variables[i], variables[j]
        else:
            x, y = variables[j], variables[i]
        rel = rng.choice([">", "<", ">=", "<=", "=", ">", "<"])
        return x, rel, y
    c1 = make_concl(i1, j1); c2 = make_concl(i2, j2)
    if f"{c1[0]}{c1[1]}{c1[2]}" == f"{c2[0]}{c2[1]}{c2[2]}":
        return False
    f1 = _entails(edges, *c1); f2 = _entails(edges, *c2)
    if f1 and f2:
        answer = "Both I and II follow"
    elif f1:
        answer = "Only I follows"
    elif f2:
        answer = "Only II follows"
    else:
        answer = "Neither I nor II follows"
    if desired is not None and answer != desired:
        return False
    concl_str = lambda c: f"{c[0]} {c[1]} {c[2]}"
    chain_disp = " ".join(chain_tokens)
    if coded:
        defs = "; ".join(f"{sym} means {rel}" for sym, rel in sorted(symbols.items()))
        text = (f"Symbols: {defs}. In code, {chain_disp} is true. Conclusions, written in "
                f"usual symbols, are I. {concl_str(c1)} II. {concl_str(c2)}. "
                f"Which conclusion(s) follow")
    else:
        text = (f"If {chain_disp} is true, which conclusions follow: "
                f"I. {concl_str(c1)} II. {concl_str(c2)}")
    def seg(i, j):
        toks = []
        for k in range(i, j + 1):
            toks.append(variables[k])
            if k < j:
                toks.append(rels[k])
        return " ".join(toks)
    expl = (f"From the segment {seg(i1, j1)}, I ({concl_str(c1)}) "
            f"{'follows' if f1 else 'does not follow'}; from {seg(i2, j2)}, II "
            f"({concl_str(c2)}) {'follows' if f2 else 'does not follow'}. "
            f"Answer: {answer}.")
    all_cats = ["Only I follows", "Only II follows", "Both I and II follow",
                "Neither I nor II follows"]
    distr = pick3(rng, all_cats[:], exclude=(answer,))
    params = {"kind": "inequality_coded" if coded else "inequality",
              "chain_tokens": chain_tokens, "decoded_chain_tokens": decoded_tokens,
              "symbols": symbols,
              "variables": variables, "relations": rels,
              "conclusions": [{"label": "I", "tokens": list(c1)},
                              {"label": "II", "tokens": list(c2)}],
              "follows": [f1, f2], "query": {"type": "conclusions_follow"}}
    return try_add(cands, used, rng, "inequality", diff, text, answer, distr,
                   expl, "inequality_coded" if coded else "inequality_chain", params)


def gen_inequality(cands, used, rng):
    # Target a balanced mix of conclusion categories (rejection sampling).
    pattern = ["Both I and II follow", "Only I follows", "Only II follows",
               "Neither I nor II follows", "Neither I nor II follows"]
    for diff, quota in NEW_QUOTAS["inequality"].items():
        for slot in range(quota):
            desired = pattern[slot % len(pattern)]
            for _ in range(3000):
                if _inequality_attempt(cands, used, rng, diff, desired=desired):
                    break
            else:
                raise RuntimeError(f"inequality {diff} slot {slot} failed")


# --------------------------------------------------------------------- build
def build():
    rng = random.Random(20261209)
    cands, used = [], set()
    gen_ranking(cands, used, rng)
    gen_blood(cands, used, rng)
    gen_word(cands, used, rng)
    gen_inequality(cands, used, rng)
    # verification against NEW_QUOTAS
    from collections import Counter as _C
    counts = _C((r["chapter_slug"], r["difficulty"]) for r in cands)
    for slug in ("ranking-and-order", "blood-relation", "word-building", "inequality"):
        for diff, quota in NEW_QUOTAS[slug].items():
            got = counts.get((slug, diff), 0)
            assert got == quota, (slug, diff, got, quota)
    assert len({r["question_text"] for r in cands}) == len(cands), "duplicate texts"
    for r in cands:
        opts = list(r["options"].values())
        assert len(opts) == 4 and len(set(opts)) == 4, r
        ans = r["options"][r["correct_option"]]
        assert ans in r["explanation"], r
        lo, hi = SCORE_RANGES[r["difficulty"]]
        assert lo <= r["_score"] <= hi, r
    return cands


generate = build
candidates = build
reasoning_gen_d_candidates = build

if __name__ == "__main__":
    rows = build()
    from collections import Counter
    print("total", len(rows))
    for slug in ("ranking-and-order", "blood-relation", "word-building", "inequality"):
        print(slug, dict(Counter(r["difficulty"] for r in rows if r["chapter_slug"] == slug)))
        print(" families:", dict(Counter(r["_family"] for r in rows if r["chapter_slug"] == slug)))
