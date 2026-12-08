"""Additional multi-step scenarios for the PDF completion batch.

The original recipe modules cover the standard one-step patterns.  These
scenarios deliberately vary the unknown and the business story so that the
batch does not become a set of number-swapped duplicates.  Every answer is
computed from the base case and every distractor is derived from a common
mistake.
"""

from __future__ import annotations

import random

from arithmetic_completion_percentage import Builder, ITEMS, NAMES, money, num, pct, pick


def _scenario(seed: str, count: int) -> int:
    # stable across runs and independent of Python's hash randomisation
    return sum(ord(ch) for ch in seed) % count


def rate_change(rate: int) -> str:
    return f"increased by {rate}%" if rate >= 0 else f"decreased by {abs(rate)}%"


def rate_factor(rate: int) -> str:
    return f"(1 + {rate}/100)" if rate >= 0 else f"(1 - {abs(rate)}/100)"


def profit_loss_scenarios():
    def f1(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Two items, total cost and an overall profit/loss."""
        cases = [
            (6000, 4000, 25, 10, "a laptop", "a printer"),
            (8000, 2000, 30, 15, "a refrigerator", "a table fan"),
            (5000, 5000, 20, 5, "a washing machine", "a microwave oven"),
            (9000, 3000, 15, 20, "a camera", "a wristwatch"),
            (12000, 8000, 25, 10, "a television", "a music system"),
            (7000, 3000, 40, 15, "a sofa", "a chair"),
            (10000, 5000, 20, 25, "a generator", "a water pump"),
            (4000, 6000, 30, 5, "a sewing machine", "a mixer grinder"),
        ]
        c1, c2, p, q, item1, item2 = cases[c % len(cases)]
        total = c1 + c2
        profit = c1 * p / 100 - c2 * q / 100
        variant = (c + m) % 5
        if variant == 0:
            ans = c1
            return b.make(
                f"A trader buys {item1} and {item2} for a total of Rs {num(total)}. "
                f"He sells {item1} at a {p}% profit and {item2} at a {q}% loss, "
                f"making an overall profit of Rs {num(profit)}. Find the cost price of {item1}.",
                money(ans),
                [money(c2), money(ans + 1000), money(ans - 500), money(total)],
                f"Let the cost of {item1} be x. Then {p}% of x - {q}% of ({num(total)} - x) = {num(profit)}. "
                f"Solving gives x = Rs {num(ans)}.",
                "two-item-total", m, "profit", rng)
        if variant == 1:
            ans = c2
            return b.make(
                f"A trader buys {item1} and {item2} for a total of Rs {num(total)}. "
                f"He sells {item1} at a {p}% profit and {item2} at a {q}% loss, "
                f"making an overall profit of Rs {num(profit)}. Find the cost price of {item2}.",
                money(ans),
                [money(c1), money(ans + 800), money(ans - 400), money(total)],
                f"The cost of {item1} is Rs {num(c1)}, so the cost of {item2} is "
                f"Rs {num(total)} - Rs {num(c1)} = Rs {num(ans)}.",
                "two-item-total", m, "profit", rng)
        if variant == 2:
            ans = profit / total * 100
            return b.make(
                f"A trader buys {item1} for Rs {num(c1)} and {item2} for Rs {num(c2)}. "
                f"He sells {item1} at a {p}% profit and {item2} at a {q}% loss. "
                f"Find his overall profit percentage.",
                pct(ans),
                [pct(p - q), pct((p + q) / 2), pct(ans + 2), pct(ans - 2)],
                f"Profit on {item1} = Rs {num(c1 * p / 100)}; loss on {item2} = "
                f"Rs {num(c2 * q / 100)}; net profit = Rs {num(profit)}. "
                f"Overall percentage = {num(profit)}/{num(total)} x 100 = {num(ans)}%.",
                "two-item-total", m, "percent", rng)
        if variant == 3:
            ans = (profit + c2 * q / 100) * 100 / c1
            return b.make(
                f"A trader buys {item1} for Rs {num(c1)} and {item2} for Rs {num(c2)}. "
                f"He sells {item2} at a {q}% loss and still makes an overall profit of Rs {num(profit)}. "
                f"Find the profit percentage on {item1}.",
                pct(ans),
                [pct(ans + 5), pct(ans - 5), pct(q), pct(profit / total * 100)],
                f"Loss on {item2} = Rs {num(c2 * q / 100)}. Required profit on {item1} = "
                f"Rs {num(profit)} + Rs {num(c2 * q / 100)} = Rs {num(c1 * ans / 100)}. "
                f"Profit percentage = {num(ans)}%.",
                "two-item-total", m, "profit", rng)
        profit1 = c1 * p / 100
        if profit1 >= c2:
            return None
        # Choose a feasible overall loss that the second item can actually cover.
        loss_target = int(round((c2 - profit1) * 0.6))
        ans = (profit1 + loss_target) * 100 / c2
        return b.make(
            f"A trader buys {item1} for Rs {num(c1)} and {item2} for Rs {num(c2)}. "
            f"He sells {item1} at a {p}% profit. At what loss percentage on {item2} "
            f"would he incur an overall loss of Rs {num(loss_target)}?",
            pct(ans),
            [pct(ans + 5), pct(ans - 5), pct(q), pct(profit1 / c2 * 100)],
            f"Profit on {item1} = Rs {num(profit1)}. To end with a loss of "
            f"Rs {num(loss_target)}, the loss on {item2} must be Rs {num(profit1 + loss_target)}. "
            f"Loss percentage = {num(profit1 + loss_target)}/{num(c2)} x 100 = {num(ans)}%.",
            "two-item-total", m, "loss", rng)

    def f2(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Two articles sold for the same price at different rates."""
        cases = [
            (1200, 25, 10, "a table", "a chair"),
            (1500, 20, 15, "a fan", "a cooler"),
            (2000, 30, 10, "a watch", "a bracelet"),
            (2400, 10, 20, "a bag", "a wallet"),
            (3000, 25, 5, "a keyboard", "a mouse"),
            (3600, 15, 25, "a printer", "a scanner"),
            (4500, 20, 10, "a sofa", "a stool"),
            (5000, 10, 15, "a camera", "a lens"),
        ]
        sp, p, q, item1, item2 = cases[c % len(cases)]
        cp1 = sp / (1 + p / 100)
        cp2 = sp / (1 - q / 100)
        net = 2 * sp - cp1 - cp2
        variant = (c + m) % 5
        if variant == 0:
            ans = abs(net)
            label = "profit" if net >= 0 else "loss"
            return b.make(
                f"A trader sells {item1} and {item2} for Rs {num(sp)} each. "
                f"He gains {p}% on {item1} and loses {q}% on {item2}. "
                f"Find his net {label}.",
                money(ans),
                [money(abs(cp2 - cp1)), money(sp * q / 100), money(ans * 0.5), money(ans * 1.5)],
                f"Cost of {item1} = Rs {num(cp1)}; cost of {item2} = Rs {num(cp2)}. "
                f"Total cost = Rs {num(cp1 + cp2)}; total selling price = Rs {num(2 * sp)}. "
                f"Net {label} = Rs {num(ans)}.",
                "same-sp-unequal", m, "amount", rng)
        if variant == 1:
            ans = net / (cp1 + cp2) * 100
            return b.make(
                f"Two articles are sold for Rs {num(sp)} each. One gives a profit of {p}% "
                f"and the other a loss of {q}%. Find the overall profit or loss percentage.",
                pct(abs(ans)),
                [pct(abs(ans) + 2), pct(abs(ans) - 2), pct(p - q), pct((p + q) / 2)],
                f"Costs are Rs {num(cp1)} and Rs {num(cp2)}. Total cost = Rs {num(cp1 + cp2)}; "
                f"total selling price = Rs {num(2 * sp)}. Net result = {num(abs(ans))}% "
                f"{'profit' if ans >= 0 else 'loss'}.",
                "same-sp-unequal", m, "percent", rng)
        if variant == 2:
            ans = cp1
            return b.make(
                f"An article sold for Rs {num(sp)} gives a profit of {p}%. Another article sold "
                f"for the same price gives a loss of {q}%. Find the cost price of the first article.",
                money(ans),
                [money(cp1 * 1.1), money(cp1 * 0.9), money(sp), money(cp2)],
                f"Cost of the first article = {num(sp)} x 100/(100 + {p}) = Rs {num(ans)}.",
                "same-sp-unequal", m, "cost", rng)
        if variant == 3:
            ans = cp2
            return b.make(
                f"An article sold for Rs {num(sp)} gives a profit of {p}%. Another article sold "
                f"for the same price gives a loss of {q}%. Find the cost price of the second article.",
                money(ans),
                [money(cp2 * 0.9), money(cp2 * 1.1), money(sp), money(cp1)],
                f"Cost of the second article = {num(sp)} x 100/(100 - {q}) = Rs {num(ans)}.",
                "same-sp-unequal", m, "cost", rng)
        ans = abs(cp2 - cp1)
        return b.make(
            f"Two articles are sold for Rs {num(sp)} each. The first gives a profit of {p}% and "
            f"the second gives a loss of {q}%. Find the difference between their cost prices.",
            money(ans),
            [money(ans * 1.1), money(ans * 0.9), money(sp * (p + q) / 100), money(cp1 + cp2)],
            f"Costs are Rs {num(cp1)} and Rs {num(cp2)}; difference = Rs {num(ans)}.",
            "same-sp-unequal", m, "difference", rng)

    def f3(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Markup, discount and a fixed coupon."""
        cases = [
            (2000, 40, 15, 100, "a school bag"),
            (2500, 60, 20, 150, "a trolley bag"),
            (4000, 25, 10, 200, "a smart watch"),
            (5000, 50, 25, 250, "a dining table"),
            (6000, 30, 15, 300, "a refrigerator"),
            (8000, 40, 20, 200, "a washing machine"),
            (10000, 60, 10, 500, "a television"),
            (12000, 25, 5, 300, "a camera"),
        ]
        cp, mark, disc, coupon, item = cases[c % len(cases)]
        sp = cp * (1 + mark / 100) * (1 - disc / 100) - coupon
        profit = sp - cp
        variant = (c + m) % 5
        if variant == 0:
            return b.make(
                f"A shopkeeper marks {item} {mark}% above its cost of Rs {num(cp)}. "
                f"He gives a {disc}% discount and a coupon of Rs {num(coupon)}. Find his profit.",
                money(profit),
                [money(sp), money(profit * 1.2), money(profit * 0.8), money(cp * mark / 100)],
                f"Marked price = Rs {num(cp * (1 + mark / 100))}; after discount and coupon, "
                f"selling price = Rs {num(sp)}; profit = Rs {num(profit)}.",
                "markup-discount-coupon", m, "profit", rng)
        if variant == 1:
            return b.make(
                f"A shopkeeper marks {item} {mark}% above its cost of Rs {num(cp)}. He gives a "
                f"{disc}% discount and still earns a profit of Rs {num(profit)}. Find the coupon value.",
                money(coupon),
                [money(coupon * 1.1), money(coupon * 0.9), money(cp * mark / 100), money(disc * cp / 100)],
                f"Price after the {disc}% discount = Rs {num(cp * (1 + mark / 100) * (1 - disc / 100))}. "
                f"Coupon = that - (cost + profit) = Rs {num(coupon)}.",
                "markup-discount-coupon", m, "coupon", rng)
        if variant == 2:
            ans = mark
            return b.make(
                f"A shopkeeper marks {item} above its cost of Rs {num(cp)}. After a {disc}% discount "
                f"and a coupon of Rs {num(coupon)}, he earns a profit of Rs {num(profit)}. "
                f"Find the markup percentage.",
                pct(ans),
                [pct(ans + 5), pct(ans - 5), pct(disc), pct(profit / cp * 100)],
                f"Selling price before coupon = Rs {num(cp + profit + coupon)}. "
                f"Marked price = that x 100/(100 - {disc}) = Rs {num(cp * (1 + mark / 100))}. "
                f"Markup = {mark}%.",
                "markup-discount-coupon", m, "markup", rng)
        if variant == 3:
            return b.make(
                f"A shopkeeper marks {item} {mark}% above its cost of Rs {num(cp)}. After allowing "
                f"a discount and a coupon of Rs {num(coupon)}, he earns a profit of Rs {num(profit)}. "
                f"Find the discount percentage.",
                pct(disc),
                [pct(disc / 2), pct(disc * 2), pct(mark - disc), pct(100 - disc)],
                f"Required selling price before coupon = Rs {num(cp + profit + coupon)}. "
                f"Marked price = Rs {num(cp * (1 + mark / 100))}. Discount = "
                f"{num(cp * (1 + mark / 100) - (cp + profit + coupon))} on Rs {num(cp * (1 + mark / 100))}, "
                f"i.e. {disc}%.",
                "markup-discount-coupon", m, "discount", rng)
        return b.make(
            f"A shopkeeper marks an article {mark}% above cost, gives a {disc}% discount and a "
            f"coupon of Rs {num(coupon)}, and still earns a profit of Rs {num(profit)}. "
            f"Find the cost price.",
            money(cp),
            [money(cp * 1.1), money(cp * 0.9), money(profit + coupon), money(cp + profit)],
            f"Let cost be C. Then C(1 + {mark}/100)(1 - {disc}/100) - {num(coupon)} = C + {num(profit)}. "
            f"Solving gives C = Rs {num(cp)}.",
            "markup-discount-coupon", m, "cost", rng)

    def f4(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Three-stage manufacturer-wholesaler-retailer chain."""
        cases = [
            (1000, 20, 10, 25, "a pen drive"),
            (2000, 25, 20, 10, "a router"),
            (4000, 10, 25, 20, "a monitor"),
            (5000, 30, 15, 10, "a projector"),
            (8000, 20, 10, 25, "a UPS"),
            (10000, 15, 30, 20, "a server"),
            (12000, 25, 20, 15, "a switch"),
            (15000, 10, 25, 30, "a storage device"),
        ]
        base, m1, m2, m3, item = cases[c % len(cases)]
        p1 = base * (1 + m1 / 100)
        p2 = p1 * (1 + m2 / 100)
        final = p2 * (1 + m3 / 100)
        variant = (c + m) % 5
        if variant == 0:
            return b.make(
                f"A manufacturer makes {item} for Rs {num(base)} and sells it to a wholesaler at a "
                f"{m1}% profit. The wholesaler sells it to a retailer at a {m2}% profit, and the "
                f"retailer sells it to a customer at a {m3}% profit. Find the final price.",
                money(final),
                [money(p2), money(p1), money(base * (1 + (m1 + m2 + m3) / 100)), money(final * 0.9)],
                f"Wholesaler price = Rs {num(p1)}; retailer price = Rs {num(p2)}; "
                f"final price = Rs {num(final)}.",
                "three-stage-chain", m, "final", rng)
        if variant == 1:
            return b.make(
                f"The final price of {item} after three successive profits of {m1}%, {m2}% and {m3}% "
                f"is Rs {num(final)}. Find the manufacturer's cost.",
                money(base),
                [money(final), money(base * 0.9), money(base * 1.1), money(p1)],
                f"Manufacturer cost = {num(final)} / [(1 + {m1}/100)(1 + {m2}/100)(1 + {m3}/100)] "
                f"= Rs {num(base)}.",
                "three-stage-chain", m, "base", rng)
        if variant == 2:
            ans = (final / base - 1) * 100
            return b.make(
                f"A product passes through three dealers who charge profits of {m1}%, {m2}% and {m3}% "
                f"successively. Find the overall profit percentage over the manufacturer's cost.",
                pct(ans),
                [pct(m1 + m2 + m3), pct(ans / 2), pct(ans * 2), pct(m1 + m2)],
                f"Overall multiplier = (1 + {m1}/100)(1 + {m2}/100)(1 + {m3}/100); "
                f"overall profit = {num(ans)}%.",
                "three-stage-chain", m, "overall", rng)
        if variant == 3:
            ans = m2
            return b.make(
                f"A manufacturer's cost is Rs {num(base)}. After profits of {m1}% and {m3}% at two "
                f"stages, and a middle-stage profit, the final price is Rs {num(final)}. "
                f"Find the middle-stage profit percentage.",
                pct(ans),
                [pct(ans + 5), pct(ans - 5), pct(m1 + m3), pct((final / base - 1) * 100)],
                f"(1 + {m1}/100)(1 + x/100)(1 + {m3}/100) = {num(final)}/{num(base)} = {num(final / base)}. "
                f"Solving gives x = {m2}%.",
                "three-stage-chain", m, "middle", rng)
        return b.make(
            f"A manufacturer sells an item for Rs {num(p1)} to a wholesaler, who applies a {m2}% "
            f"profit and then the retailer applies a {m3}% profit. Find the final price.",
            money(final),
            [money(p2), money(p1), money(p1 * (1 + (m2 + m3) / 100)), money(final * 1.1)],
            f"Wholesaler price = Rs {num(p2)}; final price = Rs {num(final)}.",
            "three-stage-chain", m, "intermediate", rng)

    def f5(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """A stock sold in three parts at different rates."""
        cases = [
            (12000, (1 / 2, 3 / 10, 1 / 5), 20, 10, 30),
            (15000, (2 / 5, 2 / 5, 1 / 5), 25, 15, 20),
            (20000, (1 / 4, 1 / 2, 1 / 4), 10, 20, 25),
            (24000, (3 / 10, 3 / 10, 2 / 5), 30, 10, 20),
            (30000, (1 / 5, 2 / 5, 2 / 5), 15, 25, 10),
            (40000, (1 / 2, 1 / 4, 1 / 4), 20, 10, 30),
            (50000, (1 / 2, 3 / 10, 1 / 5), 25, 20, 15),
            (60000, (2 / 5, 1 / 5, 2 / 5), 10, 30, 20),
        ]
        total, (f1, f2, f3), p1, p2, p3 = cases[c % len(cases)]
        profit = total * (f1 * p1 + f2 * p2 + f3 * p3) / 100
        variant = (c + m) % 5
        if variant == 0:
            ans = profit / total * 100
            return b.make(
                f"A trader buys a consignment for Rs {num(total)}. He sells {int(f1 * 100)}% of it "
                f"at a {p1}% profit, {int(f2 * 100)}% at a {p2}% profit, and the rest at a {p3}% profit. "
                f"Find his overall profit percentage.",
                pct(ans),
                [pct(p1), pct((p1 + p2 + p3) / 3), pct(ans + 2), pct(ans - 2)],
                f"Weighted profit rate = {int(f1 * 100)}% x {p1}% + {int(f2 * 100)}% x {p2}% + "
                f"{int(f3 * 100)}% x {p3}% = {num(ans)}%.",
                "stock-parts", m, "percent", rng)
        if variant == 1:
            return b.make(
                f"A trader buys a consignment for Rs {num(total)}. He sells {int(f1 * 100)}% at a "
                f"{p1}% profit, {int(f2 * 100)}% at a {p2}% profit, and the rest at a {p3}% profit. "
                f"Find his total profit.",
                money(profit),
                [money(profit * 0.9), money(profit * 1.1), money(total * p1 / 100), money(total * p3 / 100)],
                f"Profit = {num(total)} x [{int(f1 * 100)}% x {p1}% + {int(f2 * 100)}% x {p2}% + "
                f"{int(f3 * 100)}% x {p3}%] = Rs {num(profit)}.",
                "stock-parts", m, "amount", rng)
        if variant == 2:
            target = profit / total * 100 + 5
            ans = (target - f1 * p1 - f2 * p2) * 100 / f3
            return b.make(
                f"A trader buys a consignment for Rs {num(total)}. He sells {int(f1 * 100)}% at a "
                f"{p1}% profit and {int(f2 * 100)}% at a {p2}% profit. At what profit percentage must "
                f"he sell the remaining {int(f3 * 100)}% to earn an overall profit of {num(target)}%?",
                pct(ans),
                [pct(ans + 3), pct(ans - 3), pct(p3), pct(target)],
                f"Required weighted profit = {num(target)}%. The remaining part must contribute "
                f"{num(target)} - {int(f1 * 100)}% x {p1}% - {int(f2 * 100)}% x {p2}% = "
                f"{num(f3 * ans)}%. Dividing by {int(f3 * 100)}% gives {num(ans)}%.",
                "stock-parts", m, "required", rng)
        if variant == 3:
            ans = total * f1
            return b.make(
                f"A trader's total cost is Rs {num(total)}. He sells {int(f1 * 100)}% of the stock at "
                f"a {p1}% profit, {int(f2 * 100)}% at a {p2}% profit, and the rest at a {p3}% profit, "
                f"earning Rs {num(profit)} overall. Find the cost of the first part.",
                money(ans),
                [money(total * f2), money(total * f3), money(ans * 0.9), money(ans * 1.1)],
                f"The overall profit percentage is {num(profit / total * 100)}%; the first part is "
                f"{int(f1 * 100)}% of Rs {num(total)}, i.e. Rs {num(ans)}.",
                "stock-parts", m, "part", rng)
        ans = profit / (f1 * p1 + f2 * p2 + f3 * p3) * 100
        return b.make(
            f"A trader sells {int(f1 * 100)}% of a consignment at a {p1}% profit, {int(f2 * 100)}% at "
            f"a {p2}% profit, and the rest at a {p3}% profit. If his total profit is Rs {num(profit)}, "
            f"find the cost of the consignment.",
            money(ans),
            [money(ans * 0.9), money(ans * 1.1), money(profit * 2), money(profit * 3)],
            f"Overall profit rate = {num(profit / ans * 100)}%. Since the profit is Rs {num(profit)}, "
            f"the cost is Rs {num(ans)}.",
            "stock-parts", m, "cost", rng)

    def f6(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Commission agent and net remittance."""
        cases = [
            (5000, 2, 50, "a consignment of shirts"),
            (8000, 2.5, 100, "a consignment of shoes"),
            (10000, 3, 150, "a consignment of watches"),
            (12000, 4, 200, "a consignment of bags"),
            (15000, 5, 250, "a consignment of fans"),
            (20000, 2, 300, "a consignment of coolers"),
            (25000, 3.5, 400, "a consignment of cameras"),
            (30000, 4, 500, "a consignment of printers"),
        ]
        value, rate, expense, goods = cases[c % len(cases)]
        commission = value * rate / 100
        remit = value - commission - expense
        variant = (c + m) % 5
        if variant == 0:
            return b.make(
                f"An agent sells {goods} worth Rs {num(value)} and charges a {num(rate)}% commission. "
                f"Find his commission.",
                money(commission),
                [money(remit), money(value * rate / 200), money(commission * 2), money(expense)],
                f"Commission = {num(rate)}% of Rs {num(value)} = Rs {num(commission)}.",
                "commission", m, "commission", rng)
        if variant == 1:
            return b.make(
                f"An agent sells {goods} worth Rs {num(value)}. He charges a {num(rate)}% commission "
                f"and spends Rs {num(expense)} on transport. Find the amount he remits to the owner.",
                money(remit),
                [money(value - commission), money(remit + expense), money(remit * 0.9), money(remit * 1.1)],
                f"Commission = Rs {num(commission)}; expenses = Rs {num(expense)}; "
                f"remittance = Rs {num(value)} - Rs {num(commission)} - Rs {num(expense)} = Rs {num(remit)}.",
                "commission", m, "remit", rng)
        if variant == 2:
            return b.make(
                f"An agent charges a {num(rate)}% commission and remits Rs {num(value - commission)} "
                f"to the owner. Find the value of the goods sold.",
                money(value),
                [money(value * 0.9), money(value * 1.1), money(value - commission), money(commission)],
                f"Remittance = {num(100 - rate)}% of the goods value. Goods value = "
                f"Rs {num(value - commission)} x 100/{num(100 - rate)} = Rs {num(value)}.",
                "commission", m, "value", rng)
        if variant == 3:
            return b.make(
                f"An agent sells goods worth Rs {num(value)} and remits Rs {num(value - commission)} "
                f"to the owner. Find his commission rate.",
                pct(rate),
                [pct(rate / 2), pct(rate * 2), pct(100 - rate), pct(rate + 1)],
                f"Commission = Rs {num(value)} - Rs {num(value - commission)} = Rs {num(commission)}. "
                f"Rate = {num(commission)}/{num(value)} x 100 = {num(rate)}%.",
                "commission", m, "rate", rng)
        return b.make(
            f"An agent sells goods worth Rs {num(value)}, charges a {num(rate)}% commission, and "
            f"remits Rs {num(remit)} to the owner after paying transport. Find the transport expense.",
            money(expense),
            [money(commission), money(expense * 1.2), money(expense * 0.8), money(remit)],
            f"Commission = Rs {num(commission)}. Expense = Rs {num(value)} - Rs {num(commission)} - "
            f"Rs {num(remit)} = Rs {num(expense)}.",
            "commission", m, "expense", rng)

    return [f1, f2, f3, f4, f5, f6]


def percentage_scenarios():
    def m1(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Election with non-voters and invalid votes (medium)."""
        if diff != "MEDIUM":
            return None
        cases = [
            (100000, 10, 10, 60),
            (80000, 20, 5, 55),
            (120000, 15, 20, 65),
            (150000, 10, 20, 70),
            (200000, 20, 10, 60),
            (60000, 25, 10, 55),
            (90000, 10, 25, 65),
            (160000, 15, 10, 70),
        ]
        total, no_vote, invalid, share = cases[c % len(cases)]
        valid = total * (1 - no_vote / 100) * (1 - invalid / 100)
        winner = valid * share / 100
        margin = valid * (2 * share - 100) / 100
        variant = (c + m) % 5
        if variant == 0:
            return b.make(
                f"In an election, {no_vote}% of the {num(total)} eligible voters did not vote and "
                f"{invalid}% of the votes cast were invalid. The winner got {share}% of the valid votes. "
                f"Find the number of valid votes won by the winner.",
                num(winner),
                [num(valid), num(winner * 0.9), num(winner * 1.1), num(margin)],
                f"Votes cast = {num(total * (1 - no_vote / 100))}; valid votes = {num(valid)}; "
                f"winner's votes = {share}% of {num(valid)} = {num(winner)}.",
                "election-invalid", m, "winner", rng)
        if variant == 1:
            return b.make(
                f"In an election, {no_vote}% of the {num(total)} eligible voters did not vote and "
                f"{invalid}% of the votes cast were invalid. The winner got {share}% of the valid votes. "
                f"Find the winner's margin of victory.",
                num(margin),
                [num(valid), num(winner), num(margin * 0.9), num(margin * 1.1)],
                f"Valid votes = {num(valid)}. The winner's share exceeds the loser's by "
                f"{2 * share - 100}% of {num(valid)}, i.e. {num(margin)} votes.",
                "election-invalid", m, "margin", rng)
        if variant == 2:
            return b.make(
                f"In an election, {no_vote}% of the eligible voters did not vote and {invalid}% of the "
                f"votes cast were invalid. The winner got {share}% of the valid votes and won by "
                f"{num(margin)} votes. Find the number of eligible voters.",
                num(total),
                [num(valid), num(total * 0.9), num(total * 1.1), num(margin * 100 / (2 * share - 100))],
                f"Valid votes = {num(margin)} x 100/{2 * share - 100} = {num(valid)}. "
                f"Eligible voters = {num(valid)} / [(1 - {no_vote}/100)(1 - {invalid}/100)] = {num(total)}.",
                "election-invalid", m, "total", rng)
        if variant == 3:
            return b.make(
                f"In an election with {num(total)} eligible voters, {no_vote}% did not vote. The winner "
                f"got {share}% of the valid votes and won by {num(margin)} votes. What percentage of the "
                f"votes cast was invalid?",
                pct(invalid),
                [pct(invalid / 2), pct(invalid * 2), pct(no_vote), pct(100 - invalid)],
                f"Valid votes = {num(margin)} x 100/{2 * share - 100} = {num(valid)}. Votes cast = "
                f"{num(total * (1 - no_vote / 100))}. Invalid percentage = "
                f"(1 - {num(valid)}/{num(total * (1 - no_vote / 100))}) x 100 = {num(invalid)}%.",
                "election-invalid", m, "invalid", rng)
        ans = 50 + 50 * margin / valid
        return b.make(
            f"In an election with {num(total)} eligible voters, {no_vote}% did not vote and {invalid}% "
            f"of the votes cast were invalid. The winner won by {num(margin)} votes. What percentage of "
            f"the valid votes did the winner get?",
            pct(ans),
            [pct(ans + 5), pct(ans - 5), pct(50), pct(100 - ans)],
            f"Valid votes = {num(valid)}. The winner's share is 50% + 50 x {num(margin)}/{num(valid)} "
            f"= {num(ans)}%.",
            "election-invalid", m, "share", rng)

    def m2(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Income, expenditure and savings (medium)."""
        if diff != "MEDIUM":
            return None
        cases = [
            (50000, 40000, 10, 20),
            (60000, 45000, 20, 10),
            (80000, 60000, 25, 15),
            (90000, 72000, 10, 25),
            (120000, 90000, 15, 20),
            (150000, 120000, 20, 10),
            (100000, 75000, 30, 10),
            (75000, 60000, 20, 25),
        ]
        income, expense, inc_rate, exp_rate = cases[c % len(cases)]
        savings = income - expense
        new_savings = income * (1 + inc_rate / 100) - expense * (1 + exp_rate / 100)
        change = (new_savings - savings) / savings * 100
        variant = (c + m) % 5
        if variant in (0, 1):
            # Direct savings/percentage questions belong in Easy.
            return None
        if variant == 0:
            return b.make(
                f"A person earns Rs {num(income)} per month and spends Rs {num(expense)}. "
                f"How much does the person save per month?",
                money(savings),
                [money(expense), money(savings * 1.1), money(savings * 0.9), money(income * 0.2)],
                f"Savings = Rs {num(income)} - Rs {num(expense)} = Rs {num(savings)}.",
                "income-expense", m, "savings", rng)
        if variant == 1:
            ans = savings / income * 100
            return b.make(
                f"A person earns Rs {num(income)} per month and spends Rs {num(expense)}. "
                f"What percentage of the income is saved?",
                pct(ans),
                [pct(ans / 2), pct(ans * 2), pct(expense / income * 100), pct(100 - ans)],
                f"Savings = Rs {num(savings)}; savings percentage = {num(savings)}/{num(income)} x 100 = "
                f"{num(ans)}%.",
                "income-expense", m, "percent", rng)
        if variant == 2:
            return b.make(
                f"A person's income is Rs {num(income)} and expenditure is Rs {num(expense)}. "
                f"Income rises by {inc_rate}% and expenditure rises by {exp_rate}%. Find the new savings.",
                money(new_savings),
                [money(savings), money(new_savings * 0.9), money(new_savings * 1.1), money(income * inc_rate / 100)],
                f"New income = Rs {num(income * (1 + inc_rate / 100))}; new expenditure = "
                f"Rs {num(expense * (1 + exp_rate / 100))}; new savings = Rs {num(new_savings)}.",
                "income-expense", m, "new-savings", rng)
        if variant == 3:
            return b.make(
                f"A person's income is Rs {num(income)} and expenditure is Rs {num(expense)}. "
                f"Income rises by {inc_rate}% and expenditure rises by {exp_rate}%. Find the percentage "
                f"change in savings.",
                pct(change),
                [pct(change / 2), pct(change * 2), pct(inc_rate - exp_rate), pct(-change)],
                f"Old savings = Rs {num(savings)}; new savings = Rs {num(new_savings)}; change = "
                f"({num(new_savings)} - {num(savings)})/{num(savings)} x 100 = {num(change)}%.",
                "income-expense", m, "change", rng)
        return b.make(
            f"A person earns Rs {num(income)} per month and saves {num(savings / income * 100)}% of it. "
            f"Find the monthly expenditure.",
            money(expense),
            [money(income), money(savings), money(expense * 0.9), money(expense * 1.1)],
            f"Savings = {num(savings / income * 100)}% of Rs {num(income)} = Rs {num(savings)}; "
            f"expenditure = Rs {num(income)} - Rs {num(savings)} = Rs {num(expense)}.",
            "income-expense", m, "expense", rng)

    def m3(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Exam pass marks and scores (medium)."""
        if diff != "MEDIUM":
            return None
        cases = [
            (500, 40, 180, 20, "a test"),
            (600, 50, 270, 30, "a scholarship test"),
            (800, 45, 320, 40, "a school exam"),
            (1000, 60, 550, 50, "a competitive exam"),
            (1200, 35, 390, 30, "a board exam"),
            (1500, 40, 570, 30, "a recruitment test"),
            (2000, 55, 1050, 50, "a university exam"),
            (900, 50, 405, 45, "a practice test"),
        ]
        total, pass_rate, score, fail_margin, exam = cases[c % len(cases)]
        pass_marks = total * pass_rate / 100
        variant = (c + m) % 5
        if variant in (0, 3):
            # Reading off the pass marks or the shortfall directly belongs in Easy.
            return None
        if variant == 0:
            return b.make(
                f"In {exam}, a student needs {pass_rate}% marks to pass. Find the pass marks if the "
                f"total is {num(total)}.",
                num(pass_marks),
                [num(total - pass_marks), num(score), num(pass_marks * 1.1), num(pass_marks * 0.9)],
                f"Pass marks = {pass_rate}% of {num(total)} = {num(pass_marks)}.",
                "exam-pass", m, "pass-marks", rng)
        if variant == 1:
            return b.make(
                f"In {exam}, a student scored {num(score)} marks and failed by {num(fail_margin)} marks. "
                f"If the pass percentage is {pass_rate}%, find the total marks.",
                num(total),
                [num(pass_marks), num(score + fail_margin), num(total * 0.9), num(total * 1.1)],
                f"Pass marks = {num(score)} + {num(fail_margin)} = {num(pass_marks)}. "
                f"Total marks = {num(pass_marks)} x 100/{pass_rate} = {num(total)}.",
                "exam-pass", m, "total", rng)
        if variant == 2:
            return b.make(
                f"In {exam}, a student scored {num(score)} and failed by {num(fail_margin)} marks. "
                f"If the total marks are {num(total)}, find the pass percentage.",
                pct(pass_rate),
                [pct(pass_rate / 2), pct(pass_rate * 2), pct(score / total * 100), pct(100 - pass_rate)],
                f"Pass marks = {num(score)} + {num(fail_margin)} = {num(pass_marks)}; pass percentage = "
                f"{num(pass_marks)}/{num(total)} x 100 = {pass_rate}%.",
                "exam-pass", m, "pass-rate", rng)
        if variant == 3:
            return b.make(
                f"In {exam}, the pass percentage is {pass_rate}% and the total marks are {num(total)}. "
                f"A student failed by {num(fail_margin)} marks. Find the student's score.",
                num(score),
                [num(pass_marks), num(score + fail_margin), num(score - fail_margin), num(total * pass_rate / 100)],
                f"Pass marks = {num(pass_marks)}; score = {num(pass_marks)} - {num(fail_margin)} = "
                f"{num(score)}.",
                "exam-pass", m, "score", rng)
        return b.make(
            f"In {exam}, the pass percentage is {pass_rate}% and the total marks are {num(total)}. "
            f"A student scored {num(score)} marks. By how many marks did the student fail?",
            num(fail_margin),
            [num(score), num(pass_marks), num(fail_margin * 2), num(fail_margin / 2)],
            f"Pass marks = {num(pass_marks)}; the student scored {num(score)}; shortfall = "
            f"{num(pass_marks)} - {num(score)} = {num(fail_margin)}.",
            "exam-pass", m, "margin", rng)

    def h1(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Three-candidate election (hard)."""
        if diff != "HARD":
            return None
        cases = [
            (100000, 45, 35, 20),
            (120000, 50, 30, 20),
            (150000, 40, 35, 25),
            (200000, 55, 30, 15),
            (80000, 48, 32, 20),
            (250000, 42, 38, 20),
            (180000, 60, 25, 15),
            (300000, 45, 40, 15),
        ]
        valid, a, b_share, cshare = cases[c % len(cases)]
        margin = valid * (a - b_share) / 100
        variant = (c + m) % 5
        if variant == 0:
            return b.make(
                f"In an election with {num(valid)} valid votes, candidate A got {a}%, candidate B got "
                f"{b_share}% and candidate C got the rest. Find A's number of votes.",
                num(valid * a / 100),
                [num(valid * b_share / 100), num(valid * cshare / 100), num(margin), num(valid)],
                f"A's votes = {a}% of {num(valid)} = {num(valid * a / 100)}.",
                "three-candidate", m, "votes", rng)
        if variant == 1:
            return b.make(
                f"In an election, candidate A got {a}% of the valid votes, B got {b_share}% and C got "
                f"the rest. A won by {num(margin)} votes. Find the total number of valid votes.",
                num(valid),
                [num(margin * 100 / a), num(valid * 0.9), num(valid * 1.1), num(valid * 2)],
                f"A's margin over B is {a - b_share}% of the valid votes. Valid votes = "
                f"{num(margin)} x 100/{a - b_share} = {num(valid)}.",
                "three-candidate", m, "total", rng)
        if variant == 2:
            return b.make(
                f"In an election with {num(valid)} valid votes, A got {a}%, B got {b_share}% and C got "
                f"the remaining votes. Find C's number of votes.",
                num(valid * cshare / 100),
                [num(valid * a / 100), num(valid * b_share / 100), num(margin), num(valid * cshare / 200)],
                f"C's share = 100% - {a}% - {b_share}% = {cshare}%; votes = {cshare}% of {num(valid)} "
                f"= {num(valid * cshare / 100)}.",
                "three-candidate", m, "third", rng)
        if variant == 3:
            ans = (100 - cshare + 100 * margin / valid) / 2
            return b.make(
                f"In an election with {num(valid)} valid votes, C got {cshare}%. A defeated B by "
                f"{num(margin)} votes. Find A's percentage of the valid votes.",
                pct(ans),
                [pct(ans + 5), pct(ans - 5), pct(b_share), pct(100 - cshare)],
                f"A + B = {100 - cshare}%; A - B = {num(margin)}/{num(valid)} x 100 = "
                f"{num(100 * margin / valid)}%. Solving gives A = {num(ans)}%.",
                "three-candidate", m, "share", rng)
        ans = valid * (b_share - cshare) / 100
        return b.make(
            f"In an election with {num(valid)} valid votes, A got {a}%, B got {b_share}% and C got "
            f"the rest. Find the margin of B over C.",
            num(ans),
            [num(margin), num(ans * 0.9), num(ans * 1.1), num(valid * b_share / 100)],
            f"B's margin over C = ({b_share} - {cshare})% of {num(valid)} = {num(ans)} votes.",
            "three-candidate", m, "margin", rng)

    def h2(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Multi-year population change (hard)."""
        if diff != "HARD":
            return None
        cases = [
            (100000, 10, -5, 8),
            (200000, 8, 5, -4),
            (50000, 12, -10, 15),
            (80000, 5, 10, -5),
            (120000, 15, -8, 10),
            (150000, 10, 20, -10),
            (60000, 8, -5, 12),
            (250000, 12, 10, -5),
        ]
        initial, r1, r2, r3 = cases[c % len(cases)]
        final = initial * (1 + r1 / 100) * (1 + r2 / 100) * (1 + r3 / 100)
        variant = (c + m) % 5
        if variant == 0:
            return b.make(
                f"The population of a town is {num(initial)}. It {rate_change(r1)} in the first year, "
                f"{rate_change(r2)} in the second year and {rate_change(r3)} in the third year. Find the "
                f"population after three years.",
                num(final),
                [num(initial * (1 + (r1 + r2 + r3) / 100)), num(final * 0.9), num(final * 1.1), num(initial)],
                f"Final population = {num(initial)} x {rate_factor(r1)}{rate_factor(r2)}{rate_factor(r3)} "
                f"= {num(final)}.",
                "population-three-year", m, "final", rng)
        if variant == 1:
            return b.make(
                f"After three successive years in which a town's population {rate_change(r1)}, "
                f"{rate_change(r2)} and {rate_change(r3)}, the population is {num(final)}. Find the "
                f"original population.",
                num(initial),
                [num(final), num(initial * 0.9), num(initial * 1.1), num(final / (1 + r1 / 100))],
                f"Original population = {num(final)} / [{rate_factor(r1)}{rate_factor(r2)}{rate_factor(r3)}] "
                f"= {num(initial)}.",
                "population-three-year", m, "initial", rng)
        if variant == 2:
            ans = (final / initial - 1) * 100
            return b.make(
                f"A town's population {rate_change(r1)}, {rate_change(r2)} and {rate_change(r3)} over "
                f"three successive years. Find the net percentage change.",
                pct(ans),
                [pct(r1 + r2 + r3), pct(ans / 2), pct(ans * 2), pct(-ans)],
                f"Net multiplier = {rate_factor(r1)}{rate_factor(r2)}{rate_factor(r3)} = {num(final / initial)}; "
                f"net change = {num(ans)}%.",
                "population-three-year", m, "net", rng)
        if variant == 3:
            return b.make(
                f"A town's population is {num(initial)}. It {rate_change(r1)} in the first year and "
                f"{rate_change(r2)} in the second year. After a third-year change, the population becomes "
                f"{num(final)}. Find the third-year change percentage.",
                pct(r3),
                [pct(r3 + 5), pct(r3 - 5), pct(r1 + r2), pct(100 - r3)],
                f"{rate_factor(r1)}{rate_factor(r2)}(1 + x/100) = {num(final)}/{num(initial)} = "
                f"{num(final / initial)}, so x = {r3}%.",
                "population-three-year", m, "missing", rng)
        ans = final - initial
        return b.make(
            f"A town starts with {num(initial)} people and ends with {num(final)} after three years in "
            f"which its population {rate_change(r1)}, {rate_change(r2)} and {rate_change(r3)}. Find the "
            f"net increase in population.",
            num(ans),
            [num(initial), num(final), num(ans * 0.9), num(ans * 1.1)],
            f"Net increase = {num(final)} - {num(initial)} = {num(ans)}.",
            "population-three-year", m, "increase", rng)

    def h3(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Weighted averages of percentages (hard)."""
        if diff != "HARD":
            return None
        cases = [
            (200, 300, 60, 80),
            (400, 600, 45, 70),
            (500, 500, 30, 50),
            (300, 700, 55, 75),
            (800, 200, 40, 90),
            (250, 750, 65, 85),
            (1000, 500, 50, 80),
            (600, 400, 35, 65),
        ]
        n1, n2, p1, p2 = cases[c % len(cases)]
        total = n1 + n2
        overall = (n1 * p1 + n2 * p2) / total
        variant = (c + m) % 5
        if variant == 0:
            return b.make(
                f"In a school, {n1} students scored an average of {p1}% and {n2} students scored an "
                f"average of {p2}%. Find the overall average percentage.",
                pct(overall),
                [pct((p1 + p2) / 2), pct(overall / 2), pct(overall * 2), pct(p1)],
                f"Overall average = ({n1} x {p1} + {n2} x {p2})/{total} = {num(overall)}%.",
                "weighted-percent", m, "overall", rng)
        if variant == 1:
            ans = total * (overall - p2) / (p1 - p2)
            return b.make(
                f"In a school of {total} students, one group scored an average of {p1}% and the rest "
                f"scored an average of {p2}%. The overall average is {num(overall)}%. Find the number "
                f"of students in the first group.",
                num(ans),
                [num(n2), num(ans * 0.9), num(ans * 1.1), num(total / 2)],
                f"By alligation, first group : second group = ({p2} - {num(overall)}) : "
                f"({num(overall)} - {p1}) = {num(ans)} : {num(n2)}. First group = {num(ans)}.",
                "weighted-percent", m, "group", rng)
        if variant == 2:
            ans = (overall * total - n1 * p1) / n2
            return b.make(
                f"In a school, {n1} students scored an average of {p1}% and {n2} students scored an "
                f"average of x%. The overall average is {num(overall)}%. Find x.",
                pct(ans),
                [pct(ans + 5), pct(ans - 5), pct(overall), pct(p1)],
                f"{n1} x {p1} + {n2} x x = {total} x {num(overall)}; solving gives x = {num(ans)}%.",
                "weighted-percent", m, "missing", rng)
        if variant == 3:
            ans = total * (p1 - overall) / (p1 - p2)
            return b.make(
                f"In a school of {total} students, one group scored an average of {p1}% and the rest "
                f"scored an average of {p2}%. The overall average is {num(overall)}%. Find the number "
                f"of students in the second group.",
                num(ans),
                [num(n1), num(ans * 0.9), num(ans * 1.1), num(total / 2)],
                f"Second group = {total} - {num(n1)} = {num(ans)}.",
                "weighted-percent", m, "group2", rng)
        ans = abs(n1 * p1 / 100 - n2 * p2 / 100)
        return b.make(
            f"Group A has {n1} students with an average score of {p1}%, and group B has {n2} students "
            f"with an average score of {p2}%. Find the difference between the number of successful "
            f"students in the two groups.",
            num(ans),
            [num(ans * 0.9), num(ans * 1.1), num(n1 * p1 / 100), num(n2 * p2 / 100)],
            f"Successful students: A = {num(n1 * p1 / 100)}, B = {num(n2 * p2 / 100)}; difference = "
            f"{num(ans)}.",
            "weighted-percent", m, "difference", rng)

    return [m1, m2, m3, h1, h2, h3]


def discount_scenarios():
    def f1(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Two items with different marked prices and discounts."""
        cases = [
            (2000, 3000, 20, 10, "a shirt", "a pair of trousers"),
            (2500, 1500, 15, 25, "a jacket", "a scarf"),
            (4000, 6000, 25, 10, "a mobile phone", "a power bank"),
            (5000, 3000, 10, 20, "a microwave", "a kettle"),
            (8000, 4000, 30, 15, "a sofa", "a table"),
            (10000, 5000, 20, 25, "a television", "a soundbar"),
            (12000, 8000, 15, 10, "a refrigerator", "a fan"),
            (15000, 6000, 25, 20, "a laptop", "a printer"),
        ]
        mp1, mp2, d1, d2, item1, item2 = cases[c % len(cases)]
        paid1 = mp1 * (1 - d1 / 100)
        paid2 = mp2 * (1 - d2 / 100)
        paid = paid1 + paid2
        total_mp = mp1 + mp2
        discount = total_mp - paid
        variant = (c + m) % 5
        if variant == 0:
            return b.make(
                f"A customer buys {item1} marked at Rs {num(mp1)} at a {d1}% discount and {item2} "
                f"marked at Rs {num(mp2)} at a {d2}% discount. Find the total amount paid.",
                money(paid),
                [money(total_mp), money(paid * 0.9), money(paid * 1.1), money(paid1)],
                f"Discounted prices are Rs {num(paid1)} and Rs {num(paid2)}; total = Rs {num(paid)}.",
                "two-item-discount", m, "paid", rng)
        if variant == 1:
            return b.make(
                f"{item1} is marked at Rs {num(mp1)} and sold at a {d1}% discount. {item2} is marked "
                f"at Rs {num(mp2)} and sold at a {d2}% discount. Find the total discount.",
                money(discount),
                [money(paid), money(mp1 * d1 / 100), money(mp2 * d2 / 100), money(discount * 0.9)],
                f"Total marked price = Rs {num(total_mp)}; total paid = Rs {num(paid)}; "
                f"total discount = Rs {num(discount)}.",
                "two-item-discount", m, "discount", rng)
        if variant == 2:
            ans = discount / total_mp * 100
            return b.make(
                f"Two items marked at Rs {num(mp1)} and Rs {num(mp2)} are sold at discounts of {d1}% "
                f"and {d2}%. Find the overall discount percentage.",
                pct(ans),
                [pct((d1 + d2) / 2), pct(ans / 2), pct(ans * 2), pct(d1 + d2)],
                f"Total marked price = Rs {num(total_mp)}; total discount = Rs {num(discount)}; "
                f"overall discount = {num(ans)}%.",
                "two-item-discount", m, "percent", rng)
        if variant == 3:
            return b.make(
                f"{item1} marked at Rs {num(mp1)} is sold at a {d1}% discount. {item2} marked at "
                f"Rs {num(mp2)} is sold at a second discount. If the total paid is Rs {num(paid)}, "
                f"find the second discount percentage.",
                pct(d2),
                [pct(d2 / 2), pct(d2 * 2), pct(d1), pct(100 - d2)],
                f"Price of {item1} after discount = Rs {num(paid1)}. Amount paid for {item2} = "
                f"Rs {num(paid)} - Rs {num(paid1)} = Rs {num(paid2)}. Discount = "
                f"Rs {num(mp2 - paid2)} on Rs {num(mp2)}, i.e. {num(d2)}%.",
                "two-item-discount", m, "second", rng)
        ans = (discount - mp1 * d1 / 100) * 100 / d2
        return b.make(
            f"{item1} marked at Rs {num(mp1)} is sold at a {d1}% discount. {item2} is sold at a "
            f"{d2}% discount. If the total discount is Rs {num(discount)}, find the marked price of {item2}.",
            money(ans),
            [money(mp2), money(ans * 0.9), money(ans * 1.1), money(paid2)],
            f"Discount on {item1} = Rs {num(mp1 * d1 / 100)}. Discount on {item2} = "
            f"Rs {num(discount - mp1 * d1 / 100)}. Marked price = that x 100/{d2} = Rs {num(ans)}.",
            "two-item-discount", m, "marked", rng)

    def f2(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Successive discounts followed by a fixed coupon."""
        cases = [
            (2000, 20, 10, 100, "a school bag"),
            (3000, 25, 15, 150, "a suitcase"),
            (5000, 10, 20, 200, "a watch"),
            (8000, 30, 10, 250, "a microwave oven"),
            (10000, 20, 25, 300, "a refrigerator"),
            (12000, 15, 20, 400, "a television"),
            (15000, 25, 10, 500, "a laptop"),
            (20000, 10, 15, 600, "a camera"),
        ]
        mp, d1, d2, coupon, item = cases[c % len(cases)]
        after = mp * (1 - d1 / 100) * (1 - d2 / 100)
        final = after - coupon
        variant = (c + m) % 5
        if variant == 0:
            return b.make(
                f"{item} is marked at Rs {num(mp)}. It gets successive discounts of {d1}% and {d2}%, "
                f"followed by a coupon of Rs {num(coupon)}. Find the final amount paid.",
                money(final),
                [money(after), money(mp * (1 - (d1 + d2) / 100)), money(final * 0.9), money(final * 1.1)],
                f"Price after two discounts = Rs {num(after)}; after coupon = Rs {num(final)}.",
                "successive-coupon", m, "final", rng)
        if variant == 1:
            return b.make(
                f"{item} marked at Rs {num(mp)} is sold after successive discounts of {d1}% and {d2}%. "
                f"If the final amount paid is Rs {num(final)}, find the coupon value.",
                money(coupon),
                [money(coupon * 1.1), money(coupon * 0.9), money(mp * d1 / 100), money(mp * d2 / 100)],
                f"Price after the two discounts = Rs {num(after)}. Coupon = Rs {num(after)} - "
                f"Rs {num(final)} = Rs {num(coupon)}.",
                "successive-coupon", m, "coupon", rng)
        if variant == 2:
            ans = (1 - after / mp) * 100
            return b.make(
                f"Two successive discounts of {d1}% and {d2}% are given on {item} marked at "
                f"Rs {num(mp)}. Find the single equivalent discount.",
                pct(ans),
                [pct(d1 + d2), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                f"Equivalent discount = [1 - (1 - {d1}/100)(1 - {d2}/100)] x 100 = {num(ans)}%.",
                "successive-coupon", m, "equivalent", rng)
        if variant == 3:
            return b.make(
                f"{item} marked at Rs {num(mp)} is sold for Rs {num(final)} after a {d1}% discount, "
                f"a second discount, and a coupon of Rs {num(coupon)}. Find the second discount.",
                pct(d2),
                [pct(d2 / 2), pct(d2 * 2), pct(d1), pct(100 - d2)],
                f"Price after the first discount = Rs {num(mp * (1 - d1 / 100))}. After the coupon, "
                f"the price before the second discount = Rs {num(final + coupon)}. Second discount = "
                f"[1 - {num(final + coupon)}/{num(mp * (1 - d1 / 100))}] x 100 = {num(d2)}%.",
                "successive-coupon", m, "second", rng)
        return b.make(
            f"After successive discounts of {d1}% and {d2}% and a coupon of Rs {num(coupon)}, "
            f"the final price of {item} is Rs {num(final)}. Find its marked price.",
            money(mp),
            [money(final), money(mp * 0.9), money(mp * 1.1), money(after)],
            f"Marked price = (Rs {num(final)} + Rs {num(coupon)}) / "
            f"[(1 - {d1}/100)(1 - {d2}/100)] = Rs {num(mp)}.",
            "successive-coupon", m, "marked", rng)

    def f3(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Marked price, discount and profit."""
        cases = [
            (2000, 50, 20, "a table fan"),
            (3000, 40, 25, "a mixer grinder"),
            (5000, 60, 10, "a microwave oven"),
            (8000, 25, 15, "a washing machine"),
            (10000, 30, 20, "a refrigerator"),
            (12000, 50, 25, "a television"),
            (15000, 20, 10, "a laptop"),
            (20000, 45, 20, "a camera"),
        ]
        cp, mark, disc, item = cases[c % len(cases)]
        mp = cp * (1 + mark / 100)
        sp = mp * (1 - disc / 100)
        profit = sp - cp
        variant = (c + m) % 5
        if variant == 0:
            ans = profit / cp * 100
            return b.make(
                f"A shopkeeper marks {item} {mark}% above its cost of Rs {num(cp)} and sells it "
                f"after a {disc}% discount. Find his profit percentage.",
                pct(ans),
                [pct(mark - disc), pct(ans / 2), pct(ans * 2), pct(mark)],
                f"Marked price = Rs {num(mp)}; selling price = Rs {num(sp)}; profit = "
                f"Rs {num(profit)}; profit percentage = {num(ans)}%.",
                "discount-profit", m, "percent", rng)
        if variant == 1:
            return b.make(
                f"{item} is marked at Rs {num(mp)} and sold after a {disc}% discount at a profit of "
                f"Rs {num(profit)}. Find its cost price.",
                money(cp),
                [money(sp), money(cp * 0.9), money(cp * 1.1), money(mp)],
                f"Selling price = Rs {num(sp)}; cost price = Rs {num(sp)} - Rs {num(profit)} = "
                f"Rs {num(cp)}.",
                "discount-profit", m, "cost", rng)
        if variant == 2:
            return b.make(
                f"{item} costs Rs {num(cp)}. After a {disc}% discount, the shopkeeper earns a profit "
                f"of Rs {num(profit)}. Find the marked price.",
                money(mp),
                [money(cp), money(sp), money(mp * 0.9), money(mp * 1.1)],
                f"Selling price = Rs {num(cp)} + Rs {num(profit)} = Rs {num(sp)}; marked price = "
                f"Rs {num(sp)} x 100/(100 - {disc}) = Rs {num(mp)}.",
                "discount-profit", m, "marked", rng)
        if variant == 3:
            return b.make(
                f"{item} costs Rs {num(cp)} and is marked at Rs {num(mp)}. After a discount, it is "
                f"sold at a profit of Rs {num(profit)}. Find the discount percentage.",
                pct(disc),
                [pct(disc / 2), pct(disc * 2), pct(mark), pct(100 - disc)],
                f"Selling price = Rs {num(sp)}; discount = Rs {num(mp)} - Rs {num(sp)} = "
                f"Rs {num(mp - sp)}; discount percentage = {num(disc)}%.",
                "discount-profit", m, "discount", rng)
        return b.make(
            f"{item} costs Rs {num(cp)} and is sold for Rs {num(sp)} after a {disc}% discount. "
            f"By what percentage is the marked price above the cost price?",
            pct(mark),
            [pct(mark + 5), pct(mark - 5), pct(disc), pct((sp - cp) / cp * 100)],
            f"Marked price = Rs {num(mp)}; markup over cost = Rs {num(mp - cp)} on Rs {num(cp)}, "
            f"i.e. {num(mark)}%.",
            "discount-profit", m, "markup", rng)

    def f4(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Trade chain with markups and trade discounts."""
        cases = [
            (1000, 40, 10, 30, 20, "a pen drive"),
            (2000, 30, 15, 25, 10, "a router"),
            (4000, 50, 20, 20, 15, "a monitor"),
            (5000, 25, 10, 40, 20, "a projector"),
            (8000, 40, 25, 30, 10, "a UPS"),
            (10000, 20, 15, 50, 20, "a server"),
            (12000, 60, 20, 25, 15, "a switch"),
            (15000, 30, 10, 40, 25, "a storage device"),
        ]
        base, m1, d1, m2, d2, item = cases[c % len(cases)]
        after_m1 = base * (1 + m1 / 100)
        after_d1 = after_m1 * (1 - d1 / 100)
        after_m2 = after_d1 * (1 + m2 / 100)
        final = after_m2 * (1 - d2 / 100)
        variant = (c + m) % 5
        if variant == 0:
            return b.make(
                f"A factory makes {item} for Rs {num(base)}. A wholesaler marks it {m1}% above cost "
                f"and gives a {d1}% trade discount. The retailer then marks it {m2}% above his cost "
                f"and gives a {d2}% discount. Find the final customer price.",
                money(final),
                [money(after_m2), money(after_d1), money(base * (1 + (m1 + m2) / 100)), money(final * 1.1)],
                f"Wholesaler price = Rs {num(after_d1)}; retailer price = Rs {num(after_m2)}; "
                f"final price = Rs {num(final)}.",
                "trade-chain", m, "final", rng)
        if variant == 1:
            return b.make(
                f"The final price of {item} is Rs {num(final)} after a {m1}% markup and {d1}% trade "
                f"discount at the wholesale stage, followed by a {m2}% markup and {d2}% discount at "
                f"the retail stage. Find the factory cost.",
                money(base),
                [money(final), money(base * 0.9), money(base * 1.1), money(after_d1)],
                f"Factory cost = {num(final)} / [(1 + {m1}/100)(1 - {d1}/100)(1 + {m2}/100)(1 - {d2}/100)] "
                f"= Rs {num(base)}.",
                "trade-chain", m, "base", rng)
        if variant == 2:
            return b.make(
                f"A wholesaler buys {item} for Rs {num(base)}, marks it {m1}% above cost and gives a "
                f"{d1}% trade discount. Find the retailer's purchase price.",
                money(after_d1),
                [money(after_m1), money(base), money(after_d1 * 0.9), money(after_d1 * 1.1)],
                f"Marked price = Rs {num(after_m1)}; after {d1}% trade discount = Rs {num(after_d1)}.",
                "trade-chain", m, "intermediate", rng)
        if variant == 3:
            ans = (final / base - 1) * 100
            return b.make(
                f"A product's factory cost is Rs {num(base)} and its final price is Rs {num(final)} "
                f"after two markups and two trade discounts. Find the net percentage increase.",
                pct(ans),
                [pct(m1 + m2 - d1 - d2), pct(ans / 2), pct(ans * 2), pct(m1 + m2)],
                f"Net multiplier = {num(final / base)}; net increase = {num(ans)}%.",
                "trade-chain", m, "net", rng)
        return b.make(
            f"A factory sells {item} for Rs {num(base)}. A wholesaler marks it {m1}% above cost and "
            f"gives a {d1}% trade discount. The retailer marks it {m2}% above his cost and sells it "
            f"for Rs {num(final)}. Find the retailer's discount percentage.",
            pct(d2),
            [pct(d2 / 2), pct(d2 * 2), pct(d1), pct(100 - d2)],
            f"Retailer's cost = Rs {num(after_d1)}; marked price = Rs {num(after_m2)}; discount = "
            f"Rs {num(after_m2 - final)} on Rs {num(after_m2)}, i.e. {num(d2)}%.",
            "trade-chain", m, "discount", rng)

    def f5(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Buy x get y free offers."""
        cases = [
            (4, 1, 200, "a packet of biscuits"),
            (5, 1, 150, "a bar of soap"),
            (3, 1, 300, "a shirt"),
            (6, 2, 100, "a notebook"),
            (8, 2, 250, "a face wash"),
            (10, 1, 400, "a water bottle"),
            (3, 2, 500, "a toy"),
            (7, 3, 120, "a pen"),
        ]
        n, free, cp, item = cases[c % len(cases)]
        total_items = n + free
        cost = total_items * cp
        revenue = n * cp
        effective_discount = free / total_items * 100
        variant = (c + m) % 5
        if variant == 0:
            return b.make(
                f"A shop offers 'Buy {n} {item}, get {free} free'. Find the effective discount "
                f"percentage.",
                pct(effective_discount),
                [pct(free / n * 100), pct(effective_discount / 2), pct(effective_discount * 2), pct(100 - effective_discount)],
                f"Effective discount = {free}/({n} + {free}) x 100 = {num(effective_discount)}%.",
                "buy-get-free", m, "discount", rng)
        if variant == 1:
            loss = (cost - revenue) / cost * 100
            return b.make(
                f"A trader offers 'Buy {n} {item}, get {free} free'. If each item costs him Rs {num(cp)} "
                f"and he sells at cost price, find his loss percentage.",
                pct(loss),
                [pct(free / n * 100), pct(loss / 2), pct(loss * 2), pct(100 - loss)],
                f"Cost of {total_items} items = Rs {num(cost)}; revenue = Rs {num(revenue)}; "
                f"loss = {num(loss)}%.",
                "buy-get-free", m, "loss", rng)
        if variant == 2:
            profit = 20
            price = cost * (1 + profit / 100) / n
            return b.make(
                f"A trader offers 'Buy {n} {item}, get {free} free'. If each item costs him Rs {num(cp)}, "
                f"at what price per paid item should he sell to earn a {profit}% profit on total cost?",
                money(price),
                [money(cp * (1 + profit / 100)), money(price * 0.9), money(price * 1.1), money(cost / n)],
                f"Total cost = Rs {num(cost)}; required revenue = Rs {num(cost * 1.2)}; price per paid "
                f"item = Rs {num(price)}.",
                "buy-get-free", m, "price", rng)
        if variant == 3:
            target = effective_discount
            return b.make(
                f"A shop offers 'Buy {n} {item}, get some free'. The effective discount is "
                f"{num(target)}%. How many items are given free?",
                num(free),
                [num(free + 1), num(free - 1), num(n), num(free * 2)],
                f"Effective discount = free/({n} + free) x 100 = {num(target)}%, so free = {free}.",
                "buy-get-free", m, "free", rng)
        return b.make(
            f"A trader offers 'Buy {n} {item}, get {free} free'. If each item costs him Rs {num(cp)}, "
            f"find the total cost of the items given free.",
            money(free * cp),
            [money(cost), money(revenue), money(free * cp * 1.1), money(free * cp * 0.9)],
            f"Free items = {free}; cost = {free} x Rs {num(cp)} = Rs {num(free * cp)}.",
            "buy-get-free", m, "free-cost", rng)

    def f6(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        """Discount followed by VAT."""
        cases = [
            (2000, 20, 5, "a school bag"),
            (3000, 25, 10, "a suitcase"),
            (5000, 10, 12, "a watch"),
            (8000, 30, 5, "a microwave oven"),
            (10000, 20, 10, "a refrigerator"),
            (12000, 15, 12, "a television"),
            (15000, 25, 5, "a laptop"),
            (20000, 10, 10, "a camera"),
        ]
        mp, disc, vat, item = cases[c % len(cases)]
        after = mp * (1 - disc / 100)
        final = after * (1 + vat / 100)
        variant = (c + m) % 5
        if variant == 0:
            return b.make(
                f"{item} is marked at Rs {num(mp)}. A {disc}% discount is given, and {vat}% VAT is "
                f"charged on the discounted price. Find the final bill.",
                money(final),
                [money(after), money(final * 0.95), money(final * 1.05), money(mp)],
                f"Discounted price = Rs {num(after)}; final bill = Rs {num(final)}.",
                "discount-vat", m, "final", rng)
        if variant == 1:
            return b.make(
                f"{item} marked at Rs {num(mp)} is sold after a {disc}% discount. If the final bill "
                f"including {vat}% VAT is Rs {num(final)}, find the VAT amount.",
                money(final - after),
                [money(mp * vat / 100), money(after * vat / 100 * 0.9), money(final * vat / 100), money(mp - after)],
                f"Discounted price = Rs {num(after)}; VAT = Rs {num(final)} - Rs {num(after)} = "
                f"Rs {num(final - after)}.",
                "discount-vat", m, "vat", rng)
        if variant == 2:
            return b.make(
                f"After a {disc}% discount and {vat}% VAT, the final bill for {item} is Rs {num(final)}. "
                f"Find the price before VAT.",
                money(after),
                [money(final), money(mp), money(after * 0.9), money(after * 1.1)],
                f"Price before VAT = {num(final)} x 100/(100 + {vat}) = Rs {num(after)}.",
                "discount-vat", m, "before-vat", rng)
        if variant == 3:
            return b.make(
                f"{item} marked at Rs {num(mp)} is sold for Rs {num(final)} including {vat}% VAT. "
                f"Find the discount percentage.",
                pct(disc),
                [pct(disc / 2), pct(disc * 2), pct(vat), pct(100 - disc)],
                f"Discounted price = Rs {num(final)} x 100/(100 + {vat}) = Rs {num(after)}; discount = "
                f"Rs {num(mp - after)} on Rs {num(mp)}, i.e. {num(disc)}%.",
                "discount-vat", m, "discount", rng)
        return b.make(
            f"After a {disc}% discount and {vat}% VAT, {item} costs Rs {num(final)}. Find its marked price.",
            money(mp),
            [money(final), money(mp * 0.9), money(mp * 1.1), money(after)],
            f"Marked price = {num(final)} / [(1 - {disc}/100)(1 + {vat}/100)] = Rs {num(mp)}.",
            "discount-vat", m, "marked", rng)

    return [f1, f2, f3, f4, f5, f6]
