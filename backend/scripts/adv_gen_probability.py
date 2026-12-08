"""Probability candidates. Answers by enumeration at generation; audit re-enumerates."""
from __future__ import annotations

import itertools
import math
import random
from fractions import Fraction

from adv_completion_common import NAMES, frac_str, add

CH = "probability"
BAGS = [("marbles", "pouch"), ("balls", "bag"), ("beads", "jar"), ("tokens", "box"), ("counters", "tray"), ("chips", "packet")]
COLOR_PAIRS = [("red", "blue"), ("green", "white"), ("black", "yellow"), ("red", "green"), ("blue", "yellow"), ("white", "black"), ("orange", "purple"), ("pink", "brown")]


def prob_add(cands, diff, text, fav, total, family, params, rng, expl_detail=""):
    ans_fr = Fraction(fav, total)
    ans = frac_str(ans_fr)
    expl = f"{expl_detail} {fav} of {total} equally likely outcomes qualify, so the probability is {fav}/{total} = {ans}."
    return add(cands, CH, diff, text, ans, frac_options_local(ans_fr), expl, family, params, audit_kind="probability", rng=rng)


def frac_options_local(fr):
    out = []
    for cand in [Fraction(fr.numerator + 1, fr.denominator), Fraction(fr.numerator, fr.denominator + 1), Fraction(fr.numerator + 2, fr.denominator + 3), Fraction(1, 2), Fraction(1, 3), Fraction(2, 3), Fraction(1, 4), Fraction(3, 4)]:
        if 0 < cand < 1 and cand != fr:
            s = frac_str(cand)
            if s not in out:
                out.append(s)
        if len(out) >= 3:
            break
    return out[:3]


def is_prime(n):
    if n < 2:
        return False
    for p in range(2, int(n ** 0.5) + 1):
        if n % p == 0:
            return False
    return True


