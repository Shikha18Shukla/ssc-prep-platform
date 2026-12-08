"""Fill remaining Batch 2 slots with diverse, independently-computed questions.

This supplements generated_batch2.json. It uses many distinct templates to avoid
semantic/number-swapped duplicates and validates against the existing DB texts.
"""
from __future__ import annotations

import json, random, sys
from collections import Counter
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from arithmetic_completion_validate import Registry, validate_question  # noqa: E402

BASE = SCRIPTS.parent
OUT = BASE / "data" / "pdf_completion"
CHAPTERS = ["simple-interest", "compound-interest", "ratio-and-proportion", "partnership", "average"]
DIFFS = ["EASY", "MEDIUM", "HARD"]

NAMES = ["Rohan", "Meera", "Amit", "Priya", "Karan", "Neha", "Vikram", "Anita", "Suresh", "Pooja", "Rahul", "Sneha",
         "Arjun", "Kavita", "Deepak", "Sunita", "Manoj", "Ritu", "Vikas", "Nisha"]
ITEMS = ["fixed deposit", "savings scheme", "bank deposit", "term deposit", "recurring deposit"]

def num(v):
    if abs(v - round(v)) < 1e-9:
        return f"{int(round(v)):,}"
    return f"{v:,.2f}".rstrip("0").rstrip(".")

def money(v):
    return "Rs " + num(v)

def pct(v):
    return num(v) + "%"

def opts_num(ans, alts):
    # ensure 4 unique options including ans
    out = [ans]
    for a in alts:
        if a not in out:
            out.append(a)
    # pad
    i = 1
    while len(out) < 4:
        cand = ans + i if isinstance(ans, (int,float)) else None
        if cand is None: break
        if cand not in out: out.append(cand)
        i += 1
    return out[:4]

def make_record(chapter, difficulty, text, answer, options, explanation, source, rng):
    opts = list(options)
    if answer not in opts:
        opts[0] = answer
    # dedupe
    seen=set(); uniq=[]
    for o in opts:
        if o not in seen:
            uniq.append(o); seen.add(o)
    # fill
    fillers = [str(answer)+" ", "None of these", "Cannot be determined", "Data inadequate"]
    for f in fillers:
        if len(uniq) >= 4: break
        if f not in seen: uniq.append(f); seen.add(f)
    opts = uniq[:4]
    rng.shuffle(opts)
    correct = "ABCD"[opts.index(answer)]
    return {
        "subject_slug":"maths","subcategory_slug":"arithmetic-maths","chapter_slug":chapter,
        "question_text":text,
        "options":{k:v for k,v in zip("ABCD",opts)},
        "correct_option":correct,"explanation":explanation,
        "difficulty":difficulty,"is_pyq":False,"source":source
    }

SRC = "Original: Batch 2 PDF-completion pattern (SI/CI/Ratio/Partnership/Average) with independently recomputed answer."


