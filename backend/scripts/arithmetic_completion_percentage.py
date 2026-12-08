"""Generate original Arithmetic Maths questions evidenced by the supplied PDFs.

Only Percentage, Profit & Loss and Discount are generated.  Every question is
built from an explicit arithmetic recipe with a recomputed answer; the importer
performs the final independent duplicate/option checks against the live bank.
"""

from __future__ import annotations

import json
import random
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "data" / "pdf_completion"
OUT.mkdir(parents=True, exist_ok=True)

NAMES = ["Rohan", "Meera", "Amit", "Priya", "Karan", "Neha", "Vikram", "Anita", "Suresh", "Pooja", "Rahul", "Sneha"]
ITEMS = ["a mixer grinder", "a ceiling fan", "a wristwatch", "a school bag", "a water cooler", "a table fan",
         "a digital camera", "a sewing machine", "a pressure cooker", "a bicycle", "a printer", "a microwave oven"]
SHOPS = ["a local shop", "an electronics store", "a department store", "a furniture showroom",
         "a stationery shop", "a mobile store", "a garment shop", "a hardware store"]
PRODUCTS = ["rice", "wheat", "sugar", "tea", "coffee", "cooking oil", "flour", "pulses", "milk", "apples"]


def norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def num(value: float) -> str:
    if abs(value - round(value)) < 1e-9:
        return f"{int(round(value)):,}"
    return f"{value:,.2f}".rstrip("0").rstrip(".")


def money(value: float) -> str:
    return "Rs " + num(value)


def pct(value: float) -> str:
    return num(value) + "%"


def perturb(answer: str):
    """Return plausible numeric alternatives to a formatted answer."""
    raw = answer.strip()
    prefix = ""
    suffix = ""
    if raw.startswith("Rs "):
        prefix, raw = "Rs ", raw[3:]
    m = re.match(r"^(-?[\d,]+(?:\.\d+)?)(.*)$", raw)
    if not m:
        return ["None of these", "Cannot be determined", "Data insufficient"]
    number = float(m.group(1).replace(",", ""))
    suffix = m.group(2)
    out = []
    for factor in (1.1, 0.9, 1.2, 0.8, 1.05, 0.95):
        candidate = number * factor
        if suffix == "%":
            text = pct(candidate)
        elif suffix.strip() in {"kg", "litre", "litres", "days", "hours", "months", "years", "items"}:
            text = num(candidate) + suffix
        elif prefix:
            text = money(candidate)
        else:
            text = num(candidate)
        if text not in out:
            out.append(text)
    return out


def ratio_text(a: float, b: float) -> str:
    # a:b reduced to small integers when possible
    from math import gcd
    ia, ib = int(round(a * 100)), int(round(b * 100))
    g = gcd(ia, ib) or 1
    return f"{ia // g}:{ib // g}"


@dataclass
class Built:
    text: str
    answer: str
    options: list[str]
    explanation: str
    family: str
    mode: int
    context: str


class Builder:
    def __init__(self, chapter: str):
        self.chapter = chapter
        self.existing = {
            norm(row["question_text"])
            for row in json.loads((OUT / "existing_arithmetic_texts.json").read_text(encoding="utf-8"))
        }
        self.seen: set[str] = set()
        self.signatures: dict[str, int] = {}

    def make(self, text: str, answer: str, distractors: list[str], explanation: str,
             family: str, mode: int, context: str, rng: random.Random) -> Built | None:
        key = norm(text)
        if key in self.existing or key in self.seen:
            return None
        options = [answer]
        for value in distractors:
            value = value.strip()
            if value and value not in options:
                options.append(value)
        # deterministic fallback perturbations when a recipe supplied too few
        if len(options) < 4:
            for candidate in perturb(answer):
                if candidate not in options:
                    options.append(candidate)
                if len(options) == 4:
                    break
        if len(options) > 4:
            options = options[:4]
        rng.shuffle(options)
        self.seen.add(key)
        sig = f"{family}|{mode}|{context}"
        self.signatures[sig] = self.signatures.get(sig, 0) + 1
        return Built(text=text, answer=answer, options=options, explanation=explanation,
                     family=family, mode=mode, context=context)

    def sig_ok(self, family: str, mode: int, context: str, limit: int = 1) -> bool:
        return self.signatures.get(f"{family}|{mode}|{context}", 0) < limit


def pick(rng: random.Random, values):
    return rng.choice(values)


