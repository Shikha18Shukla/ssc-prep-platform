"""Discount question recipes for the PDF-evidenced completion batch."""

from __future__ import annotations

import random

from arithmetic_completion_percentage import (
    Builder, ITEMS, NAMES, PRODUCTS, money, nice_money, num, pct, pick,
)


def discount_families():
    def f1(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        item = ITEMS[(c + m) % len(ITEMS)]
        if diff == "EASY":
            mp = nice_money(rng, 500, 8000, 100)
            rate = pick(rng, [5, 10, 12, 15, 20, 25])
            if m == 0:
                sp = mp * (1 - rate / 100)
                ans = mp - sp
                return b.make(f"The marked price of {item} is Rs {num(mp)}. A {rate}% discount is offered. Find the discount amount.",
                              money(ans), [money(sp), money(mp), money(ans * 1.2), money(ans * 0.8)],
                              f"Discount = {rate}% of Rs {num(mp)} = Rs {num(ans)}.", "basic-discount", m, "amount", rng)
            if m == 1:
                sp = mp * (1 - rate / 100)
                return b.make(f"The marked price of {item} is Rs {num(mp)}. After a {rate}% discount, find its selling price.",
                              money(sp), [money(mp), money(mp * (1 + rate / 100)), money(sp * 0.9), money(sp * 1.1)],
                              f"SP = {num(mp)} x (1 - {rate}/100) = Rs {num(sp)}.", "basic-discount", m, "sp", rng)
            sp = mp * (1 - rate / 100)
            return b.make(f"An item marked at Rs {num(mp)} is sold for Rs {num(sp)}. Find the discount percentage.",
                          pct(rate), [pct(rate / 2), pct(rate * 2), pct(100 - rate), pct(rate + 5)],
                          f"Discount = Rs {num(mp - sp)}; discount % = {num(mp - sp)}/{num(mp)} x 100 = {rate}%.",
                          "basic-discount", m, "rate", rng)
        if diff == "MEDIUM":
            mp = nice_money(rng, 1000, 15000, 500)
            rate = pick(rng, [10, 12, 15, 20, 25])
            if m == 0:
                sp = mp * (1 - rate / 100)
                return b.make(f"After a {rate}% discount, an article sells for Rs {num(sp)}. Find its marked price.",
                              money(mp), [money(sp), money(mp * 0.9), money(mp * 1.1), money(sp / (1 - rate / 100) * 0.9)],
                              f"MP = {num(sp)} x 100/(100 - {rate}) = Rs {num(mp)}.", "basic-discount", m, "mp", rng)
            if m == 1:
                sp = mp * (1 - rate / 100)
                ans = mp - sp
                return b.make(f"An article marked at Rs {num(mp)} is sold for Rs {num(sp)}. Find the discount amount.",
                              money(ans), [money(sp), money(mp), money(ans * 1.2), money(ans * 0.8)],
                              f"Discount = Rs {num(mp)} - Rs {num(sp)} = Rs {num(ans)}.", "basic-discount", m, "amount-medium", rng)
            # discount + extra fixed amount
            extra = nice_money(rng, 50, 500, 50)
            sp = mp * (1 - rate / 100) - extra
            ans = mp - sp
            return b.make(f"An article marked at Rs {num(mp)} receives a {rate}% discount and a further Rs {num(extra)} off. Find the total discount.",
                          money(ans), [money(mp * rate / 100), money(extra), money(ans * 0.9), money(ans * 1.1)],
                          f"Total discount = {rate}% of {num(mp)} + {num(extra)} = Rs {num(ans)}.", "basic-discount", m, "extra", rng)
        # HARD
        mp = nice_money(rng, 2000, 20000, 500)
        rate = pick(rng, [10, 15, 20, 25])
        if m == 0:
            sp = mp * (1 - rate / 100)
            ans = mp - sp
            return b.make(f"The marked price of an article is Rs {num(mp)}. After allowing a discount of {rate}%, the seller still makes a profit of 10%. Find the cost price.",
                          money(sp / 1.1), [money(sp), money(mp), money(sp / 1.1 * 0.9), money(sp / 1.1 * 1.1)],
                          f"SP = Rs {num(sp)}; CP = {num(sp)} x 100/110 = Rs {num(sp / 1.1)}.", "basic-discount", m, "cp", rng)
        if m == 1:
            sp = mp * (1 - rate / 100)
            return b.make(f"An article marked at Rs {num(mp)} is sold after a {rate}% discount. If the cost price is Rs {num(sp / 1.2)}, find the profit percentage.",
                          pct(20), [pct(10), pct(25), pct(15), pct(30)],
                          f"SP = Rs {num(sp)}; CP = Rs {num(sp / 1.2)}; profit = 20%.", "basic-discount", m, "profit", rng)
        # discount amount equals profit
        cp = nice_money(rng, 1000, 10000, 500)
        profit = pick(rng, [10, 20, 25])
        sp = cp * (1 + profit / 100)
        ans = sp / (1 - rate / 100)
        return b.make(f"A shopkeeper allows a {rate}% discount and still earns a {profit}% profit. If the cost price is Rs {num(cp)}, find the marked price.",
                      money(ans), [money(sp), money(ans * 0.9), money(ans * 1.1), money(cp * (1 + rate / 100))],
                      f"SP = Rs {num(sp)}; MP = {num(sp)} x 100/(100 - {rate}) = Rs {num(ans)}.", "basic-discount", m, "mp-hard", rng)

    def f2(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        if diff == "EASY":
            mp = nice_money(rng, 500, 8000, 100)
            d1 = pick(rng, [10, 15, 20])
            d2 = pick(rng, [5, 10, 15])
            if m == 0:
                sp = mp * (1 - d1 / 100) * (1 - d2 / 100)
                return b.make(f"An article marked at Rs {num(mp)} receives two successive discounts of {d1}% and {d2}%. Find the final selling price.",
                              money(sp), [money(mp * (1 - (d1 + d2) / 100)), money(sp * 0.9), money(sp * 1.1), money(mp)],
                              f"SP = {num(mp)} x (1 - {d1}/100)(1 - {d2}/100) = Rs {num(sp)}.", "successive-discount", m, "sp", rng)
            if m == 1:
                sp = mp * (1 - d1 / 100) * (1 - d2 / 100)
                ans = (1 - sp / mp) * 100
                return b.make(f"Two successive discounts of {d1}% and {d2}% are given on a marked price of Rs {num(mp)}. Find the equivalent single discount percentage.",
                              pct(ans), [pct(d1 + d2), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                              f"Equivalent discount = [1 - (1 - {d1}/100)(1 - {d2}/100)] x 100 = {num(ans)}%.",
                              "successive-discount", m, "equivalent", rng)
            sp = mp * (1 - d1 / 100) * (1 - d2 / 100)
            return b.make(f"After two successive discounts of {d1}% and {d2}%, an item marked at Rs {num(mp)} sells for Rs {num(sp)}. Find the total discount amount.",
                          money(mp - sp), [money(sp), money(mp * d1 / 100), money(mp * d2 / 100), money(mp - sp * 1.1)],
                          f"Total discount = Rs {num(mp)} - Rs {num(sp)} = Rs {num(mp - sp)}.", "successive-discount", m, "amount", rng)
        if diff == "MEDIUM":
            mp = nice_money(rng, 1000, 15000, 500)
            d1 = pick(rng, [10, 15, 20, 25])
            d2 = pick(rng, [5, 10, 15, 20])
            if m == 0:
                sp = mp * (1 - d1 / 100) * (1 - d2 / 100)
                return b.make(f"An article marked at Rs {num(mp)} is sold after two successive discounts of {d1}% and {d2}%. Find the final price.",
                              money(sp), [money(mp * (1 - (d1 + d2) / 100)), money(sp * 0.9), money(sp * 1.1), money(mp)],
                              f"Final price = {num(mp)} x (1 - {d1}/100)(1 - {d2}/100) = Rs {num(sp)}.",
                              "successive-discount", m, "final", rng)
            if m == 1:
                sp = mp * (1 - d1 / 100) * (1 - d2 / 100)
                ans = d2
                return b.make(f"An article marked at Rs {num(mp)} is sold for Rs {num(sp)} after two successive discounts, the first being {d1}%. Find the second discount.",
                              pct(ans), [pct(ans / 2), pct(ans * 2), pct(100 - ans), pct(ans + 5)],
                              f"After the first discount: Rs {num(mp * (1 - d1 / 100))}; second discount = {num(ans)}%.",
                              "successive-discount", m, "second", rng)
            ans = (1 - (1 - d1 / 100) * (1 - d2 / 100)) * 100
            return b.make(f"Find the single equivalent discount of two successive discounts of {d1}% and {d2}%.",
                          pct(ans), [pct(d1 + d2), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                          f"Equivalent discount = [1 - (1 - {d1}/100)(1 - {d2}/100)] x 100 = {num(ans)}%.",
                          "successive-discount", m, "equivalent-medium", rng)
        # HARD
        mp = nice_money(rng, 2000, 25000, 500)
        d1 = pick(rng, [10, 15, 20, 25])
        d2 = pick(rng, [5, 10, 15, 20])
        if m == 0:
            sp = mp * (1 - d1 / 100) * (1 - d2 / 100)
            ans = mp - sp
            return b.make(f"An article marked at Rs {num(mp)} is sold after two successive discounts of {d1}% and {d2}%. Find the total discount amount.",
                          money(ans), [money(sp), money(mp * d1 / 100), money(mp * d2 / 100), money(ans * 0.9)],
                          f"SP = Rs {num(sp)}; total discount = Rs {num(ans)}.", "successive-discount", m, "amount-hard", rng)
        if m == 1:
            sp = mp * (1 - d1 / 100) * (1 - d2 / 100)
            ans = (1 - sp / mp) * 100
            return b.make(f"After two successive discounts of {d1}% and {d2}%, an article marked at Rs {num(mp)} sells for Rs {num(sp)}. Find the equivalent single discount.",
                          pct(ans), [pct(d1 + d2), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                          f"Equivalent discount = {num(ans)}%.", "successive-discount", m, "equivalent-hard", rng)
        # three discounts
        d3 = pick(rng, [5, 10])
        sp = mp * (1 - d1 / 100) * (1 - d2 / 100) * (1 - d3 / 100)
        ans = (1 - sp / mp) * 100
        return b.make(f"Three successive discounts of {d1}%, {d2}% and {d3}% are given on an article marked at Rs {num(mp)}. Find the equivalent single discount.",
                      pct(ans), [pct(d1 + d2 + d3), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                      f"Equivalent discount = [1 - (1 - {d1}/100)(1 - {d2}/100)(1 - {d3}/100)] x 100 = {num(ans)}%.",
                      "successive-discount", m, "three", rng)

    def f3(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        item = ITEMS[(c * 2 + m) % len(ITEMS)]
        if diff == "EASY":
            cp = nice_money(rng, 500, 6000, 100)
            mark = pick(rng, [20, 25, 40, 50])
            disc = pick(rng, [5, 10, 15])
            if m == 0:
                mp = cp * (1 + mark / 100)
                sp = mp * (1 - disc / 100)
                return b.make(f"A shopkeeper marks {item} {mark}% above its cost of Rs {num(cp)} and gives a {disc}% discount. Find the selling price.",
                              money(sp), [money(mp), money(cp), money(sp * 0.9), money(sp * 1.1)],
                              f"MP = Rs {num(mp)}; SP = Rs {num(sp)}.", "markup-discount-profit", m, "sp", rng)
            if m == 1:
                mp = cp * (1 + mark / 100)
                sp = mp * (1 - disc / 100)
                ans = sp - cp
                return b.make(f"An article costing Rs {num(cp)} is marked {mark}% above cost and sold at a {disc}% discount. Find the profit.",
                              money(ans), [money(sp), money(ans * 0.9), money(ans * 1.1), money(mp - cp)],
                              f"MP = Rs {num(mp)}; SP = Rs {num(sp)}; profit = Rs {num(ans)}.", "markup-discount-profit", m, "profit", rng)
            mp = cp * (1 + mark / 100)
            sp = mp * (1 - disc / 100)
            ans = (sp - cp) / cp * 100
            return b.make(f"A trader marks an article {mark}% above cost and offers a {disc}% discount. Find the profit percentage.",
                          pct(ans), [pct(mark - disc), pct(ans / 2), pct(ans * 2), pct(mark)],
                          f"Profit % = [(1 + {mark}/100)(1 - {disc}/100) - 1] x 100 = {num(ans)}%.",
                          "markup-discount-profit", m, "percent", rng)
        if diff == "MEDIUM":
            cp = nice_money(rng, 1000, 15000, 500)
            mark = pick(rng, [30, 40, 50, 60])
            disc = pick(rng, [10, 15, 20])
            if m == 0:
                mp = cp * (1 + mark / 100)
                sp = mp * (1 - disc / 100)
                return b.make(f"A shopkeeper marks an article {mark}% above cost and allows a {disc}% discount. If the cost is Rs {num(cp)}, find the profit.",
                              money(sp - cp), [money(sp), money((sp - cp) * 0.9), money((sp - cp) * 1.1), money(mp - cp)],
                              f"MP = Rs {num(mp)}; SP = Rs {num(sp)}; profit = Rs {num(sp - cp)}.",
                              "markup-discount-profit", m, "profit-medium", rng)
            if m == 1:
                mp = nice_money(rng, 1000, 15000, 500)
                sp = mp * (1 - disc / 100)
                cp_ans = sp / (1 + 15 / 100)
                return b.make(f"An article marked at Rs {num(mp)} is sold after a {disc}% discount at a profit of 15%. Find the cost price.",
                              money(cp_ans), [money(sp), money(cp_ans * 0.9), money(cp_ans * 1.1), money(mp)],
                              f"SP = Rs {num(sp)}; CP = {num(sp)} x 100/115 = Rs {num(cp_ans)}.",
                              "markup-discount-profit", m, "cp", rng)
            mp = cp * (1 + mark / 100)
            sp = mp * (1 - disc / 100)
            ans = (sp - cp) / cp * 100
            return b.make(f"An article costing Rs {num(cp)} is marked {mark}% above cost and sold at a {disc}% discount. Find the profit percentage.",
                          pct(ans), [pct(mark - disc), pct(ans / 2), pct(ans * 2), pct(mark)],
                          f"Profit % = [(1 + {mark}/100)(1 - {disc}/100) - 1] x 100 = {num(ans)}%.",
                          "markup-discount-profit", m, "percent-medium", rng)
        # HARD
        mark = pick(rng, [40, 50, 60, 80])
        disc = pick(rng, [10, 15, 20, 25])
        profit = pick(rng, [100, 150, 200, 300, 400])
        if m == 0:
            cp = profit / ((1 + mark / 100) * (1 - disc / 100) - 1)
            return b.make(f"A trader marks an article {mark}% above cost, gives a {disc}% discount, and still earns Rs {num(profit)}. Find the cost price.",
                          money(cp), [money(cp * 0.9), money(cp * 1.1), money(profit), money(cp + profit)],
                          f"Profit factor = (1 + {mark}/100)(1 - {disc}/100) - 1; CP = {num(profit)}/factor = Rs {num(cp)}.",
                          "markup-discount-profit", m, "cp-hard", rng)
        if m == 1:
            cp = nice_money(rng, 1000, 12000, 500)
            profit = cp * ((1 + mark / 100) * (1 - disc / 100) - 1)
            return b.make(f"An article costing Rs {num(cp)} is marked {mark}% above cost and sold at a {disc}% discount. Find the profit.",
                          money(profit), [money(cp * mark / 100), money(profit * 0.9), money(profit * 1.1), money(cp)],
                          f"Profit = {num(cp)} x [(1 + {mark}/100)(1 - {disc}/100) - 1] = Rs {num(profit)}.",
                          "markup-discount-profit", m, "profit-hard", rng)
        # find discount given markup and profit
        actual = ((1 + mark / 100) * (1 - disc / 100) - 1) * 100
        return b.make(f"A trader marks goods {mark}% above cost and still earns a profit of {num(actual)}% after allowing a discount. Find the discount percentage.",
                      pct(disc), [pct(disc / 2), pct(disc * 2), pct(mark - actual), pct(100 - disc)],
                      f"(1 + {mark}/100)(1 - d/100) = 1 + {num(actual)}/100, so d = {disc}%.",
                      "markup-discount-profit", m, "discount-hard", rng)

    def f4(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        if diff == "EASY":
            fc = nice_money(rng, 500, 5000, 100)
            m1 = pick(rng, [20, 25, 40, 50])
            d1 = pick(rng, [5, 10, 15])
            if m == 0:
                price = fc * (1 + m1 / 100) * (1 - d1 / 100)
                return b.make(f"A manufacturer's cost is Rs {num(fc)}. He marks it {m1}% above cost and gives a {d1}% trade discount. Find the price paid by the retailer.",
                              money(price), [money(fc * (1 + m1 / 100)), money(price * 0.9), money(price * 1.1), money(fc)],
                              f"Marked price = Rs {num(fc * (1 + m1 / 100))}; retailer price = Rs {num(price)}.",
                              "trade-chain", m, "retailer-price", rng)
            if m == 1:
                price = fc * (1 + m1 / 100) * (1 - d1 / 100)
                return b.make(f"A wholesaler buys at Rs {num(fc)}, marks up {m1}%, and gives a {d1}% trade discount. Find the final price.",
                              money(price), [money(fc * (1 + m1 / 100)), money(price * 0.9), money(price * 1.1), money(fc)],
                              f"Final price = {num(fc)} x (1 + {m1}/100)(1 - {d1}/100) = Rs {num(price)}.",
                              "trade-chain", m, "final", rng)
            price = fc * (1 + m1 / 100) * (1 - d1 / 100)
            ans = (price - fc) / fc * 100
            return b.make(f"A trader buys at Rs {num(fc)}, marks up {m1}%, and gives a {d1}% trade discount. Find his overall profit percentage.",
                          pct(ans), [pct(m1 - d1), pct(ans / 2), pct(ans * 2), pct(m1)],
                          f"Net multiplier = (1 + {m1}/100)(1 - {d1}/100); profit = {num(ans)}%.",
                          "trade-chain", m, "profit", rng)
        if diff == "MEDIUM":
            fc = nice_money(rng, 1000, 10000, 500)
            m1 = pick(rng, [20, 25, 40, 50])
            d1 = pick(rng, [10, 15])
            m2 = pick(rng, [20, 25, 30, 40])
            d2 = pick(rng, [5, 10, 15])
            if m == 0:
                price = fc * (1 + m1 / 100) * (1 - d1 / 100) * (1 + m2 / 100) * (1 - d2 / 100)
                return b.make(f"A manufacturer sells to a wholesaler at {m1}% above cost after a {d1}% trade discount. The wholesaler marks up {m2}% and gives a {d2}% discount. If the manufacturer's cost is Rs {num(fc)}, find the final customer price.",
                              money(price), [money(fc), money(price * 0.9), money(price * 1.1), money(fc * (1 + m1 / 100))],
                              f"Final price = {num(fc)} x (1 + {m1}/100)(1 - {d1}/100)(1 + {m2}/100)(1 - {d2}/100) = Rs {num(price)}.",
                              "trade-chain", m, "final", rng)
            if m == 1:
                price = fc * (1 + m1 / 100) * (1 - d1 / 100) * (1 + m2 / 100) * (1 - d2 / 100)
                return b.make(f"A product's final customer price is Rs {num(price)} after markups of {m1}% and {m2}% and discounts of {d1}% and {d2}%. Find the original cost.",
                              money(fc), [money(price), money(fc * 0.9), money(fc * 1.1), money(price / (1 + m1 / 100))],
                              f"Original cost = {num(price)} / [(1 + {m1}/100)(1 - {d1}/100)(1 + {m2}/100)(1 - {d2}/100)] = Rs {num(fc)}.",
                              "trade-chain", m, "reverse", rng)
            price = fc * (1 + m1 / 100) * (1 - d1 / 100) * (1 + m2 / 100) * (1 - d2 / 100)
            ans = (price - fc) / fc * 100
            return b.make(f"A manufacturer's cost is Rs {num(fc)}; the chain applies markups of {m1}% and {m2}% and trade discounts of {d1}% and {d2}%. Find the overall profit percentage.",
                          pct(ans), [pct(m1 + m2 - d1 - d2), pct(ans / 2), pct(ans * 2), pct(m1 + m2)],
                          f"Net multiplier = (1 + {m1}/100)(1 - {d1}/100)(1 + {m2}/100)(1 - {d2}/100); profit = {num(ans)}%.",
                          "trade-chain", m, "profit-medium", rng)
        # HARD
        fc = nice_money(rng, 5000, 50000, 1000)
        m1 = pick(rng, [30, 40, 50, 60])
        d1 = pick(rng, [10, 15, 20])
        m2 = pick(rng, [20, 25, 40])
        d2 = pick(rng, [5, 10, 15])
        if m == 0:
            price = fc * (1 + m1 / 100) * (1 - d1 / 100) * (1 + m2 / 100) * (1 - d2 / 100)
            return b.make(f"A factory's base cost is Rs {num(fc)}. A wholesaler marks it {m1}% above cost and gives a {d1}% trade discount. The retailer marks up {m2}% and offers a {d2}% discount. Find the final price.",
                          money(price), [money(fc), money(price * 0.9), money(price * 1.1), money(fc * (1 + m1 / 100))],
                          f"Final price = {num(fc)} x (1 + {m1}/100)(1 - {d1}/100)(1 + {m2}/100)(1 - {d2}/100) = Rs {num(price)}.",
                          "trade-chain", m, "final-hard", rng)
        if m == 1:
            price = fc * (1 + m1 / 100) * (1 - d1 / 100) * (1 + m2 / 100) * (1 - d2 / 100)
            return b.make(f"The final price of a product is Rs {num(price)} after two markups of {m1}% and {m2}% and two trade discounts of {d1}% and {d2}%. Find the factory's base cost.",
                          money(fc), [money(price), money(fc * 0.9), money(fc * 1.1), money(price / (1 + m1 / 100))],
                          f"Base cost = {num(price)} / [(1 + {m1}/100)(1 - {d1}/100)(1 + {m2}/100)(1 - {d2}/100)] = Rs {num(fc)}.",
                          "trade-chain", m, "reverse-hard", rng)
        price = fc * (1 + m1 / 100) * (1 - d1 / 100) * (1 + m2 / 100) * (1 - d2 / 100)
        ans = (price - fc) / fc * 100
        return b.make(f"A chain applies markups of {m1}% and {m2}% and discounts of {d1}% and {d2}%. Find the net percentage increase over the factory cost.",
                      pct(ans), [pct(m1 + m2 - d1 - d2), pct(ans / 2), pct(ans * 2), pct(m1 + m2)],
                      f"Net multiplier = (1 + {m1}/100)(1 - {d1}/100)(1 + {m2}/100)(1 - {d2}/100); net increase = {num(ans)}%.",
                      "trade-chain", m, "net-hard", rng)

    def f5(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        item = ITEMS[(c + 3 * m) % len(ITEMS)]
        if diff == "EASY":
            mp = nice_money(rng, 500, 8000, 100)
            disc = pick(rng, [10, 15, 20, 25])
            cash = nice_money(rng, 50, 500, 50)
            if m == 0:
                sp = mp * (1 - disc / 100) - cash
                return b.make(f"An item marked at Rs {num(mp)} gets a {disc}% discount and a cashback of Rs {num(cash)}. Find the net amount paid.",
                              money(sp), [money(mp * (1 - disc / 100)), money(sp * 0.9), money(sp * 1.1), money(mp - cash)],
                              f"Discounted price = Rs {num(mp * (1 - disc / 100))}; net paid = Rs {num(sp)}.",
                              "cashback", m, "net", rng)
            if m == 1:
                sp = mp * (1 - disc / 100) - cash
                return b.make(f"After a {disc}% discount and a Rs {num(cash)} cashback, a customer pays Rs {num(sp)}. Find the marked price.",
                              money(mp), [money(sp), money(mp * 0.9), money(mp * 1.1), money(sp + cash)],
                              f"MP x (1 - {disc}/100) - {num(cash)} = {num(sp)}; MP = Rs {num(mp)}.", "cashback", m, "mp", rng)
            vat = pick(rng, [5, 10, 12])
            final = mp * (1 - disc / 100) * (1 + vat / 100)
            return b.make(f"An item marked at Rs {num(mp)} gets a {disc}% discount, and {vat}% VAT is charged on the discounted price. Find the final amount.",
                          money(final), [money(mp * (1 - disc / 100)), money(final * 0.95), money(final * 1.05), money(mp)],
                          f"Discounted price = Rs {num(mp * (1 - disc / 100))}; final = Rs {num(final)}.", "cashback", m, "vat", rng)
        if diff == "MEDIUM":
            mp = nice_money(rng, 1000, 15000, 500)
            disc = pick(rng, [10, 15, 20, 25])
            cash = nice_money(rng, 100, 1000, 50)
            if m == 0:
                sp = mp * (1 - disc / 100) - cash
                return b.make(f"An article is marked at Rs {num(mp)}. A {disc}% discount is given, followed by a cashback of Rs {num(cash)}. Find the final price paid.",
                              money(sp), [money(mp * (1 - disc / 100)), money(sp * 0.9), money(sp * 1.1), money(mp - cash)],
                              f"Final price = {num(mp)} x (1 - {disc}/100) - {num(cash)} = Rs {num(sp)}.", "cashback", m, "final", rng)
            if m == 1:
                sp = mp * (1 - disc / 100) - cash
                ans = (mp - sp) / mp * 100
                return b.make(f"An item marked at Rs {num(mp)} is sold for Rs {num(sp)} after a {disc}% discount and a cashback. Find the effective discount percentage.",
                              pct(ans), [pct(disc), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                              f"Effective discount = (Rs {num(mp)} - Rs {num(sp)})/Rs {num(mp)} x 100 = {num(ans)}%.",
                              "cashback", m, "effective", rng)
            vat = pick(rng, [5, 10, 12])
            final = mp * (1 - disc / 100) * (1 + vat / 100)
            return b.make(f"After a {disc}% discount, {vat}% VAT is added to an item marked at Rs {num(mp)}. Find the final bill.",
                          money(final), [money(mp * (1 - disc / 100)), money(final * 0.95), money(final * 1.05), money(mp)],
                          f"Discounted price = Rs {num(mp * (1 - disc / 100))}; final bill = Rs {num(final)}.", "cashback", m, "vat-medium", rng)
        # HARD
        mp = nice_money(rng, 2000, 20000, 500)
        disc = pick(rng, [15, 20, 25])
        cash = nice_money(rng, 100, 1000, 50)
        profit = pick(rng, [10, 15, 20])
        if m == 0:
            cp = (mp * (1 - disc / 100) - cash) / (1 + profit / 100)
            return b.make(f"An article marked at Rs {num(mp)} is sold after a {disc}% discount and a cashback of Rs {num(cash)}. If the seller still makes a {profit}% profit, find the cost price.",
                          money(cp), [money(mp), money(cp * 0.9), money(cp * 1.1), money(mp * (1 - disc / 100))],
                          f"Net selling price = Rs {num(mp * (1 - disc / 100) - cash)}; CP = that x 100/(100 + {profit}) = Rs {num(cp)}.",
                          "cashback", m, "cp", rng)
        if m == 1:
            cp = (mp * (1 - disc / 100) - cash) / (1 + profit / 100)
            return b.make(f"A trader marks an article at Rs {num(mp)}, gives a {disc}% discount and a Rs {num(cash)} cashback, and earns a {profit}% profit. Find the cost price.",
                          money(cp), [money(mp), money(cp * 0.9), money(cp * 1.1), money(mp * (1 - disc / 100))],
                          f"Net SP = Rs {num(mp * (1 - disc / 100) - cash)}; CP = Rs {num(cp)}.", "cashback", m, "cp-hard", rng)
        vat = pick(rng, [5, 10, 12])
        final = mp * (1 - disc / 100) * (1 + vat / 100)
        ans = (mp - final / (1 + vat / 100)) / mp * 100
        return b.make(f"An item marked at Rs {num(mp)} gets a {disc}% discount, and {vat}% VAT is charged on the discounted price. Find the effective discount on the marked price before VAT.",
                      pct(disc), [pct(disc / 2), pct(disc * 2), pct(100 - disc), pct(disc + vat)],
                      f"The VAT is charged after the discount, so the discount on the marked price remains {disc}%.",
                      "cashback", m, "effective-hard", rng)

    def f6(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        item = ITEMS[(c + m + 2) % len(ITEMS)]
        if diff == "EASY":
            mp = nice_money(rng, 1000, 8000, 100)
            disc = pick(rng, [10, 20, 25])
            repair = nice_money(rng, 50, 500, 50)
            profit = pick(rng, [10, 20, 25])
            if m == 0:
                cp = mp * (1 - disc / 100)
                sp = (cp + repair) * (1 + profit / 100)
                return b.make(f"{item} is bought at a {disc}% discount on a marked price of Rs {num(mp)}. After spending Rs {num(repair)} on repairs, it is sold at a {profit}% profit. Find the selling price.",
                              money(sp), [money(cp), money(cp + repair), money(sp * 0.9), money(sp * 1.1)],
                              f"Cost after discount = Rs {num(cp)}; total cost = Rs {num(cp + repair)}; SP = Rs {num(sp)}.",
                              "buy-repair-sell", m, "sp", rng)
            if m == 1:
                cp = mp * (1 - disc / 100)
                sp = (cp + repair) * (1 + profit / 100)
                return b.make(f"An article marked at Rs {num(mp)} is bought at a {disc}% discount. After a repair cost of Rs {num(repair)}, it is sold for Rs {num(sp)}. Find the profit percentage.",
                              pct(profit), [pct(profit / 2), pct(profit * 2), pct(100 - profit), pct(profit + 5)],
                              f"Total cost = Rs {num(cp + repair)}; profit = {profit}%.", "buy-repair-sell", m, "percent", rng)
            cp = mp * (1 - disc / 100)
            sp = (cp + repair) * (1 + profit / 100)
            return b.make(f"An item marked at Rs {num(mp)} is bought at a {disc}% discount and repaired for Rs {num(repair)}. It is then sold for Rs {num(sp)}. Find the profit amount.",
                          money(sp - cp - repair), [money(sp), money(sp - cp), money((sp - cp - repair) * 0.9), money((sp - cp - repair) * 1.1)],
                          f"Total cost = Rs {num(cp + repair)}; profit = Rs {num(sp - cp - repair)}.", "buy-repair-sell", m, "profit", rng)
        if diff == "MEDIUM":
            mp = nice_money(rng, 2000, 15000, 500)
            disc = pick(rng, [10, 15, 20, 25])
            repair = nice_money(rng, 100, 1000, 50)
            profit = pick(rng, [15, 20, 25])
            if m == 0:
                cp = mp * (1 - disc / 100)
                sp = (cp + repair) * (1 + profit / 100)
                return b.make(f"A person buys an article at a {disc}% discount on its marked price of Rs {num(mp)}. After spending Rs {num(repair)} on repairs, the person sells it at a {profit}% profit. Find the selling price.",
                              money(sp), [money(cp), money(cp + repair), money(sp * 0.9), money(sp * 1.1)],
                              f"Cost = Rs {num(cp)}; total cost = Rs {num(cp + repair)}; SP = Rs {num(sp)}.",
                              "buy-repair-sell", m, "sp-medium", rng)
            if m == 1:
                cp = mp * (1 - disc / 100)
                sp = (cp + repair) * (1 + profit / 100)
                ans = mp
                return b.make(f"An article bought at a {disc}% discount, repaired for Rs {num(repair)}, and sold for Rs {num(sp)} at a {profit}% profit. Find the marked price.",
                              money(ans), [money(sp), money(ans * 0.9), money(ans * 1.1), money(sp - repair)],
                              f"Total cost = {num(sp)} x 100/(100 + {profit}) = Rs {num(cp + repair)}; MP = Rs {num(mp)}.",
                              "buy-repair-sell", m, "mp", rng)
            cp = mp * (1 - disc / 100)
            sp = (cp + repair) * (1 + profit / 100)
            ans = (sp - cp - repair) / (cp + repair) * 100
            return b.make(f"An item marked at Rs {num(mp)} is bought at a {disc}% discount, repaired for Rs {num(repair)}, and sold for Rs {num(sp)}. Find the profit percentage.",
                          pct(ans), [pct(ans / 2), pct(ans * 2), pct(100 - ans), pct(ans + 5)],
                          f"Total cost = Rs {num(cp + repair)}; profit = {num(ans)}%.", "buy-repair-sell", m, "percent-medium", rng)
        # HARD
        mp = nice_money(rng, 3000, 25000, 500)
        disc = pick(rng, [10, 15, 20, 25])
        repair = nice_money(rng, 200, 2000, 100)
        profit = pick(rng, [20, 25, 30])
        if m == 0:
            cp = mp * (1 - disc / 100)
            sp = (cp + repair) * (1 + profit / 100)
            return b.make(f"An article marked at Rs {num(mp)} is bought at a {disc}% discount. After a repair cost of Rs {num(repair)}, it is sold at a {profit}% profit. Find the selling price.",
                          money(sp), [money(cp), money(cp + repair), money(sp * 0.9), money(sp * 1.1)],
                          f"Cost = Rs {num(cp)}; total cost = Rs {num(cp + repair)}; SP = Rs {num(sp)}.",
                          "buy-repair-sell", m, "sp-hard", rng)
        if m == 1:
            cp = mp * (1 - disc / 100)
            sp = (cp + repair) * (1 + profit / 100)
            return b.make(f"A trader buys an article at a {disc}% discount on Rs {num(mp)}, spends Rs {num(repair)} on repairs, and sells it for Rs {num(sp)}. Find the profit percentage.",
                          pct(profit), [pct(profit / 2), pct(profit * 2), pct(100 - profit), pct(profit + 5)],
                          f"Total cost = Rs {num(cp + repair)}; profit = {profit}%.", "buy-repair-sell", m, "percent-hard", rng)
        cp = mp * (1 - disc / 100)
        sp = (cp + repair) * (1 + profit / 100)
        total_cost = sp / (1 + profit / 100)
        ans = (total_cost - repair) / (1 - disc / 100)
        return b.make(f"An article bought at a {disc}% discount, repaired for Rs {num(repair)}, and sold at a {profit}% profit fetches Rs {num(sp)}. Find the marked price.",
                      money(ans), [money(sp), money(ans * 0.9), money(ans * 1.1), money(total_cost / (1 - disc / 100))],
                      f"Total cost = {num(sp)} x 100/(100 + {profit}) = Rs {num(total_cost)}; price after discount = Rs {num(total_cost - repair)}; MP = that x 100/(100 - {disc}) = Rs {num(ans)}.",
                      "buy-repair-sell", m, "mp-hard", rng)

    def f7(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        if diff == "EASY":
            mp1 = nice_money(rng, 500, 5000, 100)
            mp2 = nice_money(rng, 500, 5000, 100)
            d1 = pick(rng, [10, 20, 25])
            d2 = pick(rng, [5, 10, 15])
            if m == 0:
                total = mp1 * (1 - d1 / 100) + mp2 * (1 - d2 / 100)
                return b.make(f"A customer buys two items marked at Rs {num(mp1)} and Rs {num(mp2)}. The first gets a {d1}% discount and the second a {d2}% discount. Find the total amount paid.",
                              money(total), [money(mp1 + mp2), money(total * 0.9), money(total * 1.1), money(mp1 * (1 - d1 / 100))],
                              f"Discounted prices are Rs {num(mp1 * (1 - d1 / 100))} and Rs {num(mp2 * (1 - d2 / 100))}; total = Rs {num(total)}.",
                              "multi-bill", m, "total", rng)
            if m == 1:
                total = mp1 * (1 - d1 / 100) + mp2 * (1 - d2 / 100)
                ans = (mp1 + mp2) - total
                return b.make(f"Two items marked at Rs {num(mp1)} and Rs {num(mp2)} are sold at {d1}% and {d2}% discounts respectively. Find the total discount.",
                              money(ans), [money(total), money(mp1 * d1 / 100), money(mp2 * d2 / 100), money(ans * 0.9)],
                              f"Total marked price = Rs {num(mp1 + mp2)}; total paid = Rs {num(total)}; discount = Rs {num(ans)}.",
                              "multi-bill", m, "discount", rng)
            total = mp1 * (1 - d1 / 100) + mp2 * (1 - d2 / 100)
            ans = (mp1 + mp2 - total) / (mp1 + mp2) * 100
            return b.make(f"Two items marked at Rs {num(mp1)} and Rs {num(mp2)} receive discounts of {d1}% and {d2}%. Find the overall discount percentage.",
                          pct(ans), [pct((d1 + d2) / 2), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                          f"Overall discount = (Rs {num(mp1 + mp2)} - Rs {num(total)})/Rs {num(mp1 + mp2)} x 100 = {num(ans)}%.",
                          "multi-bill", m, "overall", rng)
        if diff == "MEDIUM":
            mp = nice_money(rng, 22000, 30000, 1000)
            disc = pick(rng, [20, 25, 30])
            extra = pick(rng, [500, 1000, 1500])
            if m == 0:
                sp = mp * (1 - disc / 100)
                if sp > 15000:
                    sp -= extra
                return b.make(f"A store offers {disc}% off on purchases above Rs 10,000 and an additional Rs {num(extra)} off if the discounted total exceeds Rs 15,000. A customer buys items worth Rs {num(mp)}. Find the final amount paid.",
                              money(sp), [money(mp * (1 - disc / 100)), money(sp + extra), money(sp * 0.9), money(sp * 1.1)],
                              f"Discounted total = Rs {num(mp * (1 - disc / 100))}; additional off = Rs {num(extra) if mp * (1 - disc / 100) > 15000 else 0}; final = Rs {num(sp)}.",
                              "multi-bill", m, "final", rng)
            if m == 1:
                sp = mp * (1 - disc / 100)
                if sp > 15000:
                    sp -= extra
                ans = mp - sp
                return b.make(f"An item marked at Rs {num(mp)} gets {disc}% off, and a further Rs {num(extra)} off applies because the discounted total exceeds Rs 15,000. Find the total discount.",
                              money(ans), [money(mp * disc / 100), money(extra), money(ans * 0.9), money(ans * 1.1)],
                              f"Total discount = Rs {num(mp)} - Rs {num(sp)} = Rs {num(ans)}.", "multi-bill", m, "total-discount", rng)
            sp = mp * (1 - disc / 100)
            if sp > 15000:
                sp -= extra
            ans = (mp - sp) / mp * 100
            return b.make(f"After a {disc}% discount and an additional Rs {num(extra)} off, an item marked at Rs {num(mp)} is sold. Find the effective discount percentage.",
                          pct(ans), [pct(disc), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                          f"Final price = Rs {num(sp)}; effective discount = {num(ans)}%.", "multi-bill", m, "effective", rng)
        # HARD
        mp = nice_money(rng, 30000, 60000, 1000)
        disc = pick(rng, [20, 25, 30])
        extra = pick(rng, [1000, 1500, 2000])
        if m == 0:
            sp = mp * (1 - disc / 100)
            if sp > 15000:
                sp -= extra
            return b.make(f"A festive offer gives {disc}% off on purchases above Rs 10,000 and an additional Rs {num(extra)} off when the discounted amount exceeds Rs 15,000. Find the final payment for goods marked at Rs {num(mp)}.",
                          money(sp), [money(mp * (1 - disc / 100)), money(sp + extra), money(sp * 0.9), money(sp * 1.1)],
                          f"Discounted amount = Rs {num(mp * (1 - disc / 100))}; final payment = Rs {num(sp)}.", "multi-bill", m, "final-hard", rng)
        if m == 1:
            sp = mp * (1 - disc / 100)
            if sp > 15000:
                sp -= extra
            ans = (mp - sp) / mp * 100
            return b.make(f"Goods marked at Rs {num(mp)} receive a {disc}% discount and an additional Rs {num(extra)} off. Find the effective discount percentage.",
                          pct(ans), [pct(disc), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                          f"Final price = Rs {num(sp)}; effective discount = {num(ans)}%.", "multi-bill", m, "effective-hard", rng)
        # bill split across two items with different discounts
        mp1 = mp * 0.6
        mp2 = mp * 0.4
        d1 = pick(rng, [10, 15, 20])
        d2 = pick(rng, [20, 25, 30])
        total = mp1 * (1 - d1 / 100) + mp2 * (1 - d2 / 100)
        ans = (mp - total) / mp * 100
        return b.make(f"A bill of Rs {num(mp)} is split into two items costing 60% and 40% of the bill. The first gets a {d1}% discount and the second a {d2}% discount. Find the overall discount percentage.",
                      pct(ans), [pct((d1 + d2) / 2), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                      f"Overall discount = [1 - 0.6(1 - {d1}/100) - 0.4(1 - {d2}/100)] x 100 = {num(ans)}%.",
                      "multi-bill", m, "split", rng)

    def f8(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        if diff == "EASY":
            d1 = pick(rng, [10, 15, 20])
            d2 = pick(rng, [5, 10, 15])
            if m == 0:
                ans = (1 - (1 - d1 / 100) * (1 - d2 / 100)) * 100
                return b.make(f"Find the single discount equivalent to two successive discounts of {d1}% and {d2}%.",
                              pct(ans), [pct(d1 + d2), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                              f"Equivalent discount = [1 - (1 - {d1}/100)(1 - {d2}/100)] x 100 = {num(ans)}%.",
                              "equivalent-discount", m, "single", rng)
            if m == 1:
                ans = (1 - (1 - d1 / 100) * (1 + d2 / 100)) * 100
                return b.make(f"A price is reduced by {d1}% and then increased by {d2}%. Find the net percentage change.",
                              pct(ans), [pct(-ans), pct(d1 - d2), pct(ans / 2), pct(ans * 2)],
                              f"Net multiplier = (1 - {d1}/100)(1 + {d2}/100); net change = {num(ans)}%.",
                              "equivalent-discount", m, "mixed", rng)
            # two equal discounts equivalent
            ans = (1 - (1 - d1 / 100) ** 2) * 100
            return b.make(f"Two successive discounts of {d1}% each are equivalent to what single discount?",
                          pct(ans), [pct(2 * d1), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                          f"Equivalent discount = [1 - (1 - {d1}/100)^2] x 100 = {num(ans)}%.",
                          "equivalent-discount", m, "equal", rng)
        if diff == "MEDIUM":
            d1 = pick(rng, [10, 15, 20])
            d2 = pick(rng, [5, 10, 15, 20])
            if m == 0:
                ans = (1 - (1 - d1 / 100) * (1 - d2 / 100)) * 100
                return b.make(f"Two successive discounts of {d1}% and {d2}% are given on an article. Find the single equivalent discount.",
                              pct(ans), [pct(d1 + d2), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                              f"Equivalent discount = [1 - (1 - {d1}/100)(1 - {d2}/100)] x 100 = {num(ans)}%.",
                              "equivalent-discount", m, "single-medium", rng)
            if m == 1:
                target = pick(rng, [25, 30])
                ans = (1 - (1 - target / 100) / (1 - d1 / 100)) * 100
                return b.make(f"A single discount of {target}% is equivalent to two successive discounts of {d1}% and x%. Find x.",
                              pct(ans), [pct(ans / 2), pct(ans * 2), pct(target - d1), pct(100 - ans)],
                              f"(1 - {d1}/100)(1 - x/100) = 1 - {target}/100, so x = {num(ans)}%.",
                              "equivalent-discount", m, "missing", rng)
            target = pick(rng, [25, 30])
            ans = (1 - (1 - target / 100) / (1 - d1 / 100)) * 100
            return b.make(f"Two successive discounts, the first {d1}%, are equivalent to a single discount of {target}%. Find the second discount.",
                          pct(ans), [pct(ans / 2), pct(ans * 2), pct(target - d1), pct(100 - ans)],
                          f"Second discount = [1 - (1 - {target}/100)/(1 - {d1}/100)] x 100 = {num(ans)}%.",
                          "equivalent-discount", m, "missing-medium", rng)
        # HARD
        d1 = pick(rng, [10, 15])
        d2 = pick(rng, [5, 10])
        d3 = pick(rng, [5, 10])
        if m == 0:
            ans = (1 - (1 - d1 / 100) * (1 - d2 / 100) * (1 - d3 / 100)) * 100
            return b.make(f"Three successive discounts of {d1}%, {d2}% and {d3}% are equivalent to what single discount?",
                          pct(ans), [pct(d1 + d2 + d3), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                          f"Equivalent discount = [1 - (1 - {d1}/100)(1 - {d2}/100)(1 - {d3}/100)] x 100 = {num(ans)}%.",
                          "equivalent-discount", m, "three", rng)
        if m == 1:
            target = pick(rng, [30, 35])
            ans = (1 - (1 - target / 100) / ((1 - d1 / 100) * (1 - d2 / 100))) * 100
            return b.make(f"A single discount of {target}% is equivalent to three successive discounts of {d1}%, {d2}% and x%. Find x.",
                          pct(ans), [pct(ans / 2), pct(ans * 2), pct(target - d1 - d2), pct(100 - ans)],
                          f"(1 - {d1}/100)(1 - {d2}/100)(1 - x/100) = 1 - {target}/100, so x = {num(ans)}%.",
                          "equivalent-discount", m, "missing-three", rng)
        # two items with equivalent overall discount
        d1 = pick(rng, [10, 20, 25])
        d2 = pick(rng, [5, 10, 15])
        target = (1 - (1 - d1 / 100) * (1 - d2 / 100)) * 100
        return b.make(f"A shopkeeper offers two successive discounts of {d1}% and {d2}%. Find the single discount that would give the same final price.",
                      pct(target), [pct(d1 + d2), pct(target / 2), pct(target * 2), pct(100 - target)],
                      f"Equivalent single discount = {num(target)}%.", "equivalent-discount", m, "same-price", rng)

    return [f1, f2, f3, f4, f5, f6, f7, f8]