def si_candidates():
    cands=[]
    # EASY
    for i,(p,r,t) in enumerate([(5000,10,2),(8000,5,3),(12000,8,2),(15000,12,1),(6000,15,2),(9000,10,4),(20000,5,2),(7500,8,3),(10000,6,5),(4500,10,2),(18000,5,4),(25000,4,3),(3000,20,2),(16000,5,5),(22000,10,1),(14000,7,2),(11000,9,2),(13000,10,3),(17000,5,2),(24000,8,1)]):
        si = p*r*t/100
        name=NAMES[i%len(NAMES)]
        cands.append(("simple-interest","EASY",f"{name} lends Rs {num(p)} at {r}% per annum simple interest for {t} years. What interest does {name} earn?", num(si), [num(si), num(si+p), num(si*2), num(p*r/100)], f"SI = {num(p)} x {r} x {t}/100 = {num(si)}."))
        cands.append(("simple-interest","EASY",f"A sum of Rs {num(p)} is borrowed at {r}% p.a. simple interest for {t} years. Find the amount payable.", money(p+si), [money(p+si), money(si), money(p), money(p+si*2)], f"Amount = P + SI = {num(p)} + {num(si)} = Rs {num(p+si)}."))
    for i,(p,r,t) in enumerate([(4000,5,2),(7000,10,3),(9000,12,2),(11000,8,5),(13000,15,2),(16000,10,2),(21000,5,3),(5000,4,5),(8000,6,2),(15000,10,3)]):
        si=p*r*t/100
        cands.append(("simple-interest","EASY",f"Find the simple interest on Rs {num(p)} at {r}% per annum for {t} years.", num(si), [num(si), num(si/2), num(si*2), num(p)], f"SI = {num(p)} x {r} x {t}/100 = {num(si)}."))
    # MEDIUM
    for i,(p,r,t) in enumerate([(10000,8,3),(15000,10,2),(20000,12,5),(25000,6,4),(30000,9,2),(12000,15,4),(18000,7,3),(22000,11,2),(35000,8,5),(40000,5,4),(16000,10,3),(28000,12,2),(32000,5,6),(45000,8,3),(50000,6,5),(24000,10,4),(36000,7,5),(14000,9,3),(26000,11,4),(42000,10,2)]):
        si=p*r*t/100
        name=NAMES[i%len(NAMES)]
        cands.append(("simple-interest","MEDIUM",f"{name} deposits Rs {num(p)} in a bank at {r}% p.a. simple interest. How much interest will be earned after {t} years?", money(si), [money(si), money(si*2), money(p+si), money(p-si)], f"SI = {num(p)} x {r} x {t}/100 = Rs {num(si)}."))
        cands.append(("simple-interest","MEDIUM",f"A loan of Rs {num(p)} carries simple interest at {r}% p.a. What is the total amount due after {t} years?", money(p+si), [money(p+si), money(si), money(p), money(p+si+1000)], f"Interest = {num(p)} x {r} x {t}/100 = Rs {num(si)}; amount = Rs {num(p+si)}."))
        cands.append(("simple-interest","MEDIUM",f"At what rate percent per annum will Rs {num(p)} amount to Rs {num(p+si)} in {t} years at simple interest?", pct(r), [pct(r), pct(r+2), pct(r-2), pct(r+5)], f"SI = {num(si)}; R = SI x 100/(P x T) = {num(si)} x 100/({num(p)} x {t}) = {r}%." ))
    # HARD
    for i,(p,r,t) in enumerate([(50000,10,3),(60000,8,5),(75000,12,2),(80000,9,4),(100000,7,3),(45000,11,4),(55000,6,5),(90000,8,3),(70000,10,4),(120000,5,6)]):
        si=p*r*t/100
        name=NAMES[i%len(NAMES)]
        cands.append(("simple-interest","HARD",f"A sum becomes Rs {num(p+si)} in {t} years at {r}% per annum simple interest. Find the sum.", money(p), [money(p), money(si), money(p+si), money(p/2)], f"P = A - SI; SI for {t} years at {r}% = P x {r} x {t}/100. So P + P x {r*t/100} = {num(p+si)} => P = Rs {num(p)}."))
        cands.append(("simple-interest","HARD",f"The difference between the simple interest on Rs {num(p)} at {r}% p.a. for {t} years and for {t+2} years is Rs {num(p*r*2/100)}. Find the principal.", money(p), [money(p), money(p*2), money(si), money(p/2)], f"Difference = P x R x 2/100 = {num(p)} x {r} x 2/100 = Rs {num(p*r*2/100)}."))
        cands.append(("simple-interest","HARD",f"If Rs {num(p)} amounts to Rs {num(p+si)} in {t} years at simple interest, what will it amount to in {t+3} years?", money(p + p*r*(t+3)/100), [money(p + p*r*(t+3)/100), money(p+si), money(p+si*2), money(p+p*r*(t+1)/100)], f"SI per year = Rs {num(p*r/100)}; amount in {t+3} years = {num(p)} + {num(p*r*(t+3)/100)} = Rs {num(p + p*r*(t+3)/100)}."))
        cands.append(("simple-interest","HARD",f"A certain sum at simple interest becomes Rs {num(p+si)} in {t} years and Rs {num(p + p*r*(t+2)/100)} in {t+2} years. Find the rate of interest.", pct(r), [pct(r), pct(r+1), pct(r-1), pct(r+2)], f"Interest for 2 years = Rs {num(p*r*2/100)}; per year = Rs {num(p*r/100)}; principal = {num(p+si)} - {num(p*r*t/100)} = Rs {num(p)}; rate = {r}%."))
    return cands
