"""Generate original Arithmetic Maths Average questions evidenced by the supplied PDFs."""

from __future__ import annotations

import random

from arithmetic_completion_percentage import (
    Builder,
    Built,
    NAMES,
    nice_money,
    money,
    num,
    pick,
)


def families():
    def avg_basic(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Basic average, combined average and new-observation variants."""
        name = NAMES[(c * 11 + m) % len(NAMES)]
        if diff == "EASY":
            values = [pick(rng, [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]) for _ in range(5)]
            total = sum(values)
            avg = total / 5
            if m == 0:
                return b.make(
                    f"{name} has five numbers: {', '.join(str(v) for v in values)}. Find their average.",
                    num(avg),
                    [num(avg + 1), num(avg - 1), num(total + 1), num(total)],
                    f"Average = {num(total)}/5 = {num(avg)}.",
                    "avg-basic", m, "basic", rng)
            n2 = pick(rng, [6, 7, 8, 9, 10])
            extra = pick(rng, [10, 20, 30, 40, 50])
            new_avg = (total + extra) / (5 + 1)
            return b.make(
                f"{name}'s five numbers average {num(avg)}; a sixth number {extra} is added. Find the new average.",
                num(new_avg),
                [num(avg), num(new_avg + 1), num(new_avg - 1), num(extra)],
                f"New average = ({num(total)} + {num(extra)})/6 = {num(new_avg)}.",
                "avg-basic", m, "new", rng)
        if diff == "MEDIUM":
            n1 = pick(rng, [10, 20, 30, 40, 50])
            n2 = pick(rng, [5, 10, 15, 20])
            s1 = pick(rng, [100, 200, 300, 400, 500]) * n1
            s2 = pick(rng, [150, 250, 350, 450, 550]) * n2
            avg_all = (s1 + s2) / (n1 + n2)
            if m == 0:
                return b.make(
                    f"Group one has {n1} numbers with total {num(s1)}; group two has {n2} numbers with total {num(s2)}. Find the combined average.",
                    num(avg_all),
                    [num(avg_all + 1), num(avg_all - 1), num(s1 / n1), num(s2 / n2)],
                    f"Combined average = ({num(s1)} + {num(s2)})/({n1} + {n2}) = {num(avg_all)}.",
                    "avg-basic", m, "combined", rng)
            # weighted average
            w1 = pick(rng, [1, 2, 3, 4])
            w2 = pick(rng, [1, 2, 3, 4])
            score1 = pick(rng, [40, 50, 60, 70, 80])
            score2 = pick(rng, [40, 50, 60, 70, 80])
            wavg = (w1 * score1 + w2 * score2) / (w1 + w2)
            return b.make(
                f"A student has two exams with weights {w1} and {w2} scoring {score1}% and {score2}% respectively. Find the weighted average.",
                num(wavg),
                [num(wavg + 1), num(wavg - 1), num(score1), num(score2)],
                f"Weighted average = ({w1} x {score1} + {w2} x {score2})/({w1} + {w2}) = {num(wavg)}.",
                "avg-basic", m, "wavg", rng)
        # HARD
        n = pick(rng, [10, 20, 30, 40])
        avg = pick(rng, [60, 70, 80, 90])
        new_val = pick(rng, [80, 90, 100, 110, 120])
        new_avg = (n * avg - avg + new_val) / n
        if m == 0:
            return b.make(
                f"The average age of {n} persons is {num(avg)}. One person aged {num(new_val)} replaces an existing person. Find the new average.",
                num(new_avg),
                [num(new_avg + 1), num(new_avg - 1), num(avg), num(new_val)],
                f"New average = ({n} x {num(avg)} - {num(avg)} + {num(new_val)})/{n} = {num(new_avg)}.",
                "avg-basic", m, "change", rng)
        return b.make(
            f"The average of {n} numbers is {num(avg)}. A new number {new_val} is included and the average becomes {num(new_avg)}. Find the sum of the original numbers.",
            num(n * avg),
            [num(n * avg + new_val), num(n * avg - new_val), num(new_val), num(n * avg)],
            f"Original sum = {n} x {num(avg)} = {num(n * avg)}.",
            "avg-basic", m, "sum", rng)

    def avg_missing(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Missing observation from an average, and AP-based averages."""
        if diff not in ("MEDIUM", "HARD"):
            return None
        n = pick(rng, [10, 20, 30, 40])
        avg = pick(rng, [50, 60, 70, 80, 90])
        total = n * avg
        missing = pick(rng, [40, 60, 80, 100, 120, 140])
        if m == 0:
            return b.make(
                f"The average of {n} numbers is {num(avg)} (total {num(total)}). One number is missing. Find the sum of the remaining numbers.",
                num(total - missing),
                [num(missing), num(total), num(total + missing), num(missing * 2)],
                f"Total = {num(total)}; remaining sum = {num(total - missing)}.",
                "avg-missing", m, "missing", rng)
        # arithmetic progression: average of AP = middle term
        terms = pick(rng, [5, 7, 9, 11])
        first = pick(rng, [10, 20, 30, 40, 50, 60])
        last = first + (terms - 1) * pick(rng, [5, 10, 15, 20])
        ap_avg = (first + last) / 2
        return b.make(
            f"The average of an arithmetic progression of {terms} terms with first term {num(first)} and last term {num(last)} is?",
            num(ap_avg),
            [num(ap_avg + 1), num(ap_avg - 1), num(first), num(last)],
            f"AP average = (first + last)/2 = {num(first)} + {num(last)} over 2 = {num(ap_avg)}.",
            "avg-missing", m, "ap", rng)

    return [avg_basic, avg_missing]
