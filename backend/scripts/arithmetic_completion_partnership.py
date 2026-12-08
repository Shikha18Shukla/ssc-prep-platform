"""Generate original Arithmetic Maths Partnership questions evidenced by the supplied PDFs."""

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
    def part_profit(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Profit sharing in capital:time ratio."""
        name = NAMES[(c * 9 + m) % len(NAMES)]
        if diff == "EASY":
            p1 = nice_money(rng, 20000, 60000, 100) * 2
            p2 = p1 * 3 // 2
            profit = nice_money(rng, 1000, 20000, 100)
            share1 = profit * p1 / (p1 + p2)
            if m == 0:
                return b.make(
                    f"Two partners {name.split()[0]} and {name.split()[0]} invest Rs {num(p1)} and Rs {num(p2)} respectively and the total profit is Rs {num(profit)}. Find the first partner's share.",
                    money(share1),
                    [money(profit - share1), money(share1 + 1), money(profit), money(share1 - 1)],
                    f"First partner share = {num(p1)}/{num(p1 + p2)} x {num(profit)} = Rs {num(share1)}.",
                    "part-profit", m, "easy", rng)
            return b.make(
                f"Two partners invest Rs {num(p1)} and Rs {num(p2)} for the same time. The annual profit is Rs {num(profit)}. Find the second partner's share.",
                money(profit - share1),
                [money(share1), money(profit), money(share1 + 1), money(profit - share1 - 1)],
                f"Second partner share = {num(p2)}/{num(p1 + p2)} x {num(profit)} = Rs {num(profit - share1)}.",
                "part-profit", m, "easy2", rng)
        if diff == "MEDIUM":
            p1 = nice_money(rng, 20000, 60000, 100)
            p2 = p1 * 2
            t1 = 6
            t2 = 12
            profit = nice_money(rng, 48000, 480000, 100)
            num1 = p1 * t1
            den = num1 + p2 * t2
            share1 = profit * num1 / den
            return b.make(
                f"Partners invested Rs {num(p1)} and Rs {num(p2)} for {t1} and {t2} months respectively. The total profit is Rs {num(profit)}. Find the first partner's share.",
                money(share1),
                [money(profit - share1), money(share1 + 1), money(profit), money(share1 - 1)],
                f"Ratio = {num(p1)} x {t1}:{num(p2)} x {t2}; first share = {num(num1)}/{num(den)} x {num(profit)} = Rs {num(share1)}.",
                "part-profit", m, "med", rng)
        # HARD
        p1 = nice_money(rng, 20000, 100000, 100)
        p2 = p1
        t1 = 6
        t2 = 12
        profit = nice_money(rng, 24000, 240000, 100)
        share2 = profit * 2 / 3
        return b.make(
            f"Partner A invested Rs {num(p1)} for {t1} months and partner B invested Rs {num(p2)} for {t2} months. The total profit is Rs {num(profit)}. Find partner's B share.",
            money(share2),
            [money(profit - share2), money(share2 + 1), money(profit), money(share2 - 1)],
            f"B's share = {num(p2)} x {t2}/{num(p1) * t1 + num(p2) * t2} x {num(profit)} = Rs {num(share2)}.",
            "part-profit", m, "hard", rng)

    def part_working(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Working vs sleeping partner profit split."""
        if diff != "MEDIUM" and diff != "HARD":
            return None
        capital = nice_money(rng, 50000, 500000, 1000)
        profit = nice_money(rng, 12000, 120000, 100)
        if diff == "MEDIUM":
            sleeping_share = nice_money(rng, 1000, 12000, 100)
            working_share = profit - sleeping_share
            return b.make(
                f"In a partnership, one partner works and the other sleeps. The sleeping partner gets Rs {num(sleeping_share)} of the profit Rs {num(profit)}. Find the working partner's share.",
                money(working_share),
                [money(sleeping_share), money(profit), money(working_share + 1), money(sleeping_share + 1)],
                f"Sleeping share = Rs {num(sleeping_share)}; working share = profit - sleeping = Rs {num(working_share)}.",
                "part-working", m, "work", rng)
        working_share = nice_money(rng, 2000, 20000, 100)
        sleeping_share = profit - working_share
        if sleeping_share < 0:
            sleeping_share = nice_money(rng, 1000, min(12000, int(profit)), 100)
            working_share = profit - sleeping_share
        return b.make(
            f"In a partnership, the working partner gets Rs {num(working_share)} as his share of the profit Rs {num(profit)}. Find the sleeping partner's share.",
            money(sleeping_share),
            [money(working_share), money(profit), money(sleeping_share + 1), money(working_share + 1)],
            f"Sleeping share = profit - working share = Rs {num(sleeping_share)}.",
            "part-working", m, "work2", rng)

    return [part_profit, part_working]
