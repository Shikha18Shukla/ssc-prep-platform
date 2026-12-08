"""Profit & Loss question recipes for the PDF-evidenced completion batch."""

from __future__ import annotations

import random

from arithmetic_completion_percentage import (
    Builder, Built, ITEMS, NAMES, PRODUCTS, SHOPS, money, nice_money, num, pct, pick,
)


def profit_loss_families():
    def f1(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        item = ITEMS[(c + m) % len(ITEMS)]
        if diff == "EASY":
            cp = nice_money(rng, 500, 8000, 100)
            rate = pick(rng, [10, 15, 20, 25, 30])
            if m == 0:
                sp = cp * (1 + rate / 100)
                ans = sp - cp
                return b.make(f"A shopkeeper buys {item} for Rs {num(cp)} and sells it for Rs {num(sp)}. Find the profit.",
                              money(ans), [money(sp), money(ans * 1.2), money(ans * 0.8), money(cp * rate / 100 + 50)],
                              f"Profit = SP - CP = {num(sp)} - {num(cp)} = Rs {num(ans)}.", "basic-pl", m, "profit", rng)
            if m == 1:
                sp = cp * (1 - rate / 100)
                ans = cp - sp
                return b.make(f"A shopkeeper buys {item} for Rs {num(cp)} and sells it for Rs {num(sp)}. Find the loss.",
                              money(ans), [money(sp), money(ans * 1.2), money(ans * 0.8), money(cp * rate / 100 + 50)],
                              f"Loss = CP - SP = {num(cp)} - {num(sp)} = Rs {num(ans)}.", "basic-pl", m, "loss", rng)
            sp = cp * (1 + rate / 100)
            ans = rate
            return b.make(f"The cost price of {item} is Rs {num(cp)} and its selling price is Rs {num(sp)}. Find the profit percentage.",
                          pct(ans), [pct(rate / 2), pct(rate * 2), pct(100 - rate), pct(rate + 5)],
                          f"Profit = {num(sp - cp)}; profit % = {num(sp - cp)}/{num(cp)} x 100 = {rate}%.",
                          "basic-pl", m, "profit-percent", rng)
        if diff == "MEDIUM":
            cp = nice_money(rng, 1000, 12000, 100)
            rate = pick(rng, [12, 15, 20, 25])
            if m == 0:
                sp = cp * (1 - rate / 100)
                return b.make(f"An article costing Rs {num(cp)} is sold at a loss of {rate}%. Find its selling price.",
                              money(sp), [money(cp * (1 + rate / 100)), money(cp - rate), money(sp * 0.9), money(sp * 1.1)],
                              f"SP = CP x (1 - {rate}/100) = Rs {num(sp)}.", "basic-pl", m, "find-sp", rng)
            if m == 1:
                sp = cp * (1 + rate / 100)
                return b.make(f"An article is sold for Rs {num(sp)} at a profit of {rate}%. Find its cost price.",
                              money(cp), [money(sp), money(cp * 0.9), money(cp * 1.1), money(sp - cp)],
                              f"CP = SP x 100/(100 + {rate}) = Rs {num(cp)}.", "basic-pl", m, "find-cp", rng)
            sp = cp * (1 - rate / 100)
            ans = (cp - sp) / cp * 100
            return b.make(f"An article bought for Rs {num(cp)} is sold for Rs {num(sp)}. Find the loss percentage.",
                          pct(ans), [pct(ans / 2), pct(ans * 2), pct(100 - ans), pct(ans + 3)],
                          f"Loss % = {num(cp - sp)}/{num(cp)} x 100 = {num(ans)}%.", "basic-pl", m, "loss-percent", rng)
        # HARD
        cp = nice_money(rng, 2000, 20000, 500)
        rate = pick(rng, [10, 12, 15, 20])
        if m == 0:
            sp1 = cp * (1 - rate / 100)
            sp2 = cp * (1 + rate / 100)
            ans = sp2 - sp1
            return b.make(f"An article sold for Rs {num(sp1)} gives a loss of {rate}%. How much more would it fetch if sold at a profit of {rate}%?",
                          money(ans), [money(cp), money(ans * 0.9), money(ans * 1.1), money(sp1 * rate / 100)],
                          f"CP = {num(sp1)} x 100/(100 - {rate}) = Rs {num(cp)}; required SP = Rs {num(sp2)}; difference = Rs {num(ans)}.",
                          "basic-pl", m, "loss-to-profit", rng)
        if m == 1:
            sp = cp * (1 + rate / 100)
            ans = sp * 100 / (100 + rate)
            return b.make(f"A trader sells an article for Rs {num(sp)} and earns a profit of {rate}%. Find the cost price.",
                          money(ans), [money(sp), money(ans * 0.9), money(ans * 1.1), money(sp - ans)],
                          f"CP = {num(sp)} x 100/(100 + {rate}) = Rs {num(ans)}.", "basic-pl", m, "cp-hard", rng)
        rate1 = pick(rng, [10, 15, 20])
        rate2 = pick(rng, [20, 25, 30])
        ans = ((100 + rate1) / (100 - rate2) - 1) * 100
        return b.make(f"An article is sold at a profit of {rate1}% instead of a loss of {rate2}%. If the selling price is higher by Rs {num(cp * (rate1 + rate2) / 100)}, find the cost price.",
                      money(cp), [money(cp * 0.9), money(cp * 1.1), money(cp * (rate1 + rate2) / 100), money(cp * 2)],
                      f"Difference in SP = CP x ({rate1} + {rate2})/100, so CP = Rs {num(cp)}.", "basic-pl", m, "swing", rng)

    def f2(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        if diff == "EASY":
            cp = nice_money(rng, 800, 6000, 100)
            rate = pick(rng, [10, 20, 25, 50])
            if m == 0:
                sp = cp * (1 + rate / 100)
                return b.make(f"By selling an article for Rs {num(sp)}, a trader gains {rate}%. Find the cost price.",
                              money(cp), [money(sp), money(cp * 0.9), money(cp * 1.1), money(sp - cp)],
                              f"CP = {num(sp)} x 100/(100 + {rate}) = Rs {num(cp)}.", "find-cp-sp", m, "profit", rng)
            if m == 1:
                sp = cp * (1 - rate / 100)
                return b.make(f"By selling an article for Rs {num(sp)}, a trader loses {rate}%. Find the cost price.",
                              money(cp), [money(sp), money(cp * 0.9), money(cp * 1.1), money(sp + cp * rate / 100)],
                              f"CP = {num(sp)} x 100/(100 - {rate}) = Rs {num(cp)}.", "find-cp-sp", m, "loss", rng)
            sp = cp * (1 + rate / 100)
            return b.make(f"A trader buys an article for Rs {num(cp)}. At what price should he sell it to gain {rate}%?",
                          money(sp), [money(cp), money(cp * (1 - rate / 100)), money(sp * 0.9), money(sp * 1.1)],
                          f"Required SP = {num(cp)} x (1 + {rate}/100) = Rs {num(sp)}.", "find-cp-sp", m, "find-sp", rng)
        if diff == "MEDIUM":
            cp = nice_money(rng, 1000, 15000, 500)
            rate = pick(rng, [10, 15, 20, 25])
            if m == 0:
                sp = cp * (1 + rate / 100)
                target = sp * (1 + 10 / 100)
                ans = target - sp
                return b.make(f"An article bought for Rs {num(cp)} is sold at a profit of {rate}%. By how much should the selling price be increased to raise it by another 10%?",
                              money(ans), [money(sp), money(ans * 0.9), money(ans * 1.1), money(cp * 0.1)],
                              f"SP = Rs {num(sp)}; increased SP = Rs {num(target)}; difference = Rs {num(ans)}.",
                              "find-cp-sp", m, "target", rng)
            if m == 1:
                sp = cp * (1 - rate / 100)
                ans = sp * 100 / (100 - rate)
                return b.make(f"An article sold for Rs {num(sp)} gives a loss of {rate}%. Find the cost price.",
                              money(ans), [money(sp), money(ans * 0.9), money(ans * 1.1), money(sp + ans * rate / 100)],
                              f"CP = {num(sp)} x 100/(100 - {rate}) = Rs {num(ans)}.", "find-cp-sp", m, "loss-cp", rng)
            sp = cp * (1 + rate / 100)
            ans = sp - cp
            return b.make(f"An article is sold for Rs {num(sp)}, earning a profit of {rate}%. Find the profit amount.",
                          money(ans), [money(cp), money(ans * 1.2), money(ans * 0.8), money(sp * rate / 100)],
                          f"CP = {num(sp)} x 100/(100 + {rate}) = Rs {num(cp)}; profit = Rs {num(ans)}.",
                          "find-cp-sp", m, "profit-amount", rng)
        # HARD
        cp = nice_money(rng, 2000, 30000, 1000)
        rate = pick(rng, [10, 15, 20, 25])
        if m == 0:
            sp = cp * (1 - rate / 100)
            target = cp * (1 + rate / 100)
            ans = target - sp
            return b.make(f"An article sold at a loss of {rate}% fetches Rs {num(sp)}. What should be the selling price to earn a profit of {rate}%?",
                          money(target), [money(sp), money(ans), money(target * 0.9), money(target * 1.1)],
                          f"CP = {num(sp)} x 100/(100 - {rate}) = Rs {num(cp)}; required SP = Rs {num(target)}.",
                          "find-cp-sp", m, "reverse-target", rng)
        if m == 1:
            sp = cp * (1 + rate / 100)
            ans = sp * 100 / (100 + rate)
            return b.make(f"After selling an article for Rs {num(sp)}, a trader's profit is {rate}% of the cost price. Find the cost price.",
                          money(ans), [money(sp), money(ans * 0.9), money(ans * 1.1), money(sp - ans)],
                          f"CP = {num(sp)} x 100/(100 + {rate}) = Rs {num(ans)}.", "find-cp-sp", m, "cp-hard", rng)
        rate1 = pick(rng, [10, 15, 20])
        rate2 = pick(rng, [20, 25, 30])
        sp1 = cp * (1 + rate1 / 100)
        sp2 = cp * (1 - rate2 / 100)
        ans = (sp1 + sp2) / 2
        return b.make(f"The profit on an article sold for Rs {num(sp1)} equals the loss on the same article sold for Rs {num(sp2)}. Find the cost price.",
                      money(ans), [money(ans * 0.9), money(ans * 1.1), money(cp), money(sp1 - sp2)],
                      f"CP is midway between the two selling prices: ({num(sp1)} + {num(sp2)})/2 = Rs {num(ans)}.",
                      "find-cp-sp", m, "equal", rng)

    def f3(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        item = ITEMS[(c * 2 + m) % len(ITEMS)]
        if diff == "EASY":
            cp = nice_money(rng, 500, 6000, 100)
            mark = pick(rng, [20, 25, 40, 50, 60])
            disc = pick(rng, [5, 10, 15])
            if m == 0:
                mp = cp * (1 + mark / 100)
                sp = mp * (1 - disc / 100)
                ans = sp - cp
                return b.make(f"A shopkeeper marks {item} {mark}% above its cost of Rs {num(cp)} and gives a {disc}% discount. Find the profit.",
                              money(ans), [money(sp), money(ans * 1.2), money(ans * 0.8), money(mp - cp)],
                              f"MP = Rs {num(mp)}; SP = Rs {num(sp)}; profit = Rs {num(ans)}.", "markup-discount", m, "profit", rng)
            if m == 1:
                mp = cp * (1 + mark / 100)
                sp = mp * (1 - disc / 100)
                ans = sp - cp
                return b.make(f"An article with cost price Rs {num(cp)} is marked {mark}% above cost and sold after a {disc}% discount. Find the selling price.",
                              money(sp), [money(mp), money(cp), money(sp * 0.9), money(sp * 1.1)],
                              f"MP = Rs {num(mp)}; SP = {num(mp)} x (1 - {disc}/100) = Rs {num(sp)}.", "markup-discount", m, "sp", rng)
            mp = cp * (1 + mark / 100)
            sp = mp * (1 - disc / 100)
            ans = (sp - cp) / cp * 100
            return b.make(f"A trader marks an article {mark}% above cost and allows a {disc}% discount. Find the profit percentage.",
                          pct(ans), [pct(mark - disc), pct(ans + 5), pct(ans - 5), pct(mark)],
                          f"Profit % = [({num(1 + mark / 100)})({num(1 - disc / 100)}) - 1] x 100 = {num(ans)}%.",
                          "markup-discount", m, "percent", rng)
        if diff == "MEDIUM":
            cp = nice_money(rng, 1000, 12000, 500)
            mark = pick(rng, [30, 40, 50, 60])
            disc = pick(rng, [10, 15, 20])
            if m == 0:
                sp = cp * (1 + mark / 100) * (1 - disc / 100)
                ans = sp - cp
                return b.make(f"A shopkeeper marks an article {mark}% above cost and gives a {disc}% discount. If the cost price is Rs {num(cp)}, find the profit.",
                              money(ans), [money(sp), money(ans * 0.9), money(ans * 1.1), money(cp * mark / 100)],
                              f"SP = {num(cp)} x (1 + {mark}/100)(1 - {disc}/100) = Rs {num(sp)}; profit = Rs {num(ans)}.",
                              "markup-discount", m, "profit-medium", rng)
            if m == 1:
                mp = cp * (1 + mark / 100)
                sp = mp * (1 - disc / 100)
                ans = sp / (1 + 0.1)
                return b.make(f"An article is marked at Rs {num(mp)} and sold after a {disc}% discount at a profit of 10%. Find the cost price.",
                              money(ans), [money(mp), money(ans * 0.9), money(ans * 1.1), money(sp - ans)],
                              f"SP = Rs {num(sp)}; CP = {num(sp)} x 100/110 = Rs {num(ans)}.", "markup-discount", m, "cp-medium", rng)
            mp = cp * (1 + mark / 100)
            sp = mp * (1 - disc / 100)
            ans = (sp - cp) / cp * 100
            return b.make(f"A trader marks an article {mark}% above cost and gives a {disc}% discount. Find the profit percentage.",
                          pct(ans), [pct(mark - disc), pct(ans + 4), pct(ans - 4), pct(mark)],
                          f"Profit % = [(1 + {mark}/100)(1 - {disc}/100) - 1] x 100 = {num(ans)}%.",
                          "markup-discount", m, "percent-medium", rng)
        # HARD
        if m == 0:
            mark = pick(rng, [40, 50, 60, 80])
            disc = pick(rng, [10, 15, 20, 25])
            profit = pick(rng, [100, 120, 150, 200, 300])
            cp = profit / ((1 + mark / 100) * (1 - disc / 100) - 1)
            return b.make(f"A trader marks an article {mark}% above cost and gives a {disc}% discount. If he earns a profit of Rs {num(profit)}, find the cost price.",
                          money(cp), [money(cp * 0.9), money(cp * 1.1), money(profit), money(cp + profit)],
                          f"Profit factor = (1 + {mark}/100)(1 - {disc}/100) - 1; CP = {num(profit)} / factor = Rs {num(cp)}.",
                          "markup-discount", m, "cp-hard", rng)
        if m == 1:
            mark = pick(rng, [40, 50, 60, 80])
            disc = pick(rng, [10, 15, 20, 25])
            cp = nice_money(rng, 1000, 10000, 500)
            profit = cp * ((1 + mark / 100) * (1 - disc / 100) - 1)
            sp = cp + profit
            return b.make(f"A shopkeeper marks an article {mark}% above cost and gives a {disc}% discount. If he earns a profit of Rs {num(profit)}, find the selling price.",
                          money(sp), [money(cp), money(profit), money(sp * 0.9), money(sp * 1.1)],
                          f"CP = {num(profit)} / [(1 + {mark}/100)(1 - {disc}/100) - 1] = Rs {num(cp)}; SP = Rs {num(sp)}.",
                          "markup-discount", m, "sp-hard", rng)
        mark = pick(rng, [40, 50, 60, 80])
        disc = pick(rng, [10, 15, 20, 25])
        cp = nice_money(rng, 1000, 10000, 500)
        actual = ((1 + mark / 100) * (1 - disc / 100) - 1) * 100
        return b.make(f"A trader marks an article {mark}% above cost and gives a {disc}% discount. If the cost price is Rs {num(cp)}, find the profit percentage.",
                      pct(actual), [pct(mark - disc), pct(actual + 5), pct(actual - 5), pct(mark)],
                      f"Profit % = [(1 + {mark}/100)(1 - {disc}/100) - 1] x 100 = {num(actual)}%.",
                      "markup-discount", m, "percent-hard", rng)

    def f4(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        item = ITEMS[(c + 2 * m) % len(ITEMS)]
        if diff == "EASY":
            cp = nice_money(rng, 500, 6000, 100)
            expense = nice_money(rng, 50, 800, 50)
            rate = pick(rng, [10, 20, 25])
            if m == 0:
                total = cp + expense
                sp = total * (1 + rate / 100)
                ans = sp - total
                return b.make(f"A trader buys {item} for Rs {num(cp)} and spends Rs {num(expense)} on transport. He sells it at a {rate}% profit on total cost. Find the profit.",
                              money(ans), [money(sp), money(ans * 0.9), money(ans * 1.1), money(cp * rate / 100)],
                              f"Total cost = Rs {num(total)}; profit = {rate}% of {num(total)} = Rs {num(ans)}.",
                              "overhead", m, "profit", rng)
            if m == 1:
                total = cp + expense
                sp = total * (1 + rate / 100)
                return b.make(f"A shopkeeper buys an article for Rs {num(cp)}, spends Rs {num(expense)} on repairs, and sells it at a {rate}% profit on total cost. Find the selling price.",
                              money(sp), [money(cp), money(total), money(sp * 0.9), money(sp * 1.1)],
                              f"Total cost = Rs {num(total)}; SP = Rs {num(sp)}.", "overhead", m, "sp", rng)
            total = cp + expense
            sp = total * (1 + rate / 100)
            ans = (sp - total) / total * 100
            return b.make(f"An article bought for Rs {num(cp)} with Rs {num(expense)} overhead is sold for Rs {num(sp)}. Find the profit percentage on total cost.",
                          pct(ans), [pct(rate / 2), pct(rate * 2), pct(100 - rate), pct(rate + 5)],
                          f"Total cost = Rs {num(total)}; profit % = {num(sp - total)}/{num(total)} x 100 = {rate}%.",
                          "overhead", m, "percent", rng)
        if diff == "MEDIUM":
            cp = nice_money(rng, 2000, 15000, 500)
            expense = nice_money(rng, 100, 2000, 100)
            rate = pick(rng, [10, 15, 20, 25])
            if m == 0:
                total = cp + expense
                sp = total * (1 + rate / 100)
                ans = sp - cp
                return b.make(f"A trader buys goods for Rs {num(cp)} and pays Rs {num(expense)} carriage. He sells the goods at a {rate}% profit on total outlay. Find his gross profit over the purchase price.",
                              money(ans), [money(sp - total), money(sp), money(ans * 0.9), money(ans * 1.1)],
                              f"Total outlay = Rs {num(total)}; SP = Rs {num(sp)}; SP - purchase price = Rs {num(ans)}.",
                              "overhead", m, "gross", rng)
            if m == 1:
                total = cp + expense
                sp = total * (1 + rate / 100)
                ans = sp
                return b.make(f"Goods bought for Rs {num(cp)} incur Rs {num(expense)} freight. At what price should they be sold to earn {rate}% on the total outlay?",
                              money(ans), [money(total), money(cp * (1 + rate / 100)), money(ans * 0.9), money(ans * 1.1)],
                              f"Total outlay = Rs {num(total)}; required SP = Rs {num(ans)}.", "overhead", m, "target-sp", rng)
            total = cp + expense
            sp = total * (1 - rate / 100)
            return b.make(f"An article bought for Rs {num(cp)} with Rs {num(expense)} overhead is sold for Rs {num(sp)}. Find the loss percentage on total cost.",
                          pct(rate), [pct(rate / 2), pct(rate * 2), pct(100 - rate), pct(rate + 4)],
                          f"Total cost = Rs {num(total)}; loss % = {rate}%.", "overhead", m, "loss", rng)
        # HARD
        cp = nice_money(rng, 5000, 30000, 1000)
        expense_pct = pick(rng, [5, 8, 10, 12])
        rate = pick(rng, [10, 15, 20, 25])
        if m == 0:
            total = cp * (1 + expense_pct / 100)
            sp = total * (1 + rate / 100)
            ans = sp - cp
            return b.make(f"A trader buys an article for Rs {num(cp)}, spends {expense_pct}% of its cost on transport, and sells it at a {rate}% profit on total cost. Find the total profit over the purchase price.",
                          money(ans), [money(sp - total), money(sp), money(ans * 0.9), money(ans * 1.1)],
                          f"Total cost = Rs {num(total)}; SP = Rs {num(sp)}; profit over purchase price = Rs {num(ans)}.",
                          "overhead", m, "total-profit", rng)
        if m == 1:
            total = cp * (1 + expense_pct / 100)
            sp = total * (1 + rate / 100)
            return b.make(f"An article bought for Rs {num(cp)} incurs transport of {expense_pct}% of cost. At what price should it be sold to gain {rate}% on the total cost?",
                          money(sp), [money(cp * (1 + rate / 100)), money(total), money(sp * 0.9), money(sp * 1.1)],
                          f"Total cost = Rs {num(total)}; required SP = Rs {num(sp)}.", "overhead", m, "target", rng)
        total = cp * (1 + expense_pct / 100)
        sp = total * (1 - rate / 100)
        ans = (total - sp) / total * 100
        return b.make(f"An article bought for Rs {num(cp)} with transport equal to {expense_pct}% of cost is sold for Rs {num(sp)}. Find the loss percentage on total cost.",
                      pct(ans), [pct(ans / 2), pct(ans * 2), pct(100 - ans), pct(ans + 3)],
                      f"Total cost = Rs {num(total)}; loss % = {num(ans)}%.", "overhead", m, "loss-hard", rng)

    def f5(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        if diff == "EASY":
            n = pick(rng, [10, 20, 25, 40, 50])
            cp_each = nice_money(rng, 20, 500, 10)
            rate = pick(rng, [10, 20, 25])
            if m == 0:
                cp = n * cp_each
                sp = cp * (1 + rate / 100)
                return b.make(f"A trader buys {n} identical items at Rs {num(cp_each)} each and sells all of them for Rs {num(sp)}. Find the profit.",
                              money(sp - cp), [money(cp), money((sp - cp) * 0.9), money((sp - cp) * 1.1), money(sp)],
                              f"Total CP = Rs {num(cp)}; profit = Rs {num(sp - cp)}.", "multi-item", m, "total-profit", rng)
            if m == 1:
                cp = n * cp_each
                sp = cp * (1 - rate / 100)
                return b.make(f"A shopkeeper buys {n} articles at Rs {num(cp_each)} each and sells the lot for Rs {num(sp)}. Find the loss percentage.",
                              pct(rate), [pct(rate / 2), pct(rate * 2), pct(100 - rate), pct(rate + 5)],
                              f"Total CP = Rs {num(cp)}; loss % = {rate}%.", "multi-item", m, "loss-percent", rng)
            cp = n * cp_each
            sp = cp * (1 + rate / 100)
            return b.make(f"The cost of {n} articles is Rs {num(cp)}. At what price per article should they be sold to gain {rate}% overall?",
                          money(sp / n), [money(cp_each), money(sp / n * 0.9), money(sp / n * 1.1), money(sp)],
                          f"Total SP = Rs {num(sp)}; price per article = Rs {num(sp / n)}.", "multi-item", m, "unit-sp", rng)
        if diff == "MEDIUM":
            n1 = pick(rng, [20, 30, 40, 50])
            n2 = pick(rng, [10, 20, 30, 40])
            p1 = pick(rng, [10, 15, 20])
            p2 = pick(rng, [5, 10, 15])
            cp1 = nice_money(rng, 100, 500, 10)
            cp2 = nice_money(rng, 100, 500, 10)
            if m == 0:
                total_cp = n1 * cp1 + n2 * cp2
                total_sp = n1 * cp1 * (1 + p1 / 100) + n2 * cp2 * (1 - p2 / 100)
                ans = total_sp - total_cp
                return b.make(f"A trader buys {n1} items at Rs {num(cp1)} each and {n2} items at Rs {num(cp2)} each. He sells the first lot at a {p1}% profit and the second at a {p2}% loss. Find his overall profit or loss.",
                              money(abs(ans)), [money(total_cp), money(total_sp), money(abs(ans) * 0.9), money(abs(ans) * 1.1)],
                              f"Total CP = Rs {num(total_cp)}; total SP = Rs {num(total_sp)}; {'profit' if ans >= 0 else 'loss'} = Rs {num(abs(ans))}.",
                              "multi-item", m, "two-lots", rng)
            if m == 1:
                total_cp = n1 * cp1 + n2 * cp2
                total_sp = n1 * cp1 * (1 + p1 / 100) + n2 * cp2 * (1 + p2 / 100)
                ans = (total_sp - total_cp) / total_cp * 100
                return b.make(f"Two lots costing Rs {num(n1 * cp1)} and Rs {num(n2 * cp2)} are sold at profits of {p1}% and {p2}% respectively. Find the overall profit percentage.",
                              pct(ans), [pct((p1 + p2) / 2), pct(ans + 2), pct(ans - 2), pct(p1)],
                              f"Total CP = Rs {num(total_cp)}; total SP = Rs {num(total_sp)}; overall profit = {num(ans)}%.",
                              "multi-item", m, "overall-percent", rng)
            # weighted average loss/profit
            w1 = pick(rng, [2, 3, 4])
            w2 = pick(rng, [1, 2, 3])
            if w1 == w2:
                w1 += 1
            p1 = pick(rng, [20, 25, 30])
            p2 = pick(rng, [10, 15, 20])
            ans = (w1 * p1 - w2 * p2) / (w1 + w2)
            return b.make(f"Two varieties of an item are mixed in the ratio {w1}:{w2}. The first is sold at a {p1}% profit and the second at a {p2}% loss. Find the overall profit or loss percentage.",
                          pct(ans), [pct((p1 - p2) / 2), pct(ans + 2), pct(ans - 2), pct(p1 - p2)],
                          f"Weighted result = ({w1} x {p1} - {w2} x {p2})/({w1} + {w2}) = {num(ans)}%.",
                          "multi-item", m, "weighted", rng)
        # HARD
        n = pick(rng, [40, 50, 60, 100])
        cp_each = nice_money(rng, 50, 500, 10)
        damaged = pick(rng, [5, 8, 10, 12, 15])
        rate = pick(rng, [15, 20, 25, 30])
        if m == 0:
            total_cp = n * cp_each
            remaining = n - damaged
            sp_each = total_cp * (1 + rate / 100) / remaining
            return b.make(f"A trader buys {n} articles at Rs {num(cp_each)} each. {damaged} articles are damaged and cannot be sold. At what price per article must he sell the rest to earn a {rate}% overall profit?",
                          money(sp_each), [money(cp_each), money(cp_each * (1 + rate / 100)), money(sp_each * 0.9), money(sp_each * 1.1)],
                          f"Total CP = Rs {num(total_cp)}; required revenue = Rs {num(total_cp * (1 + rate / 100))}; price = that/{remaining} = Rs {num(sp_each)}.",
                          "multi-item", m, "damaged", rng)
        if m == 1:
            total_cp = n * cp_each
            remaining = n - damaged
            sp_each = total_cp * (1 + rate / 100) / remaining
            return b.make(f"{n} articles bought at Rs {num(cp_each)} each include {damaged} unsellable pieces. If the rest are sold at Rs {num(sp_each)} each, find the overall profit percentage.",
                          pct(rate), [pct(rate / 2), pct(rate * 2), pct(100 - rate), pct(rate + 5)],
                          f"Revenue = {remaining} x {num(sp_each)} = Rs {num(total_cp * (1 + rate / 100))}; profit = {rate}%.",
                          "multi-item", m, "damaged-percent", rng)
        # two items same SP, one profit one loss
        sp = nice_money(rng, 500, 5000, 100)
        rate = pick(rng, [10, 20, 25])
        cp1 = sp / (1 + rate / 100)
        cp2 = sp / (1 - rate / 100)
        ans = (cp1 + cp2) - 2 * sp
        return b.make(f"Two articles are sold for Rs {num(sp)} each. One is sold at a {rate}% profit and the other at a {rate}% loss. Find the net loss.",
                      money(ans), [money(ans * 0.5), money(ans * 1.5), money(sp * rate / 100), money(sp)],
                      f"CPs are Rs {num(cp1)} and Rs {num(cp2)}; total CP = Rs {num(cp1 + cp2)}; loss = Rs {num(ans)}.",
                      "multi-item", m, "same-sp", rng)

    def f6(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        if diff == "EASY":
            true_wt = 1000
            false_wt = pick(rng, [800, 850, 900, 950])
            rate = pick(rng, [5, 10, 15, 20])
            if m == 0:
                ans = true_wt / false_wt * 100 - 100
                return b.make(f"A shopkeeper uses a weight of {false_wt} g instead of 1 kg. If he sells at the cost price, find his profit percentage.",
                              pct(ans), [pct(false_wt / 10), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                              f"Profit % = (1000/{false_wt} - 1) x 100 = {num(ans)}%.", "false-weight", m, "plain", rng)
            if m == 1:
                ans = (true_wt - false_wt) / false_wt * 100
                return b.make(f"A trader gives only {false_wt} g for every 1 kg. What is the percentage gain on the actual quantity sold?",
                              pct(ans), [pct((1000 - false_wt) / 10), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                              f"Gain % = (1000 - {false_wt})/{false_wt} x 100 = {num(ans)}%.", "false-weight", m, "gain", rng)
            ans = true_wt / false_wt * 100 - 100
            return b.make(f"By using a {false_wt} g weight in place of 1 kg, a shopkeeper sells goods at cost price. Find the effective profit percentage.",
                          pct(ans), [pct(ans / 2), pct(ans * 1.5), pct(100 - ans), pct(false_wt / 10)],
                          f"Effective profit = (1000/{false_wt} - 1) x 100 = {num(ans)}%.", "false-weight", m, "effective", rng)
        if diff == "MEDIUM":
            false_wt = pick(rng, [800, 850, 900, 950])
            profit = pick(rng, [5, 10, 15, 20])
            if m == 0:
                ans = (1000 * (1 + profit / 100) / false_wt - 1) * 100
                return b.make(f"A shopkeeper claims a profit of {profit}% but uses a {false_wt} g weight for 1 kg. Find his actual profit percentage.",
                              pct(ans), [pct(profit), pct(ans / 2), pct(ans * 1.2), pct(100 - ans)],
                              f"Actual profit = [1000(1 + {profit}/100)/{false_wt} - 1] x 100 = {num(ans)}%.",
                              "false-weight", m, "claim", rng)
            if m == 1:
                ans = (1000 - false_wt) / false_wt * 100
                return b.make(f"A trader sells goods at cost price but uses a {false_wt} g weight for 1 kg. Find the gain percentage.",
                              pct(ans), [pct(ans / 2), pct(ans * 2), pct(100 - ans), pct(false_wt / 10)],
                              f"Gain % = (1000 - {false_wt})/{false_wt} x 100 = {num(ans)}%.", "false-weight", m, "cost-price", rng)
            loss = pick(rng, [5, 10, 15])
            ans = 1000 * (1 - loss / 100) / false_wt * 100 - 100
            return b.make(f"A trader sells at a {loss}% loss but uses a {false_wt} g weight for 1 kg. Find his actual profit or loss percentage.",
                          pct(ans), [pct(-ans), pct(ans / 2), pct(ans * 1.2), pct(loss)],
                          f"Actual result = [1000(1 - {loss}/100)/{false_wt} - 1] x 100 = {num(ans)}%.", "false-weight", m, "loss", rng)
        # HARD
        false_wt = pick(rng, [800, 850, 900, 950])
        profit = pick(rng, [10, 15, 20])
        disc = pick(rng, [5, 10])
        if m == 0:
            ans = (1000 * (1 + profit / 100) * (1 - disc / 100) / false_wt - 1) * 100
            return b.make(f"A shopkeeper marks his goods {profit}% above cost, gives a {disc}% discount, and uses a {false_wt} g weight for 1 kg. Find his actual profit percentage.",
                          pct(ans), [pct(profit - disc), pct(ans / 2), pct(ans * 1.2), pct(100 - ans)],
                          f"Actual profit = [1000(1 + {profit}/100)(1 - {disc}/100)/{false_wt} - 1] x 100 = {num(ans)}%.",
                          "false-weight", m, "markup-discount", rng)
        if m == 1:
            ans = 1000 * (1 + profit / 100) / false_wt * 100 - 100
            return b.make(f"A trader marks goods {profit}% above cost and uses a {false_wt} g weight for 1 kg while selling at the marked price. Find his actual profit percentage.",
                          pct(ans), [pct(profit), pct(ans / 2), pct(ans * 1.2), pct(100 - ans)],
                          f"Actual profit = [1000(1 + {profit}/100)/{false_wt} - 1] x 100 = {num(ans)}%.",
                          "false-weight", m, "marked-price", rng)
        # find false weight given actual profit
        actual = pick(rng, [20, 25, 30, 35, 40])
        ans = 1000 * 100 / (100 + actual)
        return b.make(f"A shopkeeper sells at cost price but uses a false weight, earning an actual profit of {actual}%. What weight does he give in place of 1 kg?",
                      f"{num(ans)} g", [f"{num(ans * 0.9)} g", f"{num(ans * 1.1)} g", f"{num(1000 - ans)} g", f"{num(ans / 2)} g"],
                      f"False weight = 1000 x 100/(100 + {actual}) = {num(ans)} g.", "false-weight", m, "find-weight", rng)

    def f7(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        if diff == "EASY":
            n = pick(rng, [3, 4, 5, 6])
            free = pick(rng, [1, 2])
            cp = nice_money(rng, 100, 500, 10)
            if m == 0:
                ans = free / (n + free) * 100
                return b.make(f"A shopkeeper offers 'Buy {n}, get {free} free'. Find the effective discount percentage.",
                              pct(ans), [pct(free / n * 100), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                              f"Effective discount = {free}/({n} + {free}) x 100 = {num(ans)}%.", "free-items", m, "discount", rng)
            if m == 1:
                total_cp = (n + free) * cp
                revenue = n * cp
                ans = (total_cp - revenue) / total_cp * 100
                return b.make(f"A trader offers 'Buy {n}, get {free} free'. If each item costs him Rs {num(cp)}, find his loss percentage when he sells at cost price.",
                              pct(ans), [pct(free / n * 100), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                              f"Cost of {n + free} items = Rs {num(total_cp)}; revenue = Rs {num(revenue)}; loss = {num(ans)}%.",
                              "free-items", m, "loss", rng)
            total_cp = (n + free) * cp
            revenue = n * cp
            return b.make(f"A shopkeeper gives {free} items free with every {n} sold. If the cost of each item is Rs {num(cp)} and he sells at cost price, find the effective loss percentage.",
                          pct((total_cp - revenue) / total_cp * 100),
                          [pct(free / (n + free) * 50), pct(free / n * 100), pct(100 - free / (n + free) * 100), pct(free / (n + free) * 200)],
                          f"Loss % = {free}/({n} + {free}) x 100 = {num(free / (n + free) * 100)}%.",
                          "free-items", m, "loss-percent", rng)
        if diff == "MEDIUM":
            n = pick(rng, [4, 5, 8, 10])
            free = pick(rng, [1, 2])
            cp = nice_money(rng, 100, 800, 10)
            if m == 0:
                total_cp = (n + free) * cp
                revenue = n * cp
                ans = (total_cp - revenue) / total_cp * 100
                return b.make(f"A shopkeeper runs a 'Buy {n}, get {free} free' scheme. If each item costs Rs {num(cp)} and the selling price is the cost price, find the loss percentage.",
                              pct(ans), [pct(free / n * 100), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                              f"Loss % = {free}/({n} + {free}) x 100 = {num(ans)}%.", "free-items", m, "loss", rng)
            if m == 1:
                total_cp = (n + free) * cp
                revenue = n * cp
                return b.make(f"Under a 'Buy {n}, get {free} free' offer, a trader sells {n + free} items but receives payment for only {n}. If each item costs Rs {num(cp)}, find the total loss.",
                              money(total_cp - revenue), [money(revenue), money(total_cp), money(cp * free), money(cp * n)],
                              f"Cost = Rs {num(total_cp)}; revenue = Rs {num(revenue)}; loss = Rs {num(total_cp - revenue)}.",
                              "free-items", m, "total-loss", rng)
            # required price to avoid loss
            total_cp = (n + free) * cp
            ans = total_cp / n
            return b.make(f"A trader offers {free} items free with every {n} sold. If each item costs him Rs {num(cp)}, at what price per paid item should he sell to break even?",
                          money(ans), [money(cp), money(ans * 0.9), money(ans * 1.1), money(total_cp)],
                          f"Total cost = Rs {num(total_cp)}; required price per paid item = Rs {num(ans)}.", "free-items", m, "break-even", rng)
        # HARD
        n = pick(rng, [3, 4, 5])
        free = pick(rng, [1, 2])
        profit = pick(rng, [10, 20, 25])
        cp = nice_money(rng, 100, 500, 10)
        if m == 0:
            total_cp = (n + free) * cp
            target = total_cp * (1 + profit / 100)
            ans = target / n
            return b.make(f"A shopkeeper offers 'Buy {n}, get {free} free'. If each item costs Rs {num(cp)}, at what price per paid item should he sell to earn a {profit}% profit on total cost?",
                          money(ans), [money(cp * (1 + profit / 100)), money(ans * 0.9), money(ans * 1.1), money(total_cp / n)],
                          f"Total cost = Rs {num(total_cp)}; target revenue = Rs {num(target)}; price per paid item = Rs {num(ans)}.",
                          "free-items", m, "target", rng)
        if m == 1:
            total_cp = (n + free) * cp
            target = total_cp * (1 + profit / 100)
            ans = target / n
            return b.make(f"Under a 'Buy {n}, get {free} free' scheme, the cost of each item is Rs {num(cp)}. If the trader wants a {profit}% profit, find the selling price of each paid item.",
                          money(ans), [money(cp), money(ans * 0.9), money(ans * 1.1), money(target)],
                          f"Total cost = Rs {num(total_cp)}; required revenue = Rs {num(target)}; price per paid item = Rs {num(ans)}.",
                          "free-items", m, "selling-price", rng)
        # equivalent discount
        total_cp = (n + free) * cp
        revenue = n * cp
        ans = (1 - revenue / total_cp) * 100
        return b.make(f"A trader offers {free} items free with every {n} sold. Find the effective discount percentage.",
                      pct(ans), [pct(free / n * 100), pct(ans / 2), pct(ans * 2), pct(100 - ans)],
                      f"Effective discount = {free}/({n} + {free}) x 100 = {num(ans)}%.", "free-items", m, "effective-discount", rng)

    def f8(b: Builder, diff: str, m: int, c: int, rng: random.Random):
        if diff == "EASY":
            sp = nice_money(rng, 500, 5000, 100)
            rate = pick(rng, [10, 20, 25])
            if m == 0:
                cp = sp / (1 + rate / 100)
                return b.make(f"The profit on an article sold for Rs {num(sp)} is {rate}% of its cost price. Find the cost price.",
                              money(cp), [money(sp), money(cp * 0.9), money(cp * 1.1), money(sp - cp)],
                              f"CP = {num(sp)} x 100/(100 + {rate}) = Rs {num(cp)}.", "equal-pl", m, "cp", rng)
            if m == 1:
                cp = sp / (1 - rate / 100)
                return b.make(f"The loss on an article sold for Rs {num(sp)} is {rate}% of its cost price. Find the cost price.",
                              money(cp), [money(sp), money(cp * 0.9), money(cp * 1.1), money(cp - sp)],
                              f"CP = {num(sp)} x 100/(100 - {rate}) = Rs {num(cp)}.", "equal-pl", m, "loss-cp", rng)
            cp = sp / (1 + rate / 100)
            return b.make(f"An article is sold for Rs {num(sp)} at a profit of {rate}%. Find the profit amount.",
                          money(sp - cp), [money(cp), money((sp - cp) * 1.2), money((sp - cp) * 0.8), money(sp * rate / 100)],
                          f"CP = Rs {num(cp)}; profit = Rs {num(sp - cp)}.", "equal-pl", m, "profit", rng)
        if diff == "MEDIUM":
            p1 = nice_money(rng, 1000, 5000, 100)
            p2 = p1 + pick(rng, [200, 400, 600, 800])
            if m == 0:
                cp = (p1 + p2) / 2
                return b.make(f"The profit on an article sold for Rs {num(p2)} equals the loss on the same article sold for Rs {num(p1)}. Find the cost price.",
                              money(cp), [money(p1), money(p2), money(cp * 0.9), money(cp * 1.1)],
                              f"CP = ({num(p2)} + {num(p1)})/2 = Rs {num(cp)}.", "equal-pl", m, "equal", rng)
            cp = (p1 + p2) / 2
            sale = cp * (1 + 0.05)
            return b.make(f"The profit obtained by selling an article for Rs {num(p2)} equals the loss incurred by selling it for Rs {num(p1)}. Find the selling price to earn a 5% profit.",
                          money(sale), [money(cp), money(sale * 0.95), money(sale * 1.05), money(p2)],
                          f"CP = Rs {num(cp)}; required SP = Rs {num(sale)}.", "equal-pl", m, "target", rng)
            cp = (p1 + p2) / 2
            ans = (p2 - cp) / cp * 100
            return b.make(f"The profit on an article sold for Rs {num(p2)} equals the loss when sold for Rs {num(p1)}. Find the profit percentage at the higher price.",
                          pct(ans), [pct(ans / 2), pct(ans * 2), pct(100 - ans), pct(ans + 3)],
                          f"CP = Rs {num(cp)}; profit % = {num(p2 - cp)}/{num(cp)} x 100 = {num(ans)}%.",
                          "equal-pl", m, "percent", rng)
        # HARD
        sp = nice_money(rng, 1000, 8000, 100)
        rate = pick(rng, [10, 15, 20, 25])
        if m == 0:
            cp1 = sp / (1 + rate / 100)
            cp2 = sp / (1 - rate / 100)
            ans = cp1 + cp2 - 2 * sp
            return b.make(f"Two articles are sold for Rs {num(sp)} each. One gives a profit of {rate}% and the other a loss of {rate}%. Find the net loss.",
                          money(ans), [money(ans * 1.2), money(ans / 2), money(ans * 1.5), money(sp * rate / 100)],
                          f"CPs are Rs {num(cp1)} and Rs {num(cp2)}; total CP = Rs {num(cp1 + cp2)}; net loss = Rs {num(ans)}.",
                          "equal-pl", m, "same-sp", rng)
        if m == 1:
            cp1 = sp / (1 + rate / 100)
            cp2 = sp / (1 - rate / 100)
            ans = (2 * sp - cp1 - cp2) / (cp1 + cp2) * 100
            return b.make(f"Two articles are sold for Rs {num(sp)} each, one at a {rate}% profit and the other at a {rate}% loss. Find the overall loss percentage.",
                          pct(abs(ans)), [pct(rate / 2), pct(rate), pct(abs(ans) * 2), pct(100 - abs(ans))],
                          f"Total CP = Rs {num(cp1 + cp2)}; net loss = {num(abs(ans))}%.", "equal-pl", m, "percent", rng)
        # three items same SP, different rates
        rate1 = pick(rng, [10, 20, 25])
        rate2 = pick(rng, [5, 10, 15])
        rate3 = pick(rng, [15, 20, 25])
        cp1 = sp / (1 + rate1 / 100)
        cp2 = sp / (1 - rate2 / 100)
        cp3 = sp / (1 + rate3 / 100)
        ans = (3 * sp - cp1 - cp2 - cp3) / (cp1 + cp2 + cp3) * 100
        return b.make(f"Three articles are sold for Rs {num(sp)} each at a profit of {rate1}%, a loss of {rate2}% and a profit of {rate3}% respectively. Find the overall profit or loss percentage.",
                      pct(ans), [pct((rate1 - rate2 + rate3) / 3), pct(ans + 2), pct(ans - 2), pct(-ans)],
                      f"Total CP = Rs {num(cp1 + cp2 + cp3)}; net result = {num(ans)}%.", "equal-pl", m, "three-items", rng)

    return [f1, f2, f3, f4, f5, f6, f7, f8]