def nice_money(rng: random.Random, low: int, high: int, step: int = 50) -> int:
    return rng.randrange(low // step, high // step + 1) * step


def percentage_families():
    def f1(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        name = NAMES[(c * 3 + m) % len(NAMES)]
        if diff == "EASY":
            p = pick(rng, [10, 15, 20, 25, 30, 40, 50])
            n = pick(rng, [200, 400, 600, 800, 1200, 1500, 2400, 3600])
            if m == 0:
                ans = p * n / 100
                return b.make(f"A student scored {p}% in a test worth {n} marks. How many marks did the student score?",
                              num(ans), [num(ans + p), num(n - ans), num(ans * 1.1), num(ans * 0.9)],
                              f"{p}% of {n} = {p}/100 x {n} = {num(ans)} marks.", "percent-of", m, "exam", rng)
            if m == 1:
                n = pick(rng, [200, 400, 500, 800, 1000, 2000])
                ans = p * n / 100
                return b.make(f"In a survey, {p}% of the people surveyed said they prefer tea. If {num(ans)} people prefer tea, how many people were surveyed?",
                              num(n), [num(n * 0.8), num(n * 1.2), num(ans), num(n - ans)],
                              f"Number surveyed = {num(ans)} x 100/{p} = {num(n)}.", "percent-of", m, "survey", rng)
            n = pick(rng, [400, 500, 800, 1000, 1200, 2000])
            ans = p
            marks = p * n / 100
            return b.make(f"{name} received {num(marks)} votes out of {num(n)} votes cast. What percentage of the votes did {name} receive?",
                          pct(p), [pct(p + 5), pct(p - 5), pct(100 - p), pct(p * 1.1)],
                          f"Percentage = {num(marks)}/{num(n)} x 100 = {p}%.", "percent-of", m, "votes", rng)
        if diff == "MEDIUM":
            n = pick(rng, [400, 600, 800, 1000, 1200, 1600, 2000])
            p = pick(rng, [20, 25, 30, 35, 40, 45, 60])
            if m == 0:
                girls = n * p / 100
                ans = n - girls
                return b.make(f"In a school of {num(n)} students, {p}% are girls. How many students are boys?",
                              num(ans), [num(girls), num(n - p), num(ans * 1.1), num(ans * 0.9)],
                              f"Girls = {p}% of {num(n)} = {num(girls)}; boys = {num(n)} - {num(girls)} = {num(ans)}.",
                              "percent-of", m, "school", rng)
            n = pick(rng, [400, 500, 800, 1000, 2000])
            p = pick(rng, [12, 15, 20, 25, 30])
            q = pick(rng, [40, 45, 50, 60, 75])
            base = n * p / 100
            ans = n * q / 100
            return b.make(f"{p}% of a number is {num(base)}. What is {q}% of the same number?",
                          num(ans), [num(base), num(ans + base / 2), num(n - ans), num(ans * 1.2)],
                          f"Number = {num(base)} x 100/{p} = {num(n)}; {q}% of it = {num(ans)}.",
                          "percent-of", m, "number", rng)
            n = pick(rng, [400, 500, 800, 1000, 2000])
            p = pick(rng, [20, 25, 40, 50])
            ans = n * p / 100
            return b.make(f"A candidate received {num(ans)} votes, which was {p}% of the valid votes. Find the total number of valid votes.",
                          num(n), [num(ans), num(n * 0.8), num(n * 1.2), num(ans + n / 4)],
                          f"Valid votes = {num(ans)} x 100/{p} = {num(n)}.", "percent-of", m, "election", rng)
        # HARD
        if m == 0:
            p = pick(rng, [40, 50, 60, 75, 80])
            q = pick(rng, [20, 25, 40, 50, 60])
            c_income = nice_money(rng, 20000, 90000, 1000)
            ans = c_income * q / 100 * p / 100
            return b.make(f"{name}'s income is {p}% of another person's income, whose income is {q}% of a third person's income of Rs {num(c_income)}. Find {name}'s income.",
                          money(ans), [money(c_income * p / 100), money(c_income * q / 100), money(ans * 1.2), money(ans * 0.8)],
                          f"Second income = {q}% of Rs {num(c_income)} = Rs {num(c_income * q / 100)}; {name}'s income = {p}% of that = Rs {num(ans)}.",
                          "percent-of", m, "income-chain", rng)
        if m == 1:
            p = pick(rng, [40, 50, 60, 80])
            q = pick(rng, [10, 20, 25, 50])
            total = pick(rng, [400, 800, 1000, 2000])
            distinction = total * p / 100 * q / 100
            return b.make(f"In an exam, {p}% of the students passed. Of the passed students, {q}% got distinction. If {num(distinction)} students got distinction, find the total number of students.",
                          num(total), [num(distinction * 100 / q), num(total * 0.8), num(total * 1.2), num(total - distinction)],
                          f"Passed = {num(distinction)} x 100/{q} = {num(total * p / 100)}; total = {num(total * p / 100)} x 100/{p} = {num(total)}.",
                          "percent-of", m, "exam-chain", rng)
        p = pick(rng, [120, 125, 150, 160, 200])
        smaller = pick(rng, [200, 400, 500, 800, 1000])
        larger = smaller * p / 100
        total = smaller + larger
        return b.make(f"One number is {p}% of another number. If their sum is {num(total)}, find the larger number.",
                      num(larger), [num(smaller), num(total - larger), num(larger * 1.1), num(larger * 0.9)],
                      f"Let the smaller number be x; larger = {p}x/100. x(1 + {p}/100) = {num(total)}, so larger = {num(larger)}.",
                      "percent-of", m, "numbers", rng)

    def f2(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        item = ITEMS[(c + m) % len(ITEMS)]
        if diff == "EASY":
            p = nice_money(rng, 400, 5000, 100)
            r = pick(rng, [5, 10, 12, 15, 20, 25])
            if m == 0:
                ans = p * (1 + r / 100)
                return b.make(f"The price of {item} is Rs {num(p)}. It increases by {r}%. Find the new price.",
                              money(ans), [money(p + r), money(ans * 0.9), money(ans * 1.1), money(p - r)],
                              f"New price = {num(p)} x (1 + {r}/100) = Rs {num(ans)}.", "change", m, "price", rng)
            if m == 1:
                ans = p
                new = p * (1 + r / 100)
                return b.make(f"A number becomes {num(new)} after a {r}% increase. Find the original number.",
                              num(ans), [num(ans * 1.1), num(ans * 0.9), num(new - r), num(new / (1 + r / 100) * 1.2)],
                              f"Original = {num(new)} x 100/(100 + {r}) = {num(ans)}.", "change", m, "number", rng)
            a = nice_money(rng, 400, 4000, 100)
            r = pick(rng, [10, 20, 25, 50])
            bb = a * (1 + r / 100)
            return b.make(f"The price of {item} changes from Rs {num(a)} to Rs {num(bb)}. Find the percentage increase.",
                          pct(r), [pct(r / 2), pct(r * 2), pct(100 - r), pct(r + 5)],
                          f"Increase = {num(bb - a)}; percentage = {num(bb - a)}/{num(a)} x 100 = {r}%.",
                          "change", m, "price-change", rng)
        if diff == "MEDIUM":
            pop = pick(rng, [10000, 20000, 25000, 40000, 50000])
            r = pick(rng, [5, 8, 10, 12, 15])
            s = pick(rng, [4, 5, 6, 8, 10])
            if m == 0:
                ans = pop * (1 + r / 100) * (1 - s / 100)
                return b.make(f"The population of a town is {num(pop)}. It increases by {r}% in the first year and decreases by {s}% in the second year. Find the final population.",
                              num(ans), [num(pop * (1 + r / 100)), num(pop * (1 - s / 100)), num(ans * 1.05), num(ans * 0.95)],
                              f"Final = {num(pop)} x (1 + {r}/100) x (1 - {s}/100) = {num(ans)}.", "change", m, "population", rng)
            if m == 1:
                ans = nice_money(rng, 10000, 80000, 1000)
                r = pick(rng, [10, 15, 20, 25])
                new = ans * (1 + r / 100)
                return b.make(f"After a {r}% increase, a salary becomes Rs {num(new)}. What was the original salary?",
                              money(ans), [money(new), money(ans * 1.1), money(ans * 0.9), money(new - ans)],
                              f"Original = {num(new)} x 100/(100 + {r}) = Rs {num(ans)}.", "change", m, "salary", rng)
            r = pick(rng, [10, 20, 25, 30, 40])
            ans = r * 100 / (100 + r)
            return b.make(f"The price of {item} is increased by {r}%. By what percent must the new price be reduced to return to the original price?",
                          pct(ans), [pct(r), pct(100 - r), pct(r / 2), pct(ans * 1.2)],
                          f"Required reduction = {r}/(100 + {r}) x 100 = {num(ans)}%.", "change", m, "reduction", rng)
        # HARD
        r = pick(rng, [10, 15, 20, 25, 30])
        s = pick(rng, [5, 10, 15, 20, 25])
        if m == 0:
            ans = ((1 + r / 100) * (1 - s / 100) - 1) * 100
            return b.make(f"A number is increased by {r}% and then decreased by {s}%. Find the net percentage change.",
                          pct(ans), [pct(r - s), pct(-ans), pct(r + s), pct(ans - 2)],
                          f"Net multiplier = (1 + {r}/100)(1 - {s}/100) = {num(1 + ans / 100,)}; net change = {num(ans)}%.",
                          "change", m, "net-change", rng)
        if m == 1:
            base = nice_money(rng, 10000, 90000, 1000)
            final = base * (1 + r / 100) * (1 - s / 100)
            return b.make(f"The price of {item} is increased by {r}% and then decreased by {s}%. If the final price is Rs {num(final)}, find the original price.",
                          money(base), [money(final), money(base * 0.9), money(base * 1.1), money(final + base * 0.1)],
                          f"Original = {num(final)} / [(1 + {r}/100)(1 - {s}/100)] = Rs {num(base)}.",
                          "change", m, "reverse", rng)
        r = pick(rng, [20, 25, 40, 50])
        ans = r * 100 / (100 + r)
        return b.make(f"A's income is {r}% more than B's income. By what percent is B's income less than A's income?",
                      pct(ans), [pct(r), pct(100 - r), pct(ans * 1.1), pct(ans * 0.9)],
                      f"Required percentage = {r}/(100 + {r}) x 100 = {num(ans)}%.", "change", m, "income-compare", rng)

    def f3(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        name = NAMES[(c + m + 1) % len(NAMES)]
        if diff == "EASY":
            bb = nice_money(rng, 1000, 9000, 500)
            r = pick(rng, [10, 20, 25, 30, 40])
            if m == 0:
                ans = bb * (1 + r / 100)
                return b.make(f"{name}'s salary is {r}% more than a colleague's salary of Rs {num(bb)}. Find {name}'s salary.",
                              money(ans), [money(bb), money(ans * 0.9), money(ans * 1.1), money(bb + r)],
                              f"{name}'s salary = {num(bb)} x (1 + {r}/100) = Rs {num(ans)}.", "compare", m, "more", rng)
            if m == 1:
                ans = bb * (1 - r / 100)
                return b.make(f"{name}'s salary is {r}% less than a colleague's salary of Rs {num(bb)}. Find {name}'s salary.",
                              money(ans), [money(bb), money(ans * 0.9), money(ans * 1.1), money(bb - r)],
                              f"{name}'s salary = {num(bb)} x (1 - {r}/100) = Rs {num(ans)}.", "compare", m, "less", rng)
            bb = nice_money(rng, 2000, 8000, 500)
            a = bb * (1 + r / 100)
            return b.make(f"{name} scored {num(a)} marks and a friend scored {num(bb)} marks. By what percent did {name} score more than the friend?",
                          pct(r), [pct(r / 2), pct(r * 2), pct(100 - r), pct(r + 5)],
                          f"Difference = {num(a - bb)}; percentage = {num(a - bb)}/{num(bb)} x 100 = {r}%.",
                          "compare", m, "marks", rng)
        if diff == "MEDIUM":
            c_val = nice_money(rng, 10000, 90000, 1000)
            r = pick(rng, [10, 20, 25, 30])
            s = pick(rng, [10, 15, 20, 25])
            if m == 0:
                ans = c_val * (1 - s / 100) * (1 + r / 100)
                return b.make(f"A is {r}% more than B, and B is {s}% less than C. If C is {num(c_val)}, find A.",
                              num(ans), [num(c_val * (1 + r / 100)), num(c_val * (1 - s / 100)), num(ans * 1.05), num(ans * 0.95)],
                              f"B = {num(c_val)} x (1 - {s}/100) = {num(c_val * (1 - s / 100))}; A = that x (1 + {r}/100) = {num(ans)}.",
                              "compare", m, "chain", rng)
            a = nice_money(rng, 10000, 90000, 1000)
            r = pick(rng, [10, 20, 25, 30])
            ans = a * 100 / (100 + r)
            return b.make(f"{name}'s salary is {r}% more than a colleague's salary. If {name} earns Rs {num(a)}, find the colleague's salary.",
                          money(ans), [money(a), money(ans * 0.9), money(ans * 1.1), money(a - ans)],
                          f"Colleague's salary = {num(a)} x 100/(100 + {r}) = Rs {num(ans)}.", "compare", m, "salary", rng)
            total = pick(rng, [600, 900, 1200, 1500, 1800])
            r = pick(rng, [20, 25, 50, 100])
            girls = total * 100 / (200 + r)
            return b.make(f"In a class, the number of boys is {r}% more than the number of girls. If the total number of students is {num(total)}, find the number of girls.",
                          num(girls), [num(total - girls), num(girls * 0.9), num(girls * 1.1), num(total / 2)],
                          f"Let girls = g; boys = {num(1 + r / 100)}g. Then g(2 + {r}/100) = {num(total)}, so g = {num(girls)}.",
                          "compare", m, "class", rng)
        # HARD
        if m == 0:
            a = nice_money(rng, 10000, 90000, 1000)
            r = pick(rng, [10, 20, 25, 30])
            s = pick(rng, [10, 15, 20, 25])
            ans = a / ((1 + r / 100) * (1 - s / 100))
            return b.make(f"A is {r}% more than B, and B is {s}% less than C. If A is {num(a)}, find C.",
                          num(ans), [num(a), num(ans * 0.9), num(ans * 1.1), num(a * (1 + s / 100))],
                          f"C = {num(a)} / [(1 + {r}/100)(1 - {s}/100)] = {num(ans)}.", "compare", m, "reverse-chain", rng)
        if m == 1:
            r = pick(rng, [20, 25, 50, 100])
            x = pick(rng, [10, 20, 30, 40, 50])
            y = pick(rng, [10, 20, 30, 40, 50])
            girls = (x + y) * 100 / r
            return b.make(f"The number of boys in a class is {r}% more than the number of girls. After {x} boys leave and {y} girls join, the numbers become equal. Find the original number of girls.",
                          num(girls), [num(girls + x), num(girls - y), num(girls * 1.1), num(girls * 0.9)],
                          f"Boys = {num(1 + r / 100)}g. Equality gives {num(r / 100)}g = {x + y}, so g = {num(girls)}.",
                          "compare", m, "class-shift", rng)
        a = nice_money(rng, 20000, 90000, 1000)
        r = pick(rng, [10, 20, 25])
        s = pick(rng, [10, 20, 25])
        ans = a / ((1 + r / 100) * (1 + s / 100))
        return b.make(f"A's income is {r}% more than B's income, and B's income is {s}% more than C's income. If A's income is Rs {num(a)}, find C's income.",
                      money(ans), [money(a), money(ans * 0.9), money(ans * 1.1), money(a / (1 + r / 100))],
                      f"C = {num(a)} / [(1 + {r}/100)(1 + {s}/100)] = Rs {num(ans)}.", "compare", m, "income-chain", rng)

    def f4(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        r = pick(rng, [10, 15, 20, 25, 30])
        s = pick(rng, [5, 10, 15, 20, 25])
        if diff == "EASY":
            if m == 0:
                ans = ((1 + r / 100) * (1 + s / 100) - 1) * 100
                return b.make(f"A number is increased by {r}% and then by {s}%. Find the net increase percentage.",
                              pct(ans), [pct(r + s), pct(ans - 1), pct(ans + 1), pct(r * s / 100)],
                              f"Net multiplier = (1 + {r}/100)(1 + {s}/100); net increase = {num(ans)}%.", "successive", m, "increase", rng)
            if m == 1:
                ans = 100 - (1 - r / 100) * (1 - s / 100) * 100
                return b.make(f"A price is decreased by {r}% and then by {s}%. Find the net decrease percentage.",
                              pct(ans), [pct(r + s), pct(ans - 1), pct(ans + 1), pct(r * s / 100)],
                              f"Net multiplier = (1 - {r}/100)(1 - {s}/100); net decrease = {num(ans)}%.", "successive", m, "decrease", rng)
            ans = -(r * r / 100)
            return b.make(f"A quantity is increased by {r}% and then decreased by {r}%. Find the net percentage change.",
                          pct(ans), [pct(0), pct(-r), pct(r), pct(-ans / 2)],
                          f"Net multiplier = (1 + {r}/100)(1 - {r}/100) = 1 - ({r}/100)^2; net change = {num(ans)}%.",
                          "successive", m, "same-rate", rng)
        if diff == "MEDIUM":
            n = pick(rng, [1000, 2000, 4000, 5000, 8000])
            if m == 0:
                ans = n * (1 + r / 100) * (1 - s / 100)
                return b.make(f"A number is increased by {r}%, then decreased by {s}%. If the original number is {num(n)}, find the final number.",
                              num(ans), [num(n * (1 + r / 100)), num(n * (1 - s / 100)), num(ans * 1.05), num(ans * 0.95)],
                              f"Final = {num(n)} x (1 + {r}/100) x (1 - {s}/100) = {num(ans)}.", "successive", m, "final", rng)
            if m == 1:
                base = pick(rng, [1000, 2000, 4000, 5000, 8000])
                final = base * (1 + r / 100) * (1 + s / 100)
                return b.make(f"The final value after two successive increases of {r}% and {s}% is {num(final)}. Find the original value.",
                              num(base), [num(final), num(base * 0.9), num(base * 1.1), num(final / (1 + r / 100))],
                              f"Original = {num(final)} / [(1 + {r}/100)(1 + {s}/100)] = {num(base)}.", "successive", m, "reverse", rng)
            ans = ((1 + r / 100) * (1 + s / 100) - 1) * 100
            return b.make(f"Two successive increases of {r}% and {s}% are equivalent to a single increase of what percentage?",
                          pct(ans), [pct(r + s), pct(ans - 1), pct(ans + 1), pct(r * s / 100)],
                          f"Equivalent increase = [(1 + {r}/100)(1 + {s}/100) - 1] x 100 = {num(ans)}%.", "successive", m, "equivalent", rng)
        # HARD
        t = pick(rng, [5, 10, 15, 20])
        if m == 0:
            ans = ((1 + r / 100) * (1 - s / 100) * (1 + t / 100) - 1) * 100
            return b.make(f"A number is increased by {r}%, then decreased by {s}%, and then increased by {t}%. Find the net percentage change.",
                          pct(ans), [pct(r - s + t), pct(ans - 1), pct(ans + 1), pct(-ans)],
                          f"Net multiplier = (1 + {r}/100)(1 - {s}/100)(1 + {t}/100); net change = {num(ans)}%.", "successive", m, "triple", rng)
        if m == 1:
            base = pick(rng, [10000, 20000, 40000, 80000])
            final = base * (1 + r / 100) * (1 - s / 100)
            return b.make(f"After a {r}% increase followed by a {s}% decrease, the final value is {num(final)}. Find the original value.",
                          num(base), [num(final), num(base * 0.9), num(base * 1.1), num(final / (1 + r / 100))],
                          f"Original = {num(final)} / [(1 + {r}/100)(1 - {s}/100)] = {num(base)}.", "successive", m, "reverse-two", rng)
        # choose r,s then derive d; ask s given d
        rr = pick(rng, [20, 25, 30, 40])
        ss = pick(rng, [5, 10, 15, 20])
        d = ((1 + rr / 100) * (1 - ss / 100) - 1) * 100
        ans = ss
        return b.make(f"A number is increased by {rr}% and then decreased by x%. If the net increase is {num(d)}%, find x.",
                      pct(ans), [pct(ans + 5), pct(ans - 5), pct(rr - ans), pct(ans * 2)],
                      f"(1 + {rr}/100)(1 - x/100) = 1 + {num(d)}/100, so x = {num(ans)}%.", "successive", m, "unknown", rng)

    def f5(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        if diff == "EASY":
            total = pick(rng, [1000, 2000, 4000, 5000, 8000, 10000])
            p = pick(rng, [40, 45, 50, 55, 60])
            if m == 0:
                ans = total * p / 100
                return b.make(f"In an election, {p}% of the voters voted for Candidate A. If {num(total)} votes were cast, how many voted for A?",
                              num(ans), [num(total - ans), num(ans * 1.1), num(ans * 0.9), num(total / 2)],
                              f"Votes for A = {p}% of {num(total)} = {num(ans)}.", "election", m, "votes", rng)
            a = pick(rng, [1200, 1800, 2400, 3000])
            bb = total - a
            ans = a / total * 100
            return b.make(f"Candidate A received {num(a)} votes and Candidate B received {num(bb)} votes. What percentage of the total votes did A receive?",
                          pct(ans), [pct(bb / total * 100), pct(ans + 5), pct(ans - 5), pct(50)],
                          f"Total = {num(total)}; A's share = {num(a)}/{num(total)} x 100 = {num(ans)}%.", "election", m, "share", rng)
            p = pick(rng, [55, 60, 65, 70])
            margin = pick(rng, [1000, 2000, 4000, 5000])
            ans = margin * 100 / (2 * p - 100)
            return b.make(f"In a two-candidate election, the winner got {p}% of the votes and won by {num(margin)} votes. Find the total number of votes.",
                          num(ans), [num(margin * 100 / p), num(ans * 0.9), num(ans * 1.1), num(ans - margin)],
                          f"Margin = ({p} - {100 - p})% of total = {2 * p - 100}%. Total = {num(margin)} x 100/{2 * p - 100} = {num(ans)}.",
                          "election", m, "margin", rng)
        if diff == "MEDIUM":
            total = pick(rng, [10000, 20000, 40000, 50000, 80000])
            x = pick(rng, [10, 15, 20, 25])
            y = pick(rng, [5, 10, 15, 20])
            if m == 0:
                ans = total * (1 - x / 100) * (1 - y / 100)
                return b.make(f"In an election, {x}% of the voters did not vote and {y}% of the votes cast were invalid. If {num(total)} people were eligible to vote, find the number of valid votes.",
                              num(ans), [num(total * (1 - x / 100)), num(total * (1 - y / 100)), num(ans * 1.1), num(ans * 0.9)],
                              f"Votes cast = {num(total * (1 - x / 100))}; valid = that x (1 - {y}/100) = {num(ans)}.", "election", m, "valid", rng)
            p = pick(rng, [55, 60, 65, 70])
            margin = pick(rng, [2000, 4000, 5000, 10000])
            ans = margin * 100 / (2 * p - 100)
            return b.make(f"The winner received {p}% of the valid votes and won by {num(margin)} votes. Find the total number of valid votes.",
                          num(ans), [num(margin * 100 / p), num(ans * 0.9), num(ans * 1.1), num(ans - margin)],
                          f"Margin = {2 * p - 100}% of valid votes; valid votes = {num(margin)} x 100/{2 * p - 100} = {num(ans)}.",
                          "election", m, "valid-margin", rng)
            total = pick(rng, [10000, 20000, 40000, 50000])
            p = pick(rng, [40, 45, 50])
            q = pick(rng, [30, 35, 40])
            r = 100 - p - q
            ans = total * (p - q) / 100
            return b.make(f"Candidate A got {p}% and Candidate B got {q}% of the total votes; the remaining {r}% were invalid. If {num(total)} votes were polled, find A's victory margin over B.",
                          num(ans), [num(total * p / 100), num(total * q / 100), num(ans * 1.1), num(ans * 0.9)],
                          f"Margin = ({p} - {q})% of {num(total)} = {num(ans)} votes.", "election", m, "three-share", rng)
        # HARD
        x = pick(rng, [10, 15, 20, 25])
        y = pick(rng, [5, 10, 15, 20])
        p = pick(rng, [55, 60, 65, 70])
        margin = pick(rng, [2000, 4000, 5000, 10000])
        valid = margin * 100 / (2 * p - 100)
        total = valid / ((1 - x / 100) * (1 - y / 100))
        if m == 0:
            return b.make(f"In an election, {x}% of the voters did not vote and {y}% of the votes cast were invalid. The winner received {p}% of the valid votes and won by {num(margin)} votes. Find the total number of eligible voters.",
                          num(total), [num(valid), num(total * 0.9), num(total * 1.1), num(valid * (1 - x / 100))],
                          f"Valid votes = {num(margin)} x 100/{2 * p - 100} = {num(valid)}; eligible voters = {num(valid)} / [(1 - {x}/100)(1 - {y}/100)] = {num(total)}.",
                          "election", m, "eligible", rng)
        if m == 1:
            return b.make(f"The winner got {p}% of the valid votes and won by {num(margin)} votes. If {x}% of the total voters did not vote and {y}% of the votes cast were invalid, find the total number of voters.",
                          num(total), [num(valid), num(total * 0.9), num(total * 1.1), num(valid * (1 - x / 100))],
                          f"Valid votes = {num(valid)}; total voters = {num(valid)} / [(1 - {x}/100)(1 - {y}/100)] = {num(total)}.",
                          "election", m, "total-voters", rng)
        total = pick(rng, [10000, 20000, 40000, 50000])
        p = pick(rng, [40, 45, 50])
        q = pick(rng, [30, 35, 40])
        margin = total * (p - q) / 100
        return b.make(f"Three candidates A, B and C received {p}%, {q}% and the remaining votes respectively. If A won by {num(margin)} votes over B, find the total number of votes.",
                      num(total), [num(margin * 100 / p), num(total * 0.9), num(total * 1.1), num(margin * 100 / (p - q) * 1.2)],
                      f"Margin = ({p} - {q})% of total = {num(margin)}; total = {num(margin)} x 100/{p - q} = {num(total)}.",
                      "election", m, "three-candidates", rng)

    def f6(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        if diff == "EASY":
            total = pick(rng, [200, 400, 500, 600, 800, 1000])
            p = pick(rng, [40, 50, 60, 70, 75, 80])
            if m == 0:
                ans = total * p / 100
                return b.make(f"A student scored {p}% of the total marks. If the total marks are {num(total)}, how many marks did the student score?",
                              num(ans), [num(total - ans), num(ans + p), num(ans * 1.1), num(ans * 0.9)],
                              f"Marks = {p}% of {num(total)} = {num(ans)}.", "exam", m, "score", rng)
            mks = total * p / 100
            return b.make(f"A student scored {num(mks)} marks out of {num(total)}. What percentage of the total marks did the student score?",
                          pct(p), [pct(p + 5), pct(p - 5), pct(100 - p), pct(p * 1.2)],
                          f"Percentage = {num(mks)}/{num(total)} x 100 = {p}%.", "exam", m, "percent", rng)
        if diff == "MEDIUM":
            total = pick(rng, [400, 500, 600, 800, 1000])
            p = pick(rng, [35, 40, 45, 50, 60])
            if m == 0:
                scored = total * (p - 10) / 100
                fail = total * p / 100 - scored
                return b.make(f"A student needs {p}% marks to pass. The student scored {num(scored)} marks and failed by {num(fail)} marks. Find the total marks.",
                              num(total), [num(scored + fail), num(total * 0.9), num(total * 1.1), num(scored)],
                              f"Pass marks = {num(scored + fail)}; total = {num(scored + fail)} x 100/{p} = {num(total)}.", "exam", m, "pass", rng)
            p1 = pick(rng, [40, 50, 60])
            p2 = p1 + pick(rng, [10, 15, 20])
            t = pick(rng, [500, 1000, 2000])
            m1 = t * p1 / 100
            m2 = t * p2 / 100
            return b.make(f"One student scored {p1}% and got {num(m1)} marks. Another student scored {p2}% and got {num(m2)} marks. Find the total marks.",
                          num(t), [num(m2 - m1), num(t * 0.9), num(t * 1.1), num(m2 + m1)],
                          f"Difference in percentage = {p2 - p1}%; difference in marks = {num(m2 - m1)}; total = {num(m2 - m1)} x 100/{p2 - p1} = {num(t)}.",
                          "exam", m, "difference", rng)
            p = pick(rng, [50, 60, 70])
            q = pick(rng, [40, 50, 60])
            r = pick(rng, [20, 25, 30])
            ans = 100 - p - q + r
            return b.make(f"In an exam, {p}% passed Maths, {q}% passed English and {r}% passed both. What percentage of students failed both subjects?",
                          pct(ans), [pct(100 - p - q), pct(ans + 5), pct(ans - 5), pct(p + q - r)],
                          f"Passed at least one = {p} + {q} - {r} = {p + q - r}%; failed both = {num(ans)}%.", "exam", m, "sets", rng)
        # HARD
        if m == 0:
            t = pick(rng, [500, 1000, 2000])
            p = pick(rng, [50, 60, 70])
            r = pick(rng, [10, 20])
            q = p + 10
            m1 = t * p / 100
            m2 = t * (1 + r / 100) * q / 100
            diff = m2 - m1
            return b.make(f"A student scored {p}% in the first exam. In the second exam, the total marks increased by {r}% and the student scored {q}%. If the student's marks increased by {num(diff)}, find the total marks of the first exam.",
                          num(t), [num(m1), num(t * (1 + r / 100)), num(t * 0.9), num(t * 1.1)],
                          f"First marks = {p}t/100; second marks = {q}(1 + {r}/100)t/100; difference = {num(diff)} gives t = {num(t)}.",
                          "exam", m, "two-exams", rng)
        if m == 1:
            t = pick(rng, [500, 1000, 2000])
            p = pick(rng, [40, 50, 60])
            pass_marks = t * p / 100
            m1 = pass_marks - pick(rng, [10, 20, 30])
            m2 = pass_marks + pick(rng, [10, 20, 30])
            return b.make(f"Pass marks are {p}%. One student scored {num(m1)} marks and failed by {num(pass_marks - m1)} marks; another scored {num(m2)} marks and passed by {num(m2 - pass_marks)} marks. Find the total marks.",
                          num(t), [num(pass_marks), num(t * 0.9), num(t * 1.1), num(m2 - m1)],
                          f"Pass marks = {num(pass_marks)} = {p}% of total; total = {num(pass_marks)} x 100/{p} = {num(t)}.",
                          "exam", m, "pass-two", rng)
        total = pick(rng, [400, 500, 800, 1000, 2000])
        p = pick(rng, [40, 50, 60, 80])
        q = pick(rng, [10, 20, 25, 50])
        distinction = total * p / 100 * q / 100
        return b.make(f"In a test, {p}% of the students passed. Of the passed students, {q}% got distinction. If {num(distinction)} students got distinction, find the total number of students.",
                      num(total), [num(distinction * 100 / q), num(total * 0.9), num(total * 1.1), num(total - distinction)],
                      f"Passed = {num(distinction)} x 100/{q} = {num(total * p / 100)}; total = that x 100/{p} = {num(total)}.",
                      "exam", m, "distinction", rng)

    def f7(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        product = PRODUCTS[(c + m) % len(PRODUCTS)]
        if diff == "EASY":
            price = pick(rng, [20, 25, 30, 40, 50, 60, 80, 100])
            qty = pick(rng, [4, 5, 6, 8, 10, 12, 15, 20])
            if m == 0:
                ans = price * qty
                return b.make(f"The price of {product} is Rs {num(price)} per kg. A family buys {qty} kg. What is the total expenditure?",
                              money(ans), [money(price + qty), money(ans * 1.1), money(ans * 0.9), money(price * (qty + 2))],
                              f"Expenditure = {num(price)} x {qty} = Rs {num(ans)}.", "price-consumption", m, "expenditure", rng)
            r = pick(rng, [10, 20, 25, 50])
            return b.make(f"The price of {product} increases by {r}%. If the family buys the same quantity, by what percent does its expenditure increase?",
                          pct(r), [pct(r / 2), pct(r * 2), pct(100 - r), pct(r + 5)],
                          f"Expenditure is price x quantity; with quantity fixed, expenditure rises by the same {r}%.",
                          "price-consumption", m, "same-quantity", rng)
            e = pick(rng, [400, 600, 800, 1000, 1200])
            p = pick(rng, [20, 25, 40, 50, 60])
            ans = e / p
            return b.make(f"A family spends Rs {num(e)} on {product} at Rs {num(p)} per kg. How many kilograms does it buy?",
                          num(ans) + " kg", [num(ans * 1.2) + " kg", num(ans * 0.8) + " kg", num(p) + " kg", num(e / (p + 10)) + " kg"],
                          f"Quantity = {num(e)}/{num(p)} = {num(ans)} kg.", "price-consumption", m, "quantity", rng)
        if diff == "MEDIUM":
            r = pick(rng, [10, 20, 25, 50])
            if m == 0:
                ans = r * 100 / (100 + r)
                return b.make(f"The price of {product} increases by {r}%. By what percent should a family reduce its consumption so that its expenditure remains unchanged?",
                              pct(ans), [pct(r), pct(100 - r), pct(ans / 2), pct(ans * 1.2)],
                              f"Required reduction = {r}/(100 + {r}) x 100 = {num(ans)}%.", "price-consumption", m, "reduce", rng)
            e = pick(rng, [360, 600, 720, 900, 1200, 1800])
            r = pick(rng, [10, 20, 25, 40])
            q = pick(rng, [1, 2, 3, 4, 5, 6, 8])
            old = e * r / (q * (100 - r))
            return b.make(f"A {r}% decrease in the price of {product} allows a family to buy {q} kg more for Rs {num(e)}. Find the original price per kg.",
                          money(old), [money(old * 0.9), money(old * 1.1), money(old * 1.25), money(e / q)],
                          f"Original price = {num(e)} x {r} / [{q} x (100 - {r})] = Rs {num(old)}.", "price-consumption", m, "original-price", rng)
            s = pick(rng, [10, 20, 25, 30])
            ans = ((1 + r / 100) * (1 - s / 100) - 1) * 100
            return b.make(f"The price of {product} increases by {r}% and a family reduces consumption by {s}%. Find the net percentage change in expenditure.",
                          pct(ans), [pct(r - s), pct(-ans), pct(r + s), pct(ans - 2)],
                          f"New expenditure multiplier = (1 + {r}/100)(1 - {s}/100); net change = {num(ans)}%.",
                          "price-consumption", m, "net", rng)
        # HARD
        if m == 0:
            r = pick(rng, [20, 25, 30, 40])
            s = pick(rng, [5, 10, 15, 20])
            ans = (1 - (1 + s / 100) / (1 + r / 100)) * 100
            return b.make(f"The price of {product} increases by {r}%. A family wants to increase its expenditure by only {s}%. By what percent should it reduce consumption?",
                          pct(ans), [pct(r - s), pct(r), pct(ans + 5), pct(100 - ans)],
                          f"Required consumption factor = (1 + {s}/100)/(1 + {r}/100); reduction = {num(ans)}%.",
                          "price-consumption", m, "target", rng)
        e = pick(rng, [272, 360, 480, 600, 900, 1200])
        r = pick(rng, [10, 15, 20, 25])
        q = pick(rng, [1, 2, 3, 4, 5])
        new = e * r / (100 * q)
        return b.make(f"A {r}% decrease in the price of {product} enables a family to buy {q} kg more for Rs {num(e)}. Find the new price per kg.",
                      money(new), [money(new * 0.9), money(new * 1.1), money(e / q), money(new + r)],
                      f"New price = {num(e)} x {r} / (100 x {q}) = Rs {num(new)}.", "price-consumption", m, "new-price", rng)

    def f8(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        if diff == "EASY":
            pop = pick(rng, [10000, 20000, 40000, 50000, 80000])
            r = pick(rng, [5, 8, 10, 12, 15])
            if m == 0:
                ans = pop * (1 + r / 100)
                return b.make(f"The population of a town is {num(pop)}. It grows by {r}% in a year. Find the population after one year.",
                              num(ans), [num(pop + r), num(ans * 0.9), num(ans * 1.1), num(pop * r / 100)],
                              f"New population = {num(pop)} x (1 + {r}/100) = {num(ans)}.", "income-savings", m, "population", rng)
            income = nice_money(rng, 20000, 90000, 1000)
            s = pick(rng, [10, 15, 20, 25, 30])
            if m == 1:
                ans = income * s / 100
                return b.make(f"A person earns Rs {num(income)} per month and saves {s}% of it. How much does the person save per month?",
                              money(ans), [money(income - ans), money(ans * 1.1), money(ans * 0.9), money(income * s / 50)],
                              f"Savings = {s}% of Rs {num(income)} = Rs {num(ans)}.", "income-savings", m, "savings", rng)
            p = pick(rng, [40, 50, 60, 70, 75])
            ans = income * p / 100
            return b.make(f"A person spends {p}% of a monthly income of Rs {num(income)}. How much does the person spend?",
                          money(ans), [money(income - ans), money(ans * 1.1), money(ans * 0.9), money(income * (100 - p) / 100)],
                          f"Expenditure = {p}% of Rs {num(income)} = Rs {num(ans)}.", "income-savings", m, "spending", rng)
        if diff == "MEDIUM":
            income = nice_money(rng, 20000, 100000, 1000)
            p = pick(rng, [20, 25, 30, 40])
            q = pick(rng, [10, 20, 25, 30])
            if m == 0:
                savings = income * (1 - p / 100) * (1 - q / 100)
                return b.make(f"A person spends {p}% of income on rent and {q}% of the remaining on food. If the person saves Rs {num(savings)} after these two expenses, find the monthly income.",
                              money(income), [money(income * 0.9), money(income * 1.1), money(savings), money(income - savings)],
                              f"Savings factor = (1 - {p}/100)(1 - {q}/100); income = {num(savings)} / that = Rs {num(income)}.",
                              "income-savings", m, "rent-food", rng)
            pop = pick(rng, [10000, 20000, 40000, 50000])
            r = pick(rng, [5, 8, 10, 12])
            s = pick(rng, [4, 5, 6, 10])
            final = pop * (1 + r / 100) * (1 + s / 100)
            if m == 1:
                return b.make(f"The population of a town increases by {r}% in the first year and by {s}% in the second year. If the final population is {num(final)}, find the original population.",
                              num(pop), [num(final), num(pop * 0.9), num(pop * 1.1), num(final / (1 + r / 100))],
                              f"Original = {num(final)} / [(1 + {r}/100)(1 + {s}/100)] = {num(pop)}.", "income-savings", m, "population-reverse", rng)
            # income/expenditure/savings algebra
            old_income = nice_money(rng, 30000, 90000, 1000)
            old_savings = old_income * 0.2
            old_exp = old_income - old_savings
            r = pick(rng, [10, 20, 25])
            s = pick(rng, [5, 10, 15, 20])
            new_income = old_income * (1 + r / 100)
            new_exp = old_exp * (1 + s / 100)
            new_savings = new_income - new_exp
            return b.make(f"A person's income increases by {r}% and expenditure increases by {s}%. If the person's savings were Rs {num(old_savings)} and become Rs {num(new_savings)}, find the original income.",
                          money(old_income), [money(new_income), money(old_savings), money(old_income * 0.9), money(old_income * 1.1)],
                          f"Old savings = 20% of income; set up income - expenditure = savings and solve: income = Rs {num(old_income)}.",
                          "income-savings", m, "income-expenditure", rng)
        # HARD
        income = nice_money(rng, 40000, 120000, 1000)
        p = pick(rng, [20, 25, 30])
        q = pick(rng, [10, 20, 25])
        r = pick(rng, [10, 15, 20])
        if m == 0:
            savings = income * (1 - p / 100) * (1 - q / 100) * (1 - r / 100)
            return b.make(f"A person spends {p}% of income on rent, {q}% of the remaining on food, and {r}% of the remaining on transport. If the person saves Rs {num(savings)}, find the monthly income.",
                          money(income), [money(savings), money(income * 0.9), money(income * 1.1), money(income - savings)],
                          f"Savings factor = (1 - {p}/100)(1 - {q}/100)(1 - {r}/100); income = {num(savings)} / factor = Rs {num(income)}.",
                          "income-savings", m, "three-expenses", rng)
        pop = pick(rng, [10000, 20000, 40000, 80000])
        p1 = pick(rng, [5, 8, 10, 12])
        p2 = pick(rng, [4, 5, 6, 8])
        p3 = pick(rng, [5, 6, 10, 12])
        final = pop * (1 + p1 / 100) * (1 - p2 / 100) * (1 + p3 / 100)
        if m == 1:
            return b.make(f"The population of a town increases by {p1}% in the first year, decreases by {p2}% in the second year, and increases by {p3}% in the third year. If the final population is {num(final)}, find the original population.",
                          num(pop), [num(final), num(pop * 0.9), num(pop * 1.1), num(final / (1 + p1 / 100))],
                          f"Original = {num(final)} / [(1 + {p1}/100)(1 - {p2}/100)(1 + {p3}/100)] = {num(pop)}.",
                          "income-savings", m, "three-year", rng)
        savings_pct = (1 - p / 100) * (1 - q / 100) * 100
        return b.make(f"A person spends {p}% of income on rent and {q}% of the remaining on food. What percentage of the original income is saved?",
                      pct(savings_pct), [pct(p + q), pct(100 - p - q), pct(savings_pct + 5), pct(100 - savings_pct)],
                      f"Savings factor = (1 - {p}/100)(1 - {q}/100); savings = {num(savings_pct)}% of income.",
                      "income-savings", m, "savings-percent", rng)

    return [f1, f2, f3, f4, f5, f6, f7, f8]