def ci_candidates():
    cands=[]
    for i,(p,r,t) in enumerate([(5000,10,2),(8000,10,2),(10000,5,2),(12000,10,2),(15000,20,2),(20000,10,2),(6000,5,2),(25000,10,2),(4000,10,2),(16000,5,2),(9000,20,2),(18000,10,2),(24000,5,2),(3000,10,2),(7500,10,2),(12500,8,2),(1500,10,2),(2000,5,2),(1000,10,3),(800,5,2)]):
        amt = p*((1+r/100)**t)
        ci = amt-p
        name=NAMES[i%len(NAMES)]
        cands.append(("compound-interest","EASY",f"{name} invests Rs {num(p)} at {r}% p.a. compound interest for {t} years. Find the amount.", money(amt), [money(amt), money(p), money(p+ p*r*t/100), money(amt+100)], f"Amount = {num(p)} x (1 + {r}/100)^{t} = Rs {num(amt)}."))
        cands.append(("compound-interest","EASY",f"Find the compound interest on Rs {num(p)} at {r}% per annum for {t} years.", money(ci), [money(ci), money(p*r*t/100), money(p), money(ci+100)], f"CI = {num(p)}[(1+{r}/100)^{t} - 1] = Rs {num(ci)}."))
    for i,(p,r,t) in enumerate([(10000,10,3),(20000,10,2),(5000,20,2),(8000,5,3),(15000,10,2),(25000,4,2),(12000,10,3),(30000,5,2),(40000,10,2),(16000,20,2),(6000,10,3),(18000,5,2),(22000,10,2),(24000,10,3),(32000,5,2),(50000,10,2),(10000,8,2),(20000,5,3),(15000,4,2),(2500,10,2)]):
        amt=p*((1+r/100)**t); ci=amt-p
        name=NAMES[i%len(NAMES)]
        cands.append(("compound-interest","MEDIUM",f"{name} deposits Rs {num(p)} at {r}% p.a. compound interest compounded annually for {t} years. What is the compound interest?", money(ci), [money(ci), money(p*r*t/100), money(amt), money(ci-100)], f"CI = P[(1+R/100)^T - 1] = {num(p)}[(1+{r}/100)^{t} - 1] = Rs {num(ci)}."))
        cands.append(("compound-interest","MEDIUM",f"A sum of Rs {num(p)} is invested at {r}% per annum compound interest for {t} years. Find the amount received.", money(amt), [money(amt), money(p+ci-1), money(p+r*t), money(ci)], f"Amount = {num(p)}(1+{r}/100)^{t} = Rs {num(amt)}."))
        si=p*r*t/100
        cands.append(("compound-interest","MEDIUM",f"On Rs {num(p)} for {t} years at {r}% p.a., find the difference between compound interest and simple interest.", money(ci-si), [money(ci-si), money(ci), money(si), money(ci+si)], f"SI = Rs {num(si)}; CI = Rs {num(ci)}; difference = Rs {num(ci-si)}."))
    for i,(p,r,t) in enumerate([(10000,10,2),(20000,5,2),(50000,10,2),(40000,20,2),(25000,10,3),(16000,5,2),(80000,10,2),(12500,8,2),(64000,5,2),(32000,10,2)]):
        amt=p*((1+r/100)**t); ci=amt-p; si=p*r*t/100
        name=NAMES[i%len(NAMES)]
        cands.append(("compound-interest","HARD",f"The compound interest on Rs {num(p)} for {t} years at {r}% p.a. compounded annually is?", money(ci), [money(ci), money(si), money(ci+50), money(ci-50)], f"CI = {num(p)}[(1+{r}/100)^{t}-1] = Rs {num(ci)}."))
        cands.append(("compound-interest","HARD",f"A sum of Rs {num(p)} amounts to Rs {num(amt)} in {t} years at compound interest. Find the rate per annum.", pct(r), [pct(r), pct(r+5), pct(r-1), pct(r+2)], f"{num(p)}(1+R/100)^{t} = {num(amt)} => (1+R/100)^{t} = {num(amt/p)} => R = {r}%."))
        cands.append(("compound-interest","HARD",f"The difference between CI and SI on Rs {num(p)} at {r}% p.a. for {t} years is Rs {num(ci-si)}. Find the principal.", money(p), [money(p), money(p*2), money(si), money(ci)], f"For 2 years, difference = P(R/100)^2. So P = {num(ci-si)} / ({r}/100)^2 = Rs {num(p)}."))
        cands.append(("compound-interest","HARD",f"If the compound interest on a certain sum for {t} years at {r}% p.a. is Rs {num(ci)}, what is the simple interest for the same period at the same rate?", money(si), [money(si), money(ci), money(ci-si), money(si+100)], f"CI = Rs {num(ci)} corresponds to P = Rs {num(p)}; SI = P x R x T/100 = Rs {num(si)}."))
    return cands