def probability_candidates():
    cands = []
    rng = random.Random(53)

    # ---------- EASY bag one ----------
    idx = 0
    for (obj, cont), (c1, c2) in zip(BAGS * 3, COLOR_PAIRS * 3):
        for (n1, n2) in [(4, 6), (5, 3), (7, 3)]:
            total = n1 + n2
            target_first = idx % 2 == 0
            idx += 1
            nm = NAMES[idx % len(NAMES)]
            if target_first:
                colour, fav = c1, n1; other = c2
            else:
                colour, fav = c2, n2; other = c1
            ts = [
                f"A {cont} used by {nm} contains {n1} {c1} {obj} and {n2} {c2} {obj}. One {obj[:-1] if obj.endswith('s') else obj} is drawn at random. What is the probability it is {colour}?",
                f"{nm} picks one item blindly from a {cont} holding {n1} {c1} {obj} together with {n2} {c2} {obj}. Find the chance that the item picked is {colour}.",
                f"From {nm}'s {cont} of {n1} {c1} {obj} and {n2} {c2} {obj}, a single {obj[:-1]} is taken without looking. How likely is a {colour} one?",
            ]
            prob_add(cands, "EASY", ts[idx % 3], fav, total, "prob_bag_one", {"kind": "bag_one", "counts": {c1: n1, c2: n2}, "target": colour}, rng, f"There are {fav} {colour} {obj} among {total}.")
    # die one predicates sweep
    die_preds = [
        ("odd", lambda x: x % 2 == 1, "an odd number"),
        ("even", lambda x: x % 2 == 0, "an even number"),
        ("prime", lambda x: x in (2, 3, 5), "a prime number"),
        ("composite", lambda x: x in (4, 6), "a composite number"),
        ("multiple3", lambda x: x % 3 == 0, "a multiple of 3"),
        ("gt4", lambda x: x > 4, "a score greater than 4"),
        ("lt3", lambda x: x < 3, "a score less than 3"),
        ("not6", lambda x: x != 6, "a score other than 6"),
        ("square", lambda x: x in (1, 4), "a perfect square"),
        ("eq5", lambda x: x == 5, "the score 5"),
    ]
    for j, (code, fn, desc) in enumerate(die_preds * 2):
        fav = sum(1 for x in range(1, 7) if fn(x))
        if fav in (0, 6):
            continue
        nm = NAMES[(j + 5) % len(NAMES)]
        ts = [
            f"{nm} throws a fair die once. What is the probability of getting {desc}?",
            f"A single die is rolled by {nm}. Find the probability that the uppermost face shows {desc}.",
            f"{nm} spins a fair six-sided die one time. How likely is {desc} to appear?",
        ]
        prob_add(cands, "EASY", ts[j % 3], fav, 6, "prob_die_one", {"kind": "die_one", "pred": code}, rng, f"The favourable faces are {[x for x in range(1,7) if fn(x)]}.")
    # card one sweep
    card_preds = [
        ("red", 26, "a red card"),
        ("black", 26, "a black card"),
        ("hearts", 13, "a heart"),
        ("spades", 13, "a spade"),
        ("face", 12, "a face card (Jack, Queen or King)"),
        ("ace", 4, "an ace"),
        ("king", 4, "a king"),
        ("red_king", 2, "a red king"),
        ("black_queen", 2, "a black queen"),
        ("diamond_ace", 1, "the ace of diamonds"),
    ]
    for j, (code, fav, desc) in enumerate(card_preds * 2):
        nm = NAMES[(j + 9) % len(NAMES)]
        ts = [
            f"{nm} draws one card from a well-shuffled 52-card pack. What is the probability it is {desc}?",
            f"A card is taken at random from a shuffled deck by {nm}. Find the chance of obtaining {desc}.",
            f"One card is pulled blindly from {nm}'s 52-card deck. How likely is it to be {desc}?",
        ]
        prob_add(cands, "EASY", ts[j % 3], fav, 52, "prob_card_one", {"kind": "card_one", "pred": code}, rng, f"There are {fav} such cards in the pack.")
    # number range one sweep predicates
    range_cases = []
    for N in (12, 15, 18, 20, 24, 30):
        for div in (2, 3, 4, 5, 6):
            range_cases.append((1, N, "divisible", div, f"divisible by {div}"))
    for N in (15, 20, 25, 30):
        range_cases.append((1, N, "prime", None, "prime"))
        range_cases.append((1, N, "square", None, "a perfect square"))
    def pred_val(x, code, arg):
        if code == "divisible":
            return x % arg == 0
        if code == "prime":
            return is_prime(x)
        if code == "square":
            return int(x ** 0.5) ** 2 == x
        return False
    for j, (lo, hi, code, arg, desc) in enumerate(range_cases):
        fav = sum(1 for x in range(lo, hi + 1) if pred_val(x, code, arg))
        total = hi - lo + 1
        if fav in (0, total):
            continue
        nm = NAMES[(j + 13) % len(NAMES)]
        ts = [
            f"{nm} chooses an integer uniformly from {lo} to {hi}. What is the probability it is {desc}?",
            f"A number is picked at random from {lo} through {hi} by {nm}. Find the chance that it is {desc}.",
            f"One of the integers {lo}, {lo+1}, …, {hi} is selected by {nm} at random. How likely is the selection to be {desc}?",
        ]
        prob_add(cands, "EASY", ts[j % 3], fav, total, "prob_range_one", {"kind": "range_one", "lo": lo, "hi": hi, "pred": code, "arg": arg}, rng, f"Counting the qualifying integers gives {fav}.")
    # spinner / digits / month / weekday sweeps
    for j, (total, fav) in enumerate([(10, 3), (12, 5), (15, 4), (20, 7), (8, 3), (16, 6)]):
        nm = NAMES[(j + 17) % len(NAMES)]
        prob_add(cands, "EASY", f"{nm}'s spinner has {total} equal sectors, of which {fav} are marked. A spin lands uniformly. What is the probability of a marked sector?",
            fav, total, "prob_spinner", {"kind": "spinner", "total": total, "fav": fav}, rng, f"{fav} of the {total} sectors are marked.")
    for j, letter in enumerate(["S", "T", "M", "W", "F"]):
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        fav = sum(1 for d in days if d.startswith(letter))
        if fav == 0:
            continue
        nm = NAMES[(j + 21) % len(NAMES)]
        prob_add(cands, "EASY", f"{nm} picks a day of the week at random (all seven days equally likely). What is the probability its name begins with the letter {letter}?",
            fav, 7, "prob_weekday", {"kind": "weekday_letter", "letter": letter}, rng, f"The qualifying days are {[d for d in days if d.startswith(letter)]}.")
    for j, (code, fn, desc) in enumerate([("lt4", lambda x: x < 4, "less than 4"), ("even", lambda x: x % 2 == 0, "even"), ("gt7", lambda x: x > 7, "greater than 7"), ("multiple3", lambda x: x % 3 == 0, "a multiple of 3")]):
        fav = sum(1 for x in range(10) if fn(x))
        nm = NAMES[(j + 25) % len(NAMES)]
        prob_add(cands, "EASY", f"{nm} draws a decimal digit at random from 0 to 9. What is the probability the digit is {desc}?",
            fav, 10, "prob_digit", {"kind": "digit_pred", "pred": code}, rng, f"Qualifying digits give {fav} favourable cases.")
    # two coins / two dice sum easy variants
    for j, (desc, fav, params, detail) in enumerate([
        ("at most one head when two fair coins are tossed together", 3, {"kind": "coin_n", "n": 2, "event": "at_most_heads", "k": 1}, "Outcomes with at most one head are TT, HT and TH."),
        ("exactly one head when a pair of fair coins is tossed", 2, {"kind": "coin_n", "n": 2, "event": "exactly_heads", "k": 1}, "HT and TH qualify."),
        ("a total score of 6 when two fair dice are rolled", 5, {"kind": "two_dice", "event": "sum", "arg": 6}, "Pairs summing to 6 are listed by the dice outcomes."),
        ("a total score of 9 when a pair of dice is thrown", 4, {"kind": "two_dice", "event": "sum", "arg": 9}, "Pairs summing to 9 qualify."),
        ("equal scores when two dice are rolled together", 6, {"kind": "two_dice", "event": "equal", "arg": None}, "Doubles qualify."),
    ]):
        total = 4 if params["kind"] == "coin_n" else 36
        nm = NAMES[(j + 29) % len(NAMES)]
        prob_add(cands, "EASY", f"{nm} asks: what is the probability of {desc}?", fav, total, "prob_easy_pair", params, rng, detail)

    # ---------- MEDIUM ----------
    # coins n exact/atleast
    for j, (n, event, k) in enumerate([(3, "exactly_heads", 2), (3, "at_least_heads", 2), (4, "exactly_heads", 1), (4, "exactly_heads", 3), (4, "at_most_heads", 1), (5, "exactly_heads", 2), (5, "at_least_heads", 4)]):
        total = 2 ** n
        if event == "exactly_heads":
            fav = math.comb(n, k); desc = f"exactly {k} head{'s' if k!=1 else ''}"
        elif event == "at_least_heads":
            fav = sum(math.comb(n, t) for t in range(k, n + 1)); desc = f"at least {k} heads"
        else:
            fav = sum(math.comb(n, t) for t in range(0, k + 1)); desc = f"at most {k} head{'s' if k!=1 else ''}"
        nm = NAMES[(j + 33) % len(NAMES)]
        prob_add(cands, "MEDIUM", f"A fair coin is tossed {n} times by {nm}. What is the probability of getting {desc}?",
            fav, total, "prob_coin_n_med", {"kind": "coin_n", "n": n, "event": event, "k": k}, rng, f"Counting sequences with {desc} gives {fav}.")
    # two dice events sweep
    dice_cases = [
        ("sum", 4, "a total of 4"), ("sum", 5, "a total of 5"), ("sum", 8, "a total of 8"), ("sum", 10, "a total of 10"), ("sum", 11, "a total of 11"),
        ("equal", None, "equal scores"), ("both_even", None, "both scores even"), ("both_odd", None, "both scores odd"),
        ("sum_even", None, "an even total"), ("product_even", None, "an even product"), ("at_least_one_six", None, "at least one six"),
        ("first_gt_second", None, "the first score larger than the second"),
    ]
    for j, (event, arg, desc) in enumerate(dice_cases * 2):
        pairs = [(a, b) for a in range(1, 7) for b in range(1, 7)]
        def ok(p):
            a, b = p
            return {"sum": a + b == arg, "equal": a == b, "both_even": a % 2 == 0 and b % 2 == 0, "both_odd": a % 2 == 1 and b % 2 == 1, "sum_even": (a + b) % 2 == 0, "product_even": (a * b) % 2 == 0, "at_least_one_six": a == 6 or b == 6, "first_gt_second": a > b}[event]
        fav = sum(1 for p in pairs if ok(p))
        nm = NAMES[(j + 37) % len(NAMES)]
        prob_add(cands, "MEDIUM", f"Two fair dice are rolled by {nm}. What is the probability of obtaining {desc}?",
            fav, 36, "prob_two_dice_med", {"kind": "two_dice", "event": event, "arg": arg}, rng, f"Direct counting of the 36 ordered pairs gives {fav} favourable pairs.")
    # draws without replacement balls sweep
    for j, (n1, n2, event, code) in enumerate([
        (5, 4, "both target", "both_target"), (4, 6, "both target", "both_target"), (6, 3, "one of each colour", "one_each"),
        (3, 5, "at least one target", "at_least_one_target"), (7, 2, "both target", "both_target"), (4, 4, "one of each colour", "one_each"),
    ]):
        (c1, c2) = COLOR_PAIRS[j % len(COLOR_PAIRS)]
        nm = NAMES[(j + 41) % len(NAMES)]
        total_pairs = math.comb(n1 + n2, 2)
        if code == "both_target":
            fav = math.comb(n1, 2); desc = f"both {c1}"
            detail = f"Choose 2 of the {n1} {c1} {BAGS[j%len(BAGS)][0]}."
        elif code == "one_each":
            fav = n1 * n2; desc = f"one {c1} and one {c2}"
            detail = f"Mixed pairs count as {n1}×{n2}."
        else:
            fav = total_pairs - math.comb(n2, 2); desc = f"at least one {c1}"
            detail = f"Subtract all-{c2} pairs."
        prob_add(cands, "MEDIUM", f"From a bag holding {n1} {c1} balls and {n2} {c2} balls, two balls are drawn without replacement by {nm}. What is the probability they are {desc}?",
            fav, total_pairs, "prob_draws_norep_med", {"kind": "draws_no_rep", "counts": {c1: n1, c2: n2}, "draws": 2, "event": code, "target": c1}, rng, detail)
    # with replacement
    for j, (n1, n2) in enumerate([(4, 6), (3, 7), (5, 5), (6, 4)]):
        (c1, c2) = COLOR_PAIRS[(j + 2) % len(COLOR_PAIRS)]
        nm = NAMES[(j + 45) % len(NAMES)]
        fav = n1 * n1; total = (n1 + n2) ** 2
        prob_add(cands, "MEDIUM", f"Two draws are made with replacement from {nm}'s pouch of {n1} {c1} counters and {n2} {c2} counters. What is the probability both counters are {c1}?",
            fav, total, "prob_with_rep_med", {"kind": "draws_with_rep", "counts": {c1: n1, c2: n2}, "draws": 2, "event": "both_target", "target": c1}, rng, f"Ordered pairs with both {c1} number {n1}×{n1}.")
    # cards two draws medium
    for j, (event, desc, fav, code, extra) in enumerate([
        ("both hearts", "both hearts", math.comb(13, 2), "both_suit", {"suit": "hearts"}),
        ("both red", "both red cards", math.comb(26, 2), "both_red", {}),
        ("at least one ace", "at least one ace", math.comb(52, 2) - math.comb(48, 2), "at_least_one_ace", {}),
        ("both face cards", "both face cards", math.comb(12, 2), "both_face", {}),
        ("one ace and one king", "one ace and one king (in any order)", 16, "ace_king", {}),
    ]):
        nm = NAMES[(j + 49) % len(NAMES)]
        params = {"kind": "cards_draw", "draws": 2, "event": code}; params.update(extra)
        prob_add(cands, "MEDIUM", f"Two cards are drawn without replacement from a shuffled pack by {nm}. What is the probability the pair is {desc}?",
            fav, math.comb(52, 2), "prob_cards_two_med", params, rng, f"Favourable pairs number {fav}.")
    # conditional dice medium: given sum, prob both even / at least one 5 etc using enumeration
    for j, (given, event_desc, params) in enumerate([
        (8, "both scores even", {"kind": "cond_two_dice", "given_event": "sum", "given_arg": 8, "event": "both_even"}),
        (10, "at least one score equal to 5", {"kind": "cond_two_dice", "given_event": "sum", "given_arg": 10, "event": "at_least_one_5"}),
        (7, "the scores are equal", {"kind": "cond_two_dice", "given_event": "sum", "given_arg": 7, "event": "equal"}),
    ]):
        pairs = [(a, b) for a in range(1, 7) for b in range(1, 7) if a + b == given]
        if params["event"] == "both_even":
            fav = sum(1 for p in pairs if p[0] % 2 == 0 and p[1] % 2 == 0)
        elif params["event"] == "equal":
            fav = sum(1 for p in pairs if p[0] == p[1])
        else:
            fav = sum(1 for p in pairs if 5 in p)
        nm = NAMES[(j + 53) % len(NAMES)]
        prob_add(cands, "MEDIUM", f"Two fair dice are rolled by {nm} and the sum is known to be {given}. Given this sum, what is the probability that {event_desc}?",
            fav, len(pairs), "prob_cond_dice_med", params, rng, f"Pairs with sum {given} are {pairs}.")
    # committee medium
    for j, (men, women, size, k) in enumerate([(4, 5, 3, 2), (3, 6, 2, 1), (5, 4, 3, 1), (4, 4, 4, 2)]):
        fav = sum(math.comb(women, t) * math.comb(men, size - t) for t in range(k, size + 1) if 0 <= size - t <= men)
        total = math.comb(men + women, size)
        nm = NAMES[(j + 57) % len(NAMES)]
        prob_add(cands, "MEDIUM", f"A committee of {size} is chosen at random by {nm} from {women} women and {men} men. What is the probability it contains at least {k} woman{'en' if k!=1 else ''}?",
            fav, total, "prob_committee_med", {"kind": "committee", "men": men, "women": women, "size": size, "event": "at_least_k_women", "k": k}, rng, f"Favourable committees number {fav}.")
    # boxes random medium (choose box equally then draw)
    for j, (b1, b2) in enumerate([({"red": 2, "blue": 3}, {"red": 3, "blue": 2}), ({"red": 4, "blue": 1}, {"red": 1, "blue": 4}), ({"red": 3, "blue": 2}, {"red": 2, "blue": 3})]):
        p1 = Fraction(b1["red"], sum(b1.values())); p2 = Fraction(b2["red"], sum(b2.values()))
        ans = (p1 + p2) / 2
        nm = NAMES[(j + 1) % len(NAMES)]
        text = f"{nm} first picks one of two boxes at random: box X holds {b1['red']} red and {b1['blue']} blue balls, box Y holds {b2['red']} red and {b2['blue']} blue balls. A ball is then drawn from the chosen box. What is the probability it is red?"
        add(cands, CH, "MEDIUM", text, frac_str(ans), frac_options_local(ans), f"Average the red chances {frac_str(p1)} and {frac_str(p2)} to get {frac_str(ans)}, i.e. {frac_str(ans)}.", "prob_boxes_med", {"kind": "boxes_random", "boxes": [b1, b2], "target": "red"}, audit_kind="probability", rng=rng)

    # ---------- HARD ----------
    # cards draws 3-4 exact/atleast
    for j, (draws, event, k, desc, params_extra) in enumerate([
        (3, "exactly_k_hearts", 1, "exactly one heart", {"suit": "hearts"}),
        (3, "exactly_k_aces", 2, "exactly two aces", {}),
        (4, "exactly_k_hearts", 2, "exactly two hearts", {"suit": "hearts"}),
        (3, "at_least_k_red", 2, "at least two red cards", {}),
        (4, "all_same_suit", None, "all four cards of the same suit", {}),
    ]):
        total = math.comb(52, draws)
        if event == "exactly_k_hearts":
            fav = math.comb(13, k) * math.comb(39, draws - k)
        elif event == "exactly_k_aces":
            fav = math.comb(4, k) * math.comb(48, draws - k)
        elif event == "at_least_k_red":
            fav = sum(math.comb(26, t) * math.comb(26, draws - t) for t in range(k, draws + 1))
        else:
            fav = 4
        nm = NAMES[(j + 5) % len(NAMES)]
        params = {"kind": "cards_draw", "draws": draws, "event": event, "k": k}; params.update(params_extra)
        prob_add(cands, "HARD", f"{draws} cards are drawn from a shuffled 52-card deck by {nm}. What is the probability the draw contains {desc}?",
            fav, total, "prob_cards_draw_hard", params, rng, f"Favourable draws number {fav} out of {total}.")
    # balls draws 3 without replacement exact/atleast/all colours
    for j, (counts, event, desc, params) in enumerate([
        ({"red": 6, "blue": 5}, "exactly_k_target", "exactly two red balls when 3 are drawn", {"kind": "draws_no_rep", "counts": {"red": 6, "blue": 5}, "draws": 3, "event": "exactly_k_target", "target": "red", "k": 2}),
        ({"red": 5, "blue": 4}, "at_least_k_target", "at least two red balls among 3 drawn", {"kind": "draws_no_rep", "counts": {"red": 5, "blue": 4}, "draws": 3, "event": "at_least_k_target", "target": "red", "k": 2}),
        ({"red": 4, "blue": 5, "yellow": 3}, "all_colours", "one ball of each colour when 3 are drawn", {"kind": "draws_no_rep", "counts": {"red": 4, "blue": 5, "yellow": 3}, "draws": 3, "event": "all_colours"}),
        ({"black": 4, "white": 6}, "all_same", "all three balls the same colour", {"kind": "draws_no_rep", "counts": {"black": 4, "white": 6}, "draws": 3, "event": "all_same"}),
    ]):
        total_n = sum(counts.values()); draws = params["draws"]; total = math.comb(total_n, draws)
        if event == "exactly_k_target":
            tgt = counts["red"]; fav = math.comb(tgt, 2) * math.comb(total_n - tgt, 1)
        elif event == "at_least_k_target":
            tgt = counts["red"]; fav = sum(math.comb(tgt, t) * math.comb(total_n - tgt, draws - t) for t in range(2, draws + 1))
        elif event == "all_colours":
            fav = 4 * 5 * 3
        else:
            fav = math.comb(4, 3) + math.comb(6, 3)
        nm = NAMES[(j + 9) % len(NAMES)]
        colour_txt = ", ".join(f"{v} {k}" for k, v in counts.items())
        prob_add(cands, "HARD", f"An urn used by {nm} contains {colour_txt} balls. Three balls are selected without replacement. Find the probability of obtaining {desc}.",
            fav, total, "prob_balls_draw_hard", params, rng, f"Favourable selections number {fav}.")
    # dice n times exact face / sums three dice
    for j, (n, face, k) in enumerate([(3, 6, 1), (4, 6, 1), (4, 6, 2), (3, 1, 1)]):
        fav = math.comb(n, k) * (5 ** (n - k)); total = 6 ** n
        nm = NAMES[(j + 13) % len(NAMES)]
        prob_add(cands, "HARD", f"A fair die is rolled {n} times by {nm}. What is the probability of getting exactly {k} occurrence{'s' if k!=1 else ''} of the face {face}?",
            fav, total, "prob_dice_n_face", {"kind": "dice_n_exact_face", "n": n, "face": face, "k": k}, rng, f"Choose the positions of the {face}s and fill the rest with non-{face} faces.")
    for j, s in enumerate([9, 10, 12, 17]):
        triples = [(a, b, c) for a in range(1, 7) for b in range(1, 7) for c in range(1, 7) if a + b + c == s]
        nm = NAMES[(j + 17) % len(NAMES)]
        prob_add(cands, "HARD", f"Three fair dice are rolled by {nm}. What is the probability their scores add to {s}?",
            len(triples), 216, "prob_three_dice_sum", {"kind": "dice_n_sum", "n": 3, "arg": s}, rng, f"Enumeration gives {len(triples)} triples with sum {s}.")
    # conditional balls / bayes hard
    for j, (nred, nblue) in enumerate([(5, 4), (6, 5), (4, 6)]):
        # given first red, prob second red (without replacement)
        fav = nred - 1; total = nred + nblue - 1
        nm = NAMES[(j + 21) % len(NAMES)]
        prob_add(cands, "HARD", f"A bag with {nred} red and {nblue} blue balls is used by {nm}. Two balls are drawn without replacement and the first is known to be red. Given that, what is the probability the second is also red?",
            fav, total, "prob_cond_balls_hard", {"kind": "cond_first_ball", "counts": {"red": nred, "blue": nblue}, "first": "red", "target": "red"}, rng, f"After removing one red, {fav} red remain among {total}.")
    for j, (b1, b2) in enumerate([({"red": 3, "white": 2}, {"red": 1, "white": 4})]):
        # bayes box A prob given red observed
        pA = Fraction(1, 2) * Fraction(b1["red"], sum(b1.values()))
        pB = Fraction(1, 2) * Fraction(b2["red"], sum(b2.values()))
        ans = pA / (pA + pB)
        nm = NAMES[(j + 25) % len(NAMES)]
        text = f"Box A holds {b1['red']} red and {b1['white']} white balls; box B holds {b2['red']} red and {b2['white']} white balls. {nm} picks a box at random and draws a red ball. What is the probability box A was picked?"
        add(cands, CH, "HARD", text, frac_str(ans), frac_options_local(ans), f"Bayes: P(A and red)={frac_str(pA)}, P(B and red)={frac_str(pB)}, so conditional probability={frac_str(ans)}, i.e. {frac_str(ans)}.", "prob_bayes_hard", {"kind": "bayes_boxes", "boxes": [b1, b2], "observed": "red", "asked": 0}, audit_kind="probability", rng=rng)
    # two numbers without replacement hard
    for j, (hi, event, desc) in enumerate([(10, "product_odd", "an odd product"), (12, "sum_even", "an even sum"), (10, "both_prime", "both numbers prime")]):
        nums = list(range(1, hi + 1))
        pairs = [(a, b) for a, b in itertools.combinations(nums, 2)]
        if event == "product_odd":
            fav = sum(1 for a, b in pairs if (a * b) % 2 == 1)
        elif event == "sum_even":
            fav = sum(1 for a, b in pairs if (a + b) % 2 == 0)
        else:
            fav = sum(1 for a, b in pairs if is_prime(a) and is_prime(b))
        nm = NAMES[(j + 29) % len(NAMES)]
        prob_add(cands, "HARD", f"Two distinct numbers are drawn without replacement from 1 to {hi} by {nm}. What is the probability their product gives {desc}?" if event == "product_odd" else f"Two distinct numbers are drawn without replacement from 1 to {hi} by {nm}. What is the probability they give {desc}?",
            fav, len(pairs), "prob_two_numbers_hard", {"kind": "two_numbers", "lo": 1, "hi": hi, "event": event}, rng, f"Favourable pairs number {fav} out of {len(pairs)}.")
    # digits/code hard
    for j, code_len in enumerate([3, 4]):
        perms = list(itertools.permutations(range(10), code_len))
        fav = sum(1 for p in perms if p[0] == 0)
        nm = NAMES[(j + 33) % len(NAMES)]
        prob_add(cands, "HARD", f"A {code_len}-digit code is formed by {nm} choosing {code_len} distinct digits from 0 to 9 in order. What is the probability its first digit is 0?",
            fav, len(perms), "prob_code_first_zero", {"kind": "code_distinct", "length": code_len, "first": 0}, rng, f"Permutations starting with 0 number {fav}.")
    for j, s in enumerate([9, 10, 17]):
        nums = [n for n in range(10, 100) if sum(map(int, str(n))) == s]
        nm = NAMES[(j + 37) % len(NAMES)]
        prob_add(cands, "HARD", f"A two-digit number is chosen uniformly from 10 to 99 by {nm}. What is the probability its digits sum to {s}?",
            len(nums), 90, "prob_digits_sum_hard", {"kind": "range_one", "lo": 10, "hi": 99, "pred": "digits_sum", "arg": s}, rng, f"Qualifying numbers are {nums}.")
    # divisible xor hard
    for j, (hi, a_, b_) in enumerate([(100, 4, 6), (60, 3, 5), (90, 4, 9)]):
        fav = sum(1 for x in range(1, hi + 1) if (x % a_ == 0) ^ (x % b_ == 0))
        nm = NAMES[(j + 41) % len(NAMES)]
        prob_add(cands, "HARD", f"An integer from 1 to {hi} is chosen by {nm}. What is the probability it is divisible by {a_} or by {b_} but not by both?",
            fav, hi, "prob_xor_div", {"kind": "range_one", "lo": 1, "hi": hi, "pred": "xor_divisible", "arg": [a_, b_]}, rng, f"Exactly-one-divisible integers number {fav}.")
    # alternating coins / first head conditional
    for j, n in enumerate([4, 5]):
        seqs = list(itertools.product("HT", repeat=n))
        fav = sum(1 for s in seqs if all(s[k] != s[k+1] for k in range(n-1)))
        nm = NAMES[(j + 45) % len(NAMES)]
        prob_add(cands, "HARD", f"A fair coin is tossed {n} times by {nm}. What is the probability heads and tails alternate on every toss?",
            fav, 2 ** n, "prob_alternating", {"kind": "coin_n", "n": n, "event": "alternating"}, rng, f"Only two alternating sequences qualify.")
    # at least one girl conditional family
    for j, n in enumerate([2, 3]):
        seqs = list(itertools.product("BG", repeat=n))
        elig = [s for s in seqs if "G" in s]
        fav = sum(1 for s in elig if all(x == "G" for x in s))
        nm = NAMES[(j + 49) % len(NAMES)]
        prob_add(cands, "HARD", f"A family with {n} children is known by {nm} to include at least one girl, with all boy/girl sequences equally likely. What is the probability all the children are girls?",
            fav, len(elig), "prob_family_cond", {"kind": "family_atleast_girl", "n": n}, rng, f"Eligible sequences are {len(elig)} in number.")
    return cands
