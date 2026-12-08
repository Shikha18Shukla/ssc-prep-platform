"""Generate original Arithmetic Maths Compound Interest questions evidenced by the supplied PDFs."""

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
    def ci_formula(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Compound interest: amount, interest, rate and principal variants."""
        name = NAMES[(c * 4 + m) % len(NAMES)]
        if diff == "EASY":
            p = nice_money(rng, 1000, 10000, 100)
            r = pick(rng, [5, 10, 12, 15, 20])
            t = 1
            amt = p * (1 + r / 100) ** t
            if m == 0:
                return b.make(
                    f"{name} invests Rs {num(p)} at {r}% p.a. compound interest for {t} years. Find the amount.",
                    money(amt),
                    [money(p), money(amt * 0.9), money(amt * 1.1)],
                    f"Amount = P(1 + R/100)^T = {num(p)}(1 + {r}/100)^{t} = Rs {num(amt)}.",
                    "ci-formula", m, "amount", rng)
            r2 = 10
            amt2 = p * (1 + r2 / 100) ** 2
            return b.make(
                f"{name} invests Rs {num(p)} at {r2}% p.a. compound interest for 2 years. Find the compound interest.",
                money(amt2 - p),
                [money(p), money(amt2 - p + 1), money(p * r2 * 2 / 100)],
                f"CI = P(1 + R/100)^2 - P = {num(amt2 - p)}.",
                "ci-formula", m, "ci", rng)
        if diff == "MEDIUM":
            p = nice_money(rng, 5000, 50000, 100)
            r = 10
            t = 2
            ci = p * ((1 + r / 100) ** t - 1)
            if m == 0:
                return b.make(
                    f"{name} invests Rs {num(p)} at {r}% p.a. compound interest for {t} years. Find the compound interest.",
                    money(ci),
                    [money(p), money(ci + 1), money(ci - 1)],
                    f"CI = P[(1 + R/100)^T - 1] = {num(p)}[(1 + {r}/100)^{t} - 1] = {num(ci)}.",
                    "ci-formula", m, "ci2", rng)
            return b.make(
                f"{name} invests Rs {num(p)} at {r}% p.a. compound interest for {t} years. Find the amount.",
                money(p + ci),
                [money(ci), money(p), money((p + ci) * 1.1)],
                f"Amount = P + CI = {num(p)} + {num(ci)} = Rs {num(p + ci)}.",
                "ci-formula", m, "amount2", rng)
        p = nice_money(rng, 20000, 100000, 100)
        r = 10
        t = 2
        ci = p * ((1 + r / 100) ** t - 1)
        if m == 0:
            return b.make(
                f"{name} invests Rs {num(p)} at {r}% p.a. compound interest for {t} years and the compound interest is Rs {num(ci)}. Find the amount.",
                money(p + ci),
                [money(ci), money(p), money((p + ci) * 0.9)],
                f"Amount = P + CI = {num(p)} + {num(ci)} = Rs {num(p + ci)}.",
                "ci-formula", m, "amount3", rng)
        target = p * (1 + 10 / 100) ** t
        return b.make(
            f"The rate of compound interest at which Rs {num(p)} becomes Rs {num(int(target))} in {t} years?",
            "10%",
            ["5%", "15%", "20%", "25%"],
            f"Amount = P(1 + R/100)^T; (1 + R/100)^{t} = {num(int(target))}/{num(p)}; R = 10%.",
            "ci-formula", m, "rate", rng)

    def ci_vs_si(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Difference between simple and compound interest."""
        name = NAMES[(c * 7 + m) % len(NAMES)]
        p = nice_money(rng, 5000, 100000, 100)
        r = 10
        t = 2
        si = p * r * t / 100
        ci = p * ((1 + r / 100) ** t - 1)
        if diff == "EASY":
            return b.make(
                f"{name} invests Rs {num(p)} at {r}% p.a. simple as well as compound interest for {t} years. Find the difference between the interest earned.",
                money(ci - si),
                [money(ci + si), money(ci), money(si), money((ci + si) / 2)],
                f"CI - SI = {num(ci)} - {num(si)} = {num(ci - si)}.",
                "ci-vs-si", m, "diff", rng)
        if diff == "MEDIUM":
            return b.make(
                f"{name} invests Rs {num(p)} at {r}% p.a. compound interest for {t} years. The simple interest for the same period is Rs {num(si)}. Find the amount.",
                money(p + ci),
                [money(ci), money(p), money((p + ci) * 1.1)],
                f"CI = {num(ci)}; amount = {num(p)} + {num(ci)} = Rs {num(p + ci)}.",
                "ci-vs-si", m, "amount", rng)
        return b.make(
            f"At {r}% p.a. compound interest, a sum earns simple interest Rs {num(si)} over {t} years. Find the compound interest.",
            money(ci),
            [money(si), money(p), money(ci + 1)],
            f"CI = P[(1 + R/100)^T - 1] = {num(p)}[(1 + {r}/100)^{t} - 1] = {num(ci)}.",
            "ci-vs-si", m, "ci2", rng)

    return [ci_formula, ci_vs_si]
