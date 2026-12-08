"""Generate original Arithmetic Maths Ratio and Proportion questions evidenced by the supplied PDFs."""

from __future__ import annotations

import math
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


def _multipliers(answer_k: int, rng: random.Random):
    return [m for m in (1, 2, 3, 5, 7, 11) if m != answer_k][:3]


def families():
    def ratio_basic(bb: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Simplification, equivalence, proportion and fourth proportional variants."""
        name = NAMES[(c * 6 + m) % len(NAMES)]
        if diff == "EASY":
            x = pick(rng, [2, 3, 4, 5, 6, 8, 10, 12, 15, 20])
            y = pick(rng, [3, 4, 5, 6, 8, 9, 10, 12, 15, 18, 20, 25])
            g = math.gcd(int(x), int(y))
            xs, ys = x // g, y // g
            if m == 0:
                return bb.make(
                    f"{name} has two quantities in the ratio {x}:{y}. Simplify the ratio.",
                    f"{xs}:{ys}",
                    [f"{x}:{y}", f"{ys}:{xs}", f"{x * 2}:{y * 2}", f"{ys * 2}:{xs * 2}"],
                    f"{x}:{y} simplifies to {xs}:{ys} by dividing both terms by {g}.",
                    "ratio-basic", m, "simplify", rng)
            k = pick(rng, [2, 3, 4, 5, 6, 8, 10, 12])
            if m == 1:
                ms = _multipliers(k, rng)
                return bb.make(
                    f"Express the ratio {x}:{y} as an equivalent ratio when multiplied by {k}.",
                    f"{x * k}:{y * k}",
                    [f"{x * mm}:{y * mm}" for mm in ms],
                    f"Equivalent ratio of {x}:{y} multiplied by {k} is {x * k}:{y * k}.",
                    "ratio-basic", m, "equivalent", rng)
            return bb.make(
                f"Find the fourth proportional of {x}, {y} and {num(x * 2)}.",
                num(y * 2),
                [num(y * 2 + 1), num(y * 2 - 1), num(y * 2 * 2), num(y * 2 + 10)],
                f"Fourth proportional = y x (x*2)/x = {num(y * 2)}.",
                "ratio-basic", m, "fourth", rng)
        if diff == "MEDIUM":
            a = pick(rng, [60, 90, 120, 150, 180, 240, 300, 360, 450])
            b = pick(rng, [90, 120, 150, 180, 240, 270, 300, 360, 450, 540])
            d = pick(rng, [180, 270, 360, 450, 540, 720, 900])
            if m == 0:
                ans = b * d / a
                if ans != int(ans):
                    return None
                return bb.make(
                    f"The fourth proportional of {num(a)}, {num(b)} and {num(d)} is?",
                    num(ans),
                    [num(ans + 1), num(ans - 1), num(ans * 2), num(ans * 3)],
                    f"Fourth proportional = b x d/a = {num(b)} x {num(d)}/{num(a)} = {num(ans)}.",
                    "ratio-basic", m, "fourth", rng)
            total = pick(rng, [1000, 2000, 3000, 5000, 8000, 10000, 12000, 15000, 20000, 25000])
            r1 = pick(rng, [2, 3, 4, 5, 6, 8])
            r2 = pick(rng, [3, 4, 5, 6, 8, 9, 10, 12])
            if (r1 + r2) not in (5, 7, 9, 11, 13, 14, 16, 18, 20, 21, 24):
                r2 = r1 * 2 + 1
            part1 = total * r1 / (r1 + r2)
            if part1 != int(part1):
                return None
            part2 = total - part1
            if m == 1:
                return bb.make(
                    f"Rs {num(total)} is divided between two persons in the ratio {r1}:{r2}. Find the first person's share.",
                    money(part1),
                    [money(part2), money(total - part1), money(part1 + 1), money(part2 + 1)],
                    f"First share = {r1}/({r1} + {r2}) x {num(total)} = Rs {num(part1)}.",
                    "ratio-basic", m, "divide", rng)
            return bb.make(
                f"If {a} units of one thing correspond to {b} units of the other, then {num(a * 2)} units correspond to how much?",
                num(b * 2),
                [num(b * 2 + 1), num(b * 2 - 1), num(b * 2 * 2), num(b * 2 + 10)],
                f"Proportion: a:b = c:d; {num(a * 2)}:{num(b)} corresponds to {num(b * 2)}:{num(b)}.",
                "ratio-basic", m, "prop", rng)
        x = pick(rng, [2, 3, 4, 5, 6, 8, 10, 12, 15, 20])
        y = pick(rng, [3, 4, 5, 6, 8, 9, 10, 12, 15, 18, 20, 25])
        if m == 0:
            return bb.make(
                f"Two quantities X and Y are inversely proportional. If X = {num(x * 2)}, then Y = {num(y * 2)}. Find the value of X x Y.",
                num(x * 2 * y * 2),
                [num(x * 2 * y * 2 + 1), num(x * 2 * y * 2 - 1), num(x * 2 * y * 2 * 2), num(x * 2 * y * 2 + 10)],
                f"Inverse proportion: X x Y = k = {num(x * 2 * y * 2)}.",
                "ratio-basic", m, "inverse", rng)
        return bb.make(
            f"The ratio of two numbers is {x}:{y} and their sum is Rs {num(x * 20 + y * 20)}. Find the larger number.",
            num(y * 20),
            [num(y * 20 + 1), num(y * 20 - 1), num(x * 20), num(x * 20 + 10)],
            f"Numbers = {x * 20} and {y * 20}; larger = {num(y * 20)}.",
            "ratio-basic", m, "sum", rng)

    def ratio_share(bb: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Ratio-based share and discount variants."""
        name = NAMES[(c * 8 + m) % len(NAMES)]
        if diff == "EASY":
            profit = nice_money(rng, 1000, 20000, 100)
            share = nice_money(rng, 100, 2000, 10)
            other = profit - share
            if m == 0:
                return bb.make(
                    f"{name} and a partner invest Rs {num(share)} and Rs {num(other)} respectively. The total profit is Rs {num(profit)}. Find each share.",
                    money(share),
                    [money(profit - share), money(share + 10), money(other), money(profit)],
                    f"Shares are in the investment ratio; first share = Rs {num(share)}.",
                    "ratio-share", m, "easy", rng)
            return bb.make(
                f"{name} sells an article at Rs {num(profit + 1000)} with a profit of Rs {num(100)}. Find the cost price.",
                money(profit + 900),
                [money(profit + 1000), money(profit + 900), money(100), money(profit)],
                f"Cost = Selling - Profit = {num(profit + 1000)} - {num(100)} = Rs {num(profit + 900)}.",
                "ratio-share", m, "cp", rng)
        if diff == "MEDIUM":
            total = pick(rng, [1000, 2000, 3000, 5000, 8000, 10000, 12000, 15000, 20000, 25000])
            r1 = 2
            r2 = 3
            part1 = total * r1 / (r1 + r2)
            part2 = total - part1
            if m == 0:
                return bb.make(
                    f"Rs {num(total)} is divided between two persons in the ratio {r1}:{r2}. Find the second person's share.",
                    money(part2),
                    [money(part1), money(total - part1), money(part2 + 1), money(part1 + 1)],
                    f"Second share = {r2}/({r1} + {r2}) x {num(total)} = Rs {num(part2)}.",
                    "ratio-share", m, "share2", rng)
            disc = pick(rng, [5, 10, 15, 20])
            selling = nice_money(rng, 1000, 20000, 100)
            reduced = int(selling * (100 - disc) / 100)
            return bb.make(
                f"A shopkeeper gives a discount of {disc}% on an item marked Rs {num(selling)}. Find the selling price after discount.",
                money(reduced),
                [money(selling), money(reduced + 10), money(int(selling * 0.8)), money(int(selling * 1.1))],
                f"Discount = {disc}% of {num(selling)} = {num(int(selling * disc / 100))}; selling price = {num(reduced)}.",
                "ratio-share", m, "discount", rng)
        profit = nice_money(rng, 1000, 20000, 100)
        share = nice_money(rng, 100, 2000, 10)
        if m == 0:
            return bb.make(
                f"{name} and a partner invest Rs {num(share)} and Rs {num(profit - share)} respectively. The total profit is Rs {num(profit)}. Find the first partner's share.",
                money(share),
                [money(profit - share), money(share + 10), money(profit), money(share - 10)],
                f"First share = Rs {num(share)}.",
                "ratio-share", m, "hard", rng)
        return bb.make(
            f"{name} sells an article at Rs {num(profit + 1000)} with a profit of Rs {num(100)}. Find the cost price.",
            money(profit + 900),
            [money(profit + 1000), money(profit + 900), money(100), money(profit)],
            f"Cost = Selling - Profit = {num(profit + 1000)} - {num(100)} = Rs {num(profit + 900)}.",
            "ratio-share", m, "cp", rng)

    return [ratio_basic, ratio_share]