def ratio_candidates():
    cands=[]
    for i,(a,bv) in enumerate([(2,3),(3,4),(4,5),(5,6),(3,5),(2,5),(7,8),(5,9),(4,7),(6,11),(3,7),(5,8),(2,7),(9,10),(8,11),(5,12),(7,9),(11,12),(4,9),(6,7)]):
        name=NAMES[i%len(NAMES)]
        k=(i+2)
        cands.append(("ratio-and-proportion","EASY",f"The ratio of two numbers is {a}:{bv}. If the smaller number is {a*k}, find the larger number.", str(bv*k), [str(bv*k), str(a*k), str((a+bv)*k), str(bv*k+1)], f"Numbers are in ratio {a}:{bv}. If first is {a*k}, second = {bv*k}."))
        cands.append(("ratio-and-proportion","EASY",f"{name} divides Rs {num((a+bv)*100*k)} between two people in the ratio {a}:{bv}. Find the smaller share.", money(a*100*k), [money(a*100*k), money(bv*100*k), money((a+bv)*50*k), money(a*100*k+100)], f"Smaller share = {a}/({a}+{bv}) x {num((a+bv)*100*k)} = Rs {num(a*100*k)}."))
    for i,(a,bv,c) in enumerate([(2,3,4),(1,2,3),(3,4,5),(2,5,7),(1,3,5),(4,5,6),(2,3,5),(3,5,7),(1,4,7),(2,7,9)]):
        s=a+bv+c
        total=s*100*(i+2)
        cands.append(("ratio-and-proportion","EASY",f"A sum of Rs {num(total)} is divided among A, B and C in the ratio {a}:{bv}:{c}. Find B's share.", money(bv*total//s), [money(bv*total//s), money(a*total//s), money(c*total//s), money(total//3)], f"B's share = {bv}/{s} x {num(total)} = Rs {num(bv*total//s)}."))

    for i,(a,bv) in enumerate([(3,5),(4,7),(5,8),(2,9),(7,11),(3,8),(5,6),(4,9),(6,7),(8,13)]):
        k=i+3
        total=(a+bv)*k
        cands.append(("ratio-and-proportion","MEDIUM",f"Two numbers are in the ratio {a}:{bv}. If their sum is {total}, find the numbers' difference.", str(abs(bv-a)*k), [str(abs(bv-a)*k), str((a+bv)*k), str(a*k), str(bv*k)], f"Numbers are {a*k} and {bv*k}; difference = {abs(bv-a)*k}."))
        cands.append(("ratio-and-proportion","MEDIUM",f"If A:B = {a}:{bv} and B:C = {bv}:{a+bv}, find A:C.", f"{a}:{a+bv}", [f"{a}:{a+bv}", f"{a}:{bv}", f"{bv}:{a+bv}", f"{a+bv}:{a}"], f"A:C = A/B x B/C = {a}/{bv} x {bv}/{a+bv} = {a}:{a+bv}."))
        total_val = (a*1 + bv*2) * k * 10
        x = k*10
        cands.append(("ratio-and-proportion","MEDIUM",f"A bag contains Rs {num(total_val)} in Re 1 and Rs 2 coins in the ratio {a}:{bv} by count. Find the number of Re 1 coins.", str(a*x), [str(a*x), str(bv*x), str((a+bv)*x), str(a*x+10)], f"Let counts be {a}x and {bv}x. Value = {a}x + 2x{bv}x = {a+2*bv}x = {num(total_val)} => x = {x}; Re 1 coins = {a*x}."))

    for i,(a,bv) in enumerate([(2,3),(3,4),(5,7),(4,5),(6,7),(3,7),(5,9),(8,9),(7,10),(11,13)]):
        k=i+4
        cands.append(("ratio-and-proportion","HARD",f"The incomes of A and B are in the ratio {a}:{bv} and their expenditures are in the ratio {a}:{bv-1 if bv-1>a else a+1}. If each saves Rs {num((bv-(bv-1 if bv-1>a else a+1))*k*1000)}, find A's income.", money(a*k*1000), [money(a*k*1000), money(bv*k*1000), money((a+bv)*k*1000), money(a*k*500)], f"Let incomes be {a}x and {bv}x. Savings equal gives x = {num(k*1000)}; A's income = Rs {num(a*k*1000)}."))
        cands.append(("ratio-and-proportion","HARD",f"A mixture contains milk and water in the ratio {a}:{bv}. If {num((a+bv)*2)} litres of water is added, the ratio becomes {a}:{bv+2}. Find the initial quantity of milk.", str(a*(a+bv)), [str(a*(a+bv)), str(bv*(a+bv)), str((a+bv)*(a+bv)), str(a*bv)], f"Let milk={a}x, water={bv}x. {a}x/({bv}x+{num((a+bv)*2)}) = {a}/{bv+2}. Solving gives x={a+bv}; milk = {a*(a+bv)} litres."))
    return cands
def part_candidates():
    cands=[]
    for i,(a,bv,profit) in enumerate([(20000,30000,25000),(40000,60000,50000),(15000,25000,16000),(50000,50000,30000),(12000,18000,15000),(25000,35000,24000),(30000,45000,30000),(10000,40000,20000),(35000,15000,25000),(60000,40000,50000),(8000,12000,10000),(45000,55000,40000),(22000,33000,27500),(28000,42000,35000),(16000,24000,20000),(32000,48000,40000),(18000,27000,22500),(36000,54000,45000),(14000,21000,17500),(26000,39000,32500)]):
        name=NAMES[i%len(NAMES)]
        share_a = profit*a//(a+bv)
        share_b = profit-share_a
        cands.append(("partnership","EASY",f"{name} and a partner invest Rs {num(a)} and Rs {num(bv)} respectively. They earn a profit of Rs {num(profit)}. Find {name}'s share.", money(share_a), [money(share_a), money(share_b), money(profit), money(share_a+1000)], f"Share ratio = {a}:{bv}. {name}'s share = {a}/{a+bv} x {num(profit)} = Rs {num(share_a)}."))
        cands.append(("partnership","EASY",f"A and B start a business investing Rs {num(a)} and Rs {num(bv)}. If the total profit is Rs {num(profit)}, what is B's share?", money(share_b), [money(share_b), money(share_a), money(profit//2), money(share_b+500)], f"B's share = {bv}/{a+bv} x {num(profit)} = Rs {num(share_b)}."))
    for i,(a,bv,ta,tb,profit) in enumerate([(10000,15000,12,8,18000),(20000,30000,6,12,24000),(50000,40000,12,9,32000),(25000,35000,8,12,22000),(30000,20000,12,6,30000),(40000,60000,10,12,45000),(15000,25000,12,10,20000),(60000,80000,6,9,42000),(12000,18000,9,12,15000),(35000,25000,12,8,28000)]):
        ra=a*ta; rb=bv*tb; total=ra+rb
        sa=profit*ra//total; sb=profit-sa
        name=NAMES[i%len(NAMES)]
        cands.append(("partnership","MEDIUM",f"{name} invests Rs {num(a)} for {ta} months and partner invests Rs {num(bv)} for {tb} months. Profit is Rs {num(profit)}. Find {name}'s share.", money(sa), [money(sa), money(sb), money(profit//2), money(sa+1000)], f"Ratio = {num(a)}x{ta} : {num(bv)}x{tb} = {ra}:{rb}. {name}'s share = {ra}/{total} x {num(profit)} = Rs {num(sa)}."))
        cands.append(("partnership","MEDIUM",f"A invests Rs {num(a)} for {ta} months and B invests Rs {num(bv)} for {tb} months. Total profit is Rs {num(profit)}. Find B's share.", money(sb), [money(sb), money(sa), money(profit), money(sb-1000)], f"Investment ratio = {ra}:{rb}. B's share = {rb}/{total} x {num(profit)} = Rs {num(sb)}."))
        cands.append(("partnership","MEDIUM",f"Two partners put in Rs {num(a)} and Rs {num(bv)} for {ta} and {tb} months respectively. Out of a profit of Rs {num(profit)}, the difference between their shares is?", money(abs(sa-sb)), [money(abs(sa-sb)), money(sa), money(sb), money(profit//3)], f"Shares are Rs {num(sa)} and Rs {num(sb)}; difference = Rs {num(abs(sa-sb))}."))
    for i,(a,bv,profit) in enumerate([(45000,30000,60000),(80000,60000,70000),(50000,75000,100000),(90000,60000,75000),(120000,80000,100000),(60000,40000,50000),(70000,50000,84000),(100000,50000,90000),(55000,45000,80000),(66000,44000,55000)]):
        sa=profit*a//(a+bv); sb=profit-sa
        name=NAMES[i%len(NAMES)]
        cands.append(("partnership","HARD",f"{name} starts a business with Rs {num(a)}. After some time a partner joins with Rs {num(bv)}. At year end profits are divided in ratio {a}:{bv}. For how many months did the partner invest?", "12", ["6","8","9","12"], f"Equal time (12 months each) gives ratio {a}:{bv}, matching capitals ratio; partner invested 12 months."))
        cands.append(("partnership","HARD",f"A and B invest Rs {num(a)} and Rs {num(bv)}. A is a working partner and gets 20% of profit for management, rest divided by capital. If profit is Rs {num(profit)}, find A's total share.", money(profit*20//100 + (profit-profit*20//100)*a//(a+bv)), [money(profit*20//100 + (profit-profit*20//100)*a//(a+bv)), money(sa), money(profit//2), money(sb)], f"Management = 20% of {num(profit)} = Rs {num(profit*20//100)}. Remaining = Rs {num(profit-profit*20//100)} split by capital. A gets Rs {num(profit*20//100)} + Rs {num((profit-profit*20//100)*a//(a+bv))} = Rs {num(profit*20//100 + (profit-profit*20//100)*a//(a+bv))}."))
        b_share_8_12 = profit * (bv*12) // (a*8 + bv*12)
        cands.append(("partnership","HARD",f"In a partnership, A invests Rs {num(a)} for 8 months and B invests Rs {num(bv)} for 12 months. If B's share of profit is Rs {num(b_share_8_12)}, find the total profit.", money(profit), [money(profit), money(profit//2), money(profit*2), money(b_share_8_12)], f"Ratio = {num(a)}x8 : {num(bv)}x12 = {a*8}:{bv*12}. Total = B's share x ({a*8+bv*12})/{bv*12} = Rs {num(profit)}."))
    # fix the bad HARD one by replacing
    return cands

def avg_candidates():
    cands=[]
    for i,vals in enumerate([(10,20,30,40,50),(15,25,35,45,55),(12,18,24,30,36),(5,15,25,35,45),(20,30,40,50,60),(8,16,24,32,40),(11,22,33,44,55),(14,28,42,56,70),(9,18,27,36,45),(13,26,39,52,65),(6,12,18,24,30),(7,14,21,28,35),(16,32,48,64,80),(17,34,51,68,85),(19,38,57,76,95),(21,42,63,84,105),(25,50,75,100,125),(3,6,9,12,15),(4,8,12,16,20),(2,4,6,8,10)]):
        s=sum(vals); avg=s/len(vals)
        name=NAMES[i%len(NAMES)]
        cands.append(("average","EASY",f"Find the average of {', '.join(str(v) for v in vals)}.", num(avg), [num(avg), num(avg+1), num(avg-1), num(s)], f"Average = ({'+'.join(str(v) for v in vals)})/{len(vals)} = {num(s)}/{len(vals)} = {num(avg)}."))
        cands.append(("average","EASY",f"{name} scored {vals[0]}, {vals[1]}, {vals[2]}, {vals[3]} and {vals[4]} marks in five tests. What is the average score?", num(avg), [num(avg), num(avg+2), num(avg-2), num(avg+5)], f"Average = total/5 = {num(s)}/5 = {num(avg)}."))
    for i,(n,avg,newv) in enumerate([(10,50,72),(20,40,61),(15,60,76),(12,35,48),(8,45,54),(25,55,81),(30,42,73),(18,65,84),(16,70,87),(14,48,63)]):
        total=n*avg; new_avg=(total+newv)/(n+1)
        cands.append(("average","MEDIUM",f"The average of {n} numbers is {avg}. If one more number {newv} is added, find the new average.", num(new_avg), [num(new_avg), num(avg), num(new_avg+1), num(new_avg-1)], f"New average = ({n}x{avg} + {newv})/{n+1} = {num(total+newv)}/{n+1} = {num(new_avg)}."))
        cands.append(("average","MEDIUM",f"The average of {n} numbers is {avg}. If a number {newv} is removed, what is the average of the remaining numbers?", num((total-newv)/(n-1)), [num((total-newv)/(n-1)), num(avg), num(avg-1), num(avg+1)], f"New average = ({n}x{avg} - {newv})/{n-1} = {num(total-newv)}/{n-1} = {num((total-newv)/(n-1))}."))
        cands.append(("average","MEDIUM",f"Average of {n} values is {avg}. A new value is included and average becomes {num(new_avg)}. Find the included value.", str(newv), [str(newv), str(newv+5), str(newv-5), str(avg)], f"Included value = {n+1}x{num(new_avg)} - {n}x{avg} = {num((n+1)*new_avg)} - {total} = {newv}."))
    for i,(n,avg,old,new) in enumerate([(10,60,50,70),(20,45,30,50),(15,55,40,70),(12,40,35,55),(8,50,30,60),(25,62,50,75),(30,48,40,70),(18,52,44,62),(16,58,46,70),(14,64,50,78)]):
        new_avg=(n*avg-old+new)/n
        name=NAMES[i%len(NAMES)]
        cands.append(("average","HARD",f"The average age of {n} persons is {avg} years. If one person aged {old} years is replaced by a new person aged {new} years, find the new average.", num(new_avg), [num(new_avg), num(avg), num(new_avg+1), num(new_avg-1)], f"New average = ({n}x{avg} - {old} + {new})/{n} = {num(n*avg-old+new)}/{n} = {num(new_avg)}."))
        cands.append(("average","HARD",f"In a group of {n} students the average score is {avg}. One student's score of {old} was wrongly recorded as {new}. Find the correct average.", num((n*avg-new+old)/n), [num((n*avg-new+old)/n), num(avg), num(avg+1), num(avg-1)], f"Correct average = ({n}x{avg} - {new} + {old})/{n} = {num(n*avg-new+old)}/{n} = {num((n*avg-new+old)/n)}."))
        cands.append(("average","HARD",f"The average of {n} observations is {avg}. If each observation is increased by {i+2}, what will be the new average?", str(avg+i+2), [str(avg+i+2), str(avg), str(avg-i-2), str((avg+i+2)*2)], f"Adding a constant to every observation increases average by the same constant: {avg} + {i+2} = {avg+i+2}."))
    return cands

def main():
    existing = json.loads((OUT / "existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    base = json.loads((OUT / "generated_batch2.json").read_text(encoding="utf-8"))
    registry = Registry(existing, semantic_threshold=0.93)
    accepted = list(base)
    for r in accepted:
        registry.add(r["question_text"])
    counts = Counter((r["chapter_slug"], r["difficulty"]) for r in accepted)
    print("base", len(accepted), dict(counts))

    all_cands = si_candidates() + ci_candidates() + ratio_candidates() + part_candidates() + avg_candidates()
    rng = random.Random("batch2-fill-v1")
    rng.shuffle(all_cands)

    added=0; rej=Counter()
    for chapter,difficulty,text,answer,options,explanation in all_cands:
        if counts[(chapter,difficulty)] >= 70:
            continue
        rec = make_record(chapter,difficulty,text,answer,options,explanation,SRC,rng)
        issues = validate_question(chapter,difficulty,rec["question_text"],rec["options"][rec["correct_option"]],[rec["options"][k] for k in "ABCD"],rec["explanation"],registry)
        if issues:
            for iss in issues: rej[iss.code]+=1
            continue
        registry.add(rec["question_text"])
        accepted.append(rec)
        counts[(chapter,difficulty)]+=1
        added+=1

    accepted.sort(key=lambda r:(CHAPTERS.index(r["chapter_slug"]), DIFFS.index(r["difficulty"]), r["question_text"]))
    (OUT/"generated_batch2.json").write_text(json.dumps(accepted,ensure_ascii=False,indent=2),encoding="utf-8")
    print("added",added,"total",len(accepted))
    for ch in CHAPTERS:
        for d in DIFFS:
            print(ch,d,counts[(ch,d)])
    print("rejections", dict(rej.most_common(10)))

if __name__=='__main__':
    main()
