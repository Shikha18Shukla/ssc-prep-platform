"""Generate original Arithmetic Maths Simple Interest questions evidenced by the supplied PDFs."""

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
    def si_formula(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Simple interest: interest, amount and missing-value variants."""
        name = NAMES[(c * 3 + m) % len(NAMES)]
        if diff == "EASY":
            p = nice_money(rng, 1000, 10000, 100)
            r = pick(rng, [5, 10, 12, 15, 20])
            t = pick(rng, [1, 2, 3])
            si = p * r * t / 100
            if m == 0:
                return b.make(
                    f"{name} borrows Rs {num(p)} at {r}% p.a. simple interest for {t} years. Find the simple interest.",
                    num(si),
                    [money(p + si), money(si * 2), money(si * 3)],
                    f"SI = P x R x T/100 = {num(p)} x {r} x {t}/100 = {num(si)}.",
                    "si-formula", m, "interest", rng)
            return b.make(
                f"{name} borrows Rs {num(p)} at {r}% p.a. simple interest for {t} years. Find the amount.",
                money(p + si),
                [money(si), money(p), money((p + si) * 0.9)],
                f"Amount = Principal + SI = {num(p)} + {num(si)} = Rs {num(p + si)}.",
                "si-formula", m, "amount", rng)
        if diff == "MEDIUM":
            p = nice_money(rng, 5000, 50000, 100)
            r = pick(rng, [5, 8, 10, 12, 15])
            t = pick(rng, [2, 3, 4])
            si = p * r * t / 100
            if m == 0:
                return b.make(
                    f"{name} borrows Rs {num(p)} at {r}% p.a. simple interest for {t} years. Find the amount.",
                    money(p + si),
                    [money(si), money(p), money((p + si) * 1.1)],
                    f"Interest = {num(p)} x {r} x {t}/100 = {num(si)}; amount = {num(p)} + {num(si)} = Rs {num(p + si)}.",
                    "si-formula", m, "amount", rng)
            return b.make(
                f"{name} borrows Rs {num(p)} at {r}% p.a. simple interest of Rs {num(si)}. Find the time in years.",
                num(t),
                [num(t * 2), num(t * 3), num(t * 4)],
                f"T = SI x 100/(P x R) = {num(si)} x 100/({num(p)} x {r}) = {num(t)} years.",
                "si-formula", m, "time", rng)
        p = nice_money(rng, 20000, 80000, 100)
        r = pick(rng, [8, 10, 12])
        t = pick(rng, [2, 4])
        si = p * r * t / 100
        if m == 0:
            return b.make(
                f"A sum of Rs {num(p)} at {r}% p.a. simple interest amounts to Rs {num(p + si)} in {t} years. Find the principal.",
                money(p),
                [money(si), money(p * 2), money(p * 3)],
                f"P = SI x 100/(R x T) = {num(si)} x 100/({r} x {t}) = Rs {num(p)}.",
                "si-formula", m, "principal", rng)
        return b.make(
            f"A sum at {r}% p.a. simple interest amounts to Rs {num(p + si)} in {t} years. What is the simple interest?",
            num(si),
            [money(p), money(si * 2), money(p + si)],
            f"SI = P x R x T/100 = {num(p)} x {r} x {t}/100 = {num(si)}.",
            "si-formula", m, "interest2", rng)

    def si_invest(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Compare simple interest across principals / times, or discount a future amount."""
        name = NAMES[(c * 5 + m) % len(NAMES)]
        item = ["a fixed deposit", "a recurring deposit", "a savings account", "a PPF deposit", "a chit fund"][c % 5]
        if diff == "EASY":
            p1 = nice_money(rng, 1000, 5000, 100)
            p2 = nice_money(rng, 1000, 5000, 100)
            r = pick(rng, [5, 10, 8, 12])
            i1 = p1 * r / 100
            i2 = p2 * r / 100
            if m == 0:
                return b.make(
                    f"Two persons separately invest in {item} at {r}% p.a. simple interest. Who earns more interest?",
                    money(max(i1, i2)),
                    [money(max(i1, i2) + 1), money(min(i1, i2) - 1), money((i1 + i2) / 2)],
                    f"Interest = Principal x Rate x Time/100 with Time = 1 year; Rs {num(max(i1, i2))} earns more.",
                    "si-invest", m, "compare", rng)
            return b.make(
                f"Two persons invest Rs {num(p1)} and Rs {num(p2)} in {item} at {r}% p.a. simple interest for 2 years. Find the total interest earned by both together.",
                money((p1 + p2) * r * 2 / 100),
                [money((p1 + p2) * r / 100), money((p1 + p2) * r * 2 / 200), money((p1 + p2) * r * 3 / 100)],
                f"Total interest = (P1 + P2) x R x T/100 = {num((p1 + p2) * r * 2 / 100)}.",
                "si-invest", m, "total", rng)
        if diff == "MEDIUM":
            p1 = nice_money(rng, 2000, 20000, 100)
            p2 = nice_money(rng, 2000, 20000, 100)
            t1 = pick(rng, [1, 2, 3])
            t2 = pick(rng, [2, 4, 6])
            r = pick(rng, [6, 8, 10, 12])
            i1 = p1 * r * t1 / 100
            i2 = p2 * r * t2 / 100
            return b.make(
                f"Two persons invest in {item} at {r}% p.a. simple interest. First invested Rs {num(p1)} for {t1} years; second invested Rs {num(p2)} for {t2} years. Find the difference in interest earned.",
                money(abs(i1 - i2)),
                [money(i1 + i2), money((i1 + i2) / 2), money(max(i1, i2))],
                f"I1 = {num(i1)}; I2 = {num(i2)}; difference = {num(abs(i1 - i2))}.",
                "si-invest", m, "diff", rng)
        future = nice_money(rng, 20000, 120000, 100)
        r = pick(rng, [8, 10, 12])
        t = pick(rng, [2, 3])
        pv = future * 100 / (100 + r * t)
        if pv != int(pv):
            pv = future * 100 / (100 + r * 2)
            t = 2
        return b.make(
            f"The present value of Rs {num(future)} to be received in {t} years at {r}% p.a. simple interest is?",
            money(int(pv)),
            [money(future), money(int(pv) * 2), money(int(pv) * 3)],
            f"PV = F/(1 + R x T/100) = {num(future)}/(1 + {r} x {t}/100) = Rs {num(int(pv))}.",
            "si-invest", m, "pv", rng)

    return [si_formula, si_invest]
