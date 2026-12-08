"""HCF & LCM candidates."""
from __future__ import annotations
import math, random
from fractions import Fraction
from adv_completion_common import NAMES, fmt, frac_str, add
CH="hcf-and-lcm"
CTX=["railway platform bell register","school timetable note","factory shift roster","tailor's measuring tape record","library shelving plan","depot dispatch diary","orchard planting chart","music teacher's bell schedule"]
def ctx(i): return f"{NAMES[(i*3+7)%len(NAMES)]} and the {CTX[i%len(CTX)]}"
def opts(v,step=1):
    v=Fraction(v); out=[]
    for o in (step,-step,2*step):
        s=fmt(v+o)
        if s not in out: out.append(s)
    return out[:3]

def hcf_lcm_candidates():
    cands=[]; rng=random.Random(6103)
    # EASY hcf/lcm two
    pairs=[(24,36),(18,27),(32,48),(25,35),(42,56),(16,24),(30,45),(28,42)]
    for i,(a,b) in enumerate(pairs):
        nm=ctx(i); h=math.gcd(a,b)
        add(cands,CH,"EASY",f"In {nm}, the two numbers {a} and {b} are written on a card. What is their highest common factor (HCF)?",str(h),opts(h),f"The greatest divisor common to {a} and {b} is {h}, i.e. {h}.","hcf_easy",{"kind":"hcf2","a":a,"b":b},audit_kind="ch610",rng=rng)
        l=a*b//h
        add(cands,CH,"EASY",f"In {nm}, the same pair {a} and {b} is used the next day. What is their least common multiple (LCM)?",str(l),opts(l,6),f"The smallest common multiple of {a} and {b} is {l}, i.e. {l}.","lcm_easy",{"kind":"lcm2","a":a,"b":b},audit_kind="ch610",rng=rng)
    # bells easy LCM intervals
    for i,intervals in enumerate([(12,18),(15,20),(8,12),(9,15),(14,21)]):
        nm=ctx(i+20); L=math.lcm(*intervals)
        add(cands,CH,"EASY",f"In {nm}, two bells ring every {intervals[0]} minutes and every {intervals[1]} minutes and they ring together now. After how many minutes will they ring together again?",str(L),opts(L,4),f"They coincide again after LCM({intervals[0]},{intervals[1]})={L} minutes, i.e. {L}.","bells_easy",{"kind":"lcm_list","nums":list(intervals)},audit_kind="ch610",rng=rng)
    # largest measure HCF easy
    for i,lengths in enumerate([(48,72),(60,84),(36,60),(54,90),(80,120)]):
        nm=ctx(i+40); h=0
        for x in lengths: h=math.gcd(h,x)
        add(cands,CH,"EASY",f"In {nm}, ribbons of lengths {lengths[0]} cm and {lengths[1]} cm must be cut into equal pieces of the greatest possible length with no waste. What is the greatest piece length in cm?",str(h),opts(h,4),f"The greatest common measure is HCF({lengths[0]},{lengths[1]})={h} cm, i.e. {h}.","measure_easy",{"kind":"hcf_list","nums":list(lengths)},audit_kind="ch610",rng=rng)
    # product relation easy
    for i,(a,b) in enumerate([(12,18),(15,20),(24,36),(14,28)]):
        h=math.gcd(a,b); l=a*b//h; nm=ctx(i+60)
        add(cands,CH,"EASY",f"In {nm}, two numbers have HCF {h} and LCM {l}, and one number is {a}. What is the other number?",str(b),opts(b,2),f"Product=HCF×LCM, so the other number is {h}×{l}÷{a}={b}, i.e. {b}.","prod_easy",{"kind":"missing_other","h":h,"l":l,"known":a},audit_kind="ch610",rng=rng)

    # MEDIUM hcf/lcm three
    for i,triples in enumerate([(24,36,48),(18,27,36),(30,45,60),(16,24,32),(42,56,70),(20,30,50)]):
        nm=ctx(i+80); h=0
        for x in triples: h=math.gcd(h,x)
        add(cands,CH,"MEDIUM",f"In {nm}, three heap sizes {triples[0]}, {triples[1]} and {triples[2]} must be packed into equal bundles of maximum size. What is the HCF of the three numbers?",str(h),opts(h,3),f"HCF({triples[0]},{triples[1]},{triples[2]})={h}, i.e. {h}.","hcf3_med",{"kind":"hcf_list","nums":list(triples)},audit_kind="ch610",rng=rng)
        L=math.lcm(*triples)
        add(cands,CH,"MEDIUM",f"In {nm}, the timing cycle repeats every {triples[0]}, {triples[1]} and {triples[2]} units for three machines. After how many units do all three cycles coincide (LCM)?",str(L),opts(L,12),f"LCM({triples[0]},{triples[1]},{triples[2]})={L}, i.e. {L}.","lcm3_med",{"kind":"lcm_list","nums":list(triples)},audit_kind="ch610",rng=rng)
    # remainder bells medium: bells every a,b minutes, next together after ... with offset? smallest time > T that is multiple of lcm
    for i,(intervals,T) in enumerate([((6,8),30),((9,12),50),((5,7),80),((8,14),100)]):
        L=math.lcm(*intervals); ans=(T//L+1)*L; nm=ctx(i+100)
        add(cands,CH,"MEDIUM",f"In {nm}, bells ring every {intervals[0]} and every {intervals[1]} minutes and have just rung together. What is the smallest time in minutes, counted from now, strictly after {T} minutes at which they will next ring together?",str(ans),opts(ans,4),f"Joint rings occur every LCM={L} minutes; the first after {T} is {ans}, i.e. {ans}.","bells_after",{"kind":"next_lcm_after","nums":list(intervals),"T":T},audit_kind="ch610",rng=rng)
    # fraction HCF/LCM medium
    frac_cases=[(Fraction(2,3),Fraction(4,5),"hcf"),(Fraction(3,4),Fraction(5,6),"lcm"),(Fraction(6,7),Fraction(8,9),"hcf"),(Fraction(5,8),Fraction(7,12),"lcm"),(Fraction(4,9),Fraction(6,11),"hcf"),(Fraction(7,10),Fraction(5,14),"lcm")]
    for i,(f1,f2,ask) in enumerate(frac_cases):
        nm=ctx(i+120)
        if ask=="hcf":
            v=Fraction(math.gcd(f1.numerator,f2.numerator), math.lcm(f1.denominator,f2.denominator))
            add(cands,CH,"MEDIUM",f"In {nm}, the fractions {frac_str(f1)} and {frac_str(f2)} are compared. What is the HCF of these two fractions?",frac_str(v),[frac_str(v+Fraction(1,20)),frac_str(v-Fraction(1,20)) if v>Fraction(1,20) else frac_str(v*2),frac_str(v*2)],f"HCF of fractions = HCF of numerators ÷ LCM of denominators = {frac_str(v)}, i.e. {frac_str(v)}.","frac_hcf",{"kind":"frac_hcf","f1":frac_str(f1),"f2":frac_str(f2)},audit_kind="ch610",rng=rng)
        else:
            v=Fraction(math.lcm(f1.numerator,f2.numerator), math.gcd(f1.denominator,f2.denominator))
            add(cands,CH,"MEDIUM",f"In {nm}, the fractions {frac_str(f1)} and {frac_str(f2)} are compared. What is the LCM of these two fractions?",frac_str(v),[frac_str(v+1),frac_str(v-1),frac_str(v*2)],f"LCM of fractions = LCM of numerators ÷ HCF of denominators = {frac_str(v)}, i.e. {frac_str(v)}.","frac_lcm",{"kind":"frac_lcm","f1":frac_str(f1),"f2":frac_str(f2)},audit_kind="ch610",rng=rng)
    # ratio HCF medium: numbers in ratio a:b with HCF k, LCM given find sum
    for i,(ra,rb,k) in enumerate([(3,4,6),(5,7,4),(2,5,9),(4,5,7),(3,7,5)]):
        a,b=k*ra,k*rb; h=math.gcd(a,b); l=math.lcm(a,b); nm=ctx(i+140)
        add(cands,CH,"MEDIUM",f"In {nm}, two numbers are in the ratio {ra}:{rb} and their LCM is {l}. What is the sum of the two numbers?",str(a+b),opts(a+b,6),f"The numbers are {a} and {b} (HCF {h}), whose sum is {a+b}, i.e. {a+b}.","ratio_hcf_med",{"kind":"ratio_pair_sum","ra":ra,"rb":rb,"lcm":l},audit_kind="ch610",rng=rng)
    # decimal HCF medium scaled
    for i,(x,y) in enumerate([(("1.2","1.8")), (("2.4","3.6")), (("0.6","0.9")), (("3.5","4.9"))]):
        ix=int(Fraction(x)*10); iy=int(Fraction(y)*10); h=math.gcd(ix,iy); v=Fraction(h,10); nm=ctx(i+160)
        add(cands,CH,"MEDIUM",f"In {nm}, decimal lengths {x} metres and {y} metres are measured with the longest possible common tape. What is the HCF length in metres?",fmt(v),opts(v,Fraction(2,10)),f"Scaling by 10, HCF is {h}/10={fmt(v)} metres, i.e. {fmt(v)}.","dec_hcf",{"kind":"decimal_hcf","x":x,"y":y},audit_kind="ch610",rng=rng)
    # largest divisor with remainders medium (gcd of differences)
    for i,(nums,rems) in enumerate([((43,37),(4,3)),((67,59),(5,2)),((83,71),(7,4)),((97,85),(6,3))]):
        diffs=[n-r for n,r in zip(nums,rems)]; h=math.gcd(*diffs); nm=ctx(i+180)
        add(cands,CH,"MEDIUM",f"In {nm}, the largest possible integer divisor is sought that divides {nums[0]} leaving remainder {rems[0]} and divides {nums[1]} leaving remainder {rems[1]}. What is that largest divisor?",str(h),opts(h,2),f"It must divide {diffs[0]} and {diffs[1]}; their HCF is {h}, i.e. {h}.","max_div_rem",{"kind":"max_divisor_remainders","nums":list(nums),"rems":list(rems)},audit_kind="ch610",rng=rng)

    # HARD pair from HCF LCM and difference/sum (brute construct)
    pairs_hard=[(24,48),(18,54),(30,90),(36,72),(28,84),(42,126)]
    for i,(a,b) in enumerate(pairs_hard):
        h=math.gcd(a,b); l=math.lcm(a,b); nm=ctx(i+200)
        # coprime reduced parts
        a2,b2=a//h,b//h
        add(cands,CH,"HARD",f"In {nm}, two numbers have HCF {h} and LCM {l}, and their difference is {b-a}. What is the sum of the two numbers?",str(a+b),opts(a+b,12),f"The reduced coprime parts multiply to LCM/HCF={a2*b2}; with difference {b-a} the numbers are {a} and {b}, sum {a+b}, i.e. {a+b}.","pair_diff_hard",{"kind":"pair_from_hl_diff","h":h,"l":l,"diff":b-a},audit_kind="ch610",rng=rng)
    # pair count given product and HCF hard
    for i,(h,parts) in enumerate([(13,[(1,20),(4,5)]),(7,[(2,15),(3,10)]),(11,[(1,30),(2,15),(3,10),(5,6)]),(9,[(1,24),(2,12),(3,8),(4,6)])]):
        # product = h*h*(p*q) for pair (hp,hq) coprime p,q ; count ordered? Use unordered p<q coprime with pq=parts product target
        # construct from a target reduced product M
        M=parts[0][0]*parts[0][1]
        # count unordered coprime factorizations p*q=M p<=q
        cnt=0
        for p in range(1,M+1):
            if M%p==0:
                q=M//p
                if p<=q and math.gcd(p,q)==1: cnt+=1
        prod=h*h*M; nm=ctx(i+220)
        add(cands,CH,"HARD",f"In {nm}, pairs of numbers have product {prod} and HCF {h}. How many unordered pairs of distinct positive numbers satisfy both conditions?",str(cnt),opts(cnt),f"Writing numbers as {h}×p and {h}×q with coprime p,q and pq={M} gives {cnt} pair(s), i.e. {cnt}.","pair_count_hard",{"kind":"pair_count_product","product":prod,"h":h},audit_kind="ch610",rng=rng)
    # smallest number with given remainders hard (LCM*k+r when remainders equal?) use remainders all = r
    for i,(mods,r) in enumerate([((12,18,20),5),((8,12,15),3),((9,15,18),7),((14,21,28),9)]):
        L=math.lcm(*mods); ans=L+r; nm=ctx(i+240)
        add(cands,CH,"HARD",f"In {nm}, the smallest number greater than {L} is required which leaves remainder {r} on division by each of {mods[0]}, {mods[1]} and {mods[2]}. What is that number?",str(ans),opts(ans,6),f"Numbers leaving remainder {r} are multiples of LCM({mods[0]},{mods[1]},{mods[2]})={L} plus {r}; the smallest above {L} is {ans}, i.e. {ans}.","smallest_rem_hard",{"kind":"smallest_with_remainder","mods":list(mods),"r":r},audit_kind="ch610",rng=rng)
    # bells with delay hard: bells every a,b,c, second starts after delay... construct via CRT brute params intervals + offsets
    for i,(intervals,offsets) in enumerate([((8,12),(0,4)),((9,15),(3,0)),((10,14),(5,2)),((12,18),(4,10))]):
        # find smallest t>=0 with t%intervals[0]==offsets[0] and t%intervals[1]==offsets[1]
        sol=None
        for t in range(0,5000):
            if t%intervals[0]==offsets[0] and t%intervals[1]==offsets[1]: sol=t; break
        if sol is None: continue
        nm=ctx(i+260)
        add(cands,CH,"HARD",f"In {nm}, one bell rings every {intervals[0]} minutes starting now, and another rings every {intervals[1]} minutes but its first ring is delayed by {offsets[1]} minutes after a ring at time zero pattern of the first. Counting minutes from now, when (in minutes) do both bells ring together for the first time at a positive time?",str(sol),opts(sol,4),f"Solving the two simultaneous congruences gives the first common ring at {sol} minutes, i.e. {sol}.","bells_delay",{"kind":"bells_delay","intervals":list(intervals),"offsets":list(offsets)},audit_kind="ch610",rng=rng)
    # equal distribution packs hard: quantities, pack size = HCF, number packs?
    for i,qs in enumerate([(96,144,192),(75,125,175),(108,162,216),(64,96,128)]):
        h=0
        for x in qs: h=math.gcd(h,x)
        packs=sum(x//h for x in qs); nm=ctx(i+280)
        add(cands,CH,"HARD",f"In {nm}, quantities {qs[0]}, {qs[1]} and {qs[2]} items must be packed into identical bundles of the largest possible size (same size for all three). How many bundles are formed in total?",str(packs),opts(packs,3),f"Bundle size is HCF={h}; total bundles={packs}, i.e. {packs}.","packs_hard",{"kind":"equal_packs_total","qs":list(qs)},audit_kind="ch610",rng=rng)
    # missing number from HCF LCM and ratio hard
    for i,(ra,rb,l) in enumerate([(3,5,60),(4,7,84),(2,9,72),(5,8,120)]):
        # numbers k*ra,k*rb coprime ratio => lcm=k*ra*rb = l => k
        k=l//(ra*rb)
        if k*ra*rb!=l: continue
        nm=ctx(i+300)
        add(cands,CH,"HARD",f"In {nm}, two coprime-ratio numbers are in the ratio {ra}:{rb} and have LCM {l}. What is the smaller of the two numbers?",str(k*ra),opts(k*ra,4),f"LCM=k×{ra}×{rb}={l} gives k={k}; the smaller number is {k*ra}, i.e. {k*ra}.","ratio_missing_hard",{"kind":"ratio_pair_min","ra":ra,"rb":rb,"lcm":l},audit_kind="ch610",rng=rng)
    return cands
