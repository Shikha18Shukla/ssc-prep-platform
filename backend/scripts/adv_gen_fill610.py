"""Fill candidates for Ch6-10 surplus using auditor-supported kinds."""
from __future__ import annotations
import math, random
from fractions import Fraction
from adv_completion_common import NAMES, fmt, frac_str, add, simplify_sqrt, surd as surd_fn
def opts(v,step=1):
    v=Fraction(v); out=[]
    for o in (step,-step,2*step):
        s=fmt(v+o)
        if s not in out: out.append(s)
    return out[:3]
def is_p(n):
    if n<2: return False
    i=2
    while i*i<=n:
        if n%i==0: return False
        i+=1 if i==2 else 2
    return True
def fcount(n): return sum(1 for d in range(1,n+1) if n%d==0)
def fsum(n): return sum(d for d in range(1,n+1) if n%d==0)
WORDS=["morning register","evening batch note","weekly summary sheet","practical class file","revision worksheet","mock drill record","term-end report","attendance annexure","stock verification note","practice set folder"]
def ctx(i,base=0):
    return f"{NAMES[(i*13+base)%len(NAMES)]}'s {WORDS[(i+base)%len(WORDS)]} (entry {i//10+1})"
def tz(n):
    c=0
    while n>=5: n//=5; c+=n
    return c

def fill610_candidates():
    cands=[]; rng=random.Random(6109)
    # ---------- NUMBER SYSTEM fill ----------
    CH="number-system"
    for i in range(40):
        n=rng.randint(60,900); d=rng.choice([3,4,5,6,7,8,9,11,12,13]); v=n%d; nm=ctx(i,1)
        add(cands,CH,"EASY",f"In {nm} of recovered slips, the integer {n} is tested against divisor {d}. What remainder is produced?",str(v),opts(v),f"Dividing gives remainder {v}, i.e. {v}.","nsf_rem",{"kind":"rem_direct","n":n,"d":d},audit_kind="ch610",rng=rng)
    for i in range(30):
        n=rng.randint(1000,9999); v=sum(map(int,str(n))); nm=ctx(i,2)
        add(cands,CH,"EASY",f"{nm} asks the class to add the separate digits of the four-digit number {n}. What digit total is obtained?",str(v),opts(v),f"Digit sum of {n} is {v}, i.e. {v}.","nsf_digit_sum",{"kind":"digit_sum","n":n},audit_kind="ch610",rng=rng)
    for i in range(30):
        n=rng.choice([16,20,24,27,32,36,40,42,48,54,56,60,64,72,80,84,90,96,100,108]); v=fcount(n); nm=ctx(i,3)
        add(cands,CH,"EASY",f"In {nm}, all positive divisors of {n} are listed on a slate. How many divisors are written?",str(v),opts(v),f"{n} has {v} positive divisors, i.e. {v}.","nsf_fcount",{"kind":"factor_count","n":n},audit_kind="ch610",rng=rng)
    for i in range(24):
        a=rng.choice([2,3,4,5,6,7,8,9]); b=rng.randint(2,9); v=pow(a,b,10); nm=ctx(i,4)
        add(cands,CH,"EASY",f"{nm} in the cycle-pattern lesson raises {a} to power {b}. What is the last digit of {a}^{b}?",str(v),opts(v),f"The cycle gives unit digit {v}, i.e. {v}.","nsf_unit",{"kind":"unit_digit","terms":[[a,b]]},audit_kind="ch610",rng=rng)
    for i in range(24):
        lo=rng.randint(1,120); hi=lo+rng.randint(40,140); v=sum(1 for x in range(lo,hi+1) if math.isqrt(x)**2==x); nm=ctx(i,5)
        add(cands,CH,"EASY",f"{nm} scans the integers from {lo} through {hi} for square entries. How many perfect squares occur in that scan?",str(v),opts(v),f"There are {v} perfect squares in the interval, i.e. {v}.","nsf_sqcount",{"kind":"squares_count","lo":lo,"hi":hi},audit_kind="ch610",rng=rng)
    # medium
    for i in range(36):
        a=rng.choice([2,3,4,5,6,7,8,9]); b=rng.randint(15,90); m=rng.choice([7,8,9,11,13]); v=pow(a,b,m); nm=ctx(i,6)
        add(cands,CH,"MEDIUM",f"In {nm}, the cyclic remainder method is applied to {a}^{b} modulo {m}. Which remainder is obtained?",str(v),opts(v),f"Modular reduction gives {v}, i.e. {v}.","nsf_modpow",{"kind":"mod_pow","a":a,"b":b,"m":m},audit_kind="ch610",rng=rng)
    for i in range(30):
        n=rng.choice([96,108,120,144,168,180,192,210,216,240,252,288,300,315,324,360,396,420,432,450,480,504,540,576,600,630,660,720,756,840]); v=fsum(n); nm=ctx(i,7)
        add(cands,CH,"MEDIUM",f"{nm} totals every divisor of {n}, counting {n} itself, in the divisor-sum exercise. What total is reached?",str(v),opts(v,12),f"Sum of positive divisors of {n} is {v}, i.e. {v}.","nsf_fsum",{"kind":"factor_sum","n":n},audit_kind="ch610",rng=rng)
    for i in range(28):
        first=rng.randint(4,60); k=rng.choice([3,4,5,6]); nums=list(range(first,first+k)); tot=sum(nums); nm=ctx(i,8)
        add(cands,CH,"MEDIUM",f"{nm} records a run of {k} successive integers adding to {tot}. What is the final integer of the run?",str(nums[-1]),opts(nums[-1]),f"The run is {nums[0]} to {nums[-1]}; the final integer is {nums[-1]}, i.e. {nums[-1]}.","nsf_consec",{"kind":"consecutive","k":k,"total":tot,"ask":"largest"},audit_kind="ch610",rng=rng)
    for i in range(28):
        lo=rng.randint(2,160); hi=lo+rng.randint(30,110); v=sum(1 for x in range(lo,hi+1) if is_p(x)); nm=ctx(i,9)
        add(cands,CH,"MEDIUM",f"{nm} in the prime-number hunt counts primes lying between {lo} and {hi} inclusive. How many are found?",str(v),opts(v),f"The interval contains {v} primes, i.e. {v}.","nsf_primecount",{"kind":"prime_count","lo":lo,"hi":hi},audit_kind="ch610",rng=rng)
    # hard
    for i in range(30):
        a=rng.choice([2,3,5,6,7,8,9]); b=rng.randint(80,220); m=rng.choice([7,9,11,13]); v=pow(a,b,m); nm=ctx(i,10)
        add(cands,CH,"HARD",f"{nm} tackles the long exponent {a}^{b} in an olympiad-style drill and reduces it modulo {m} by cycles. What remainder survives?",str(v),opts(v),f"Cycle reduction modulo {m} leaves {v}, i.e. {v}.","nsf_modpow_hard",{"kind":"mod_pow","a":a,"b":b,"m":m},audit_kind="ch610",rng=rng)
    for i in range(26):
        N=rng.choice([180,240,300,360,420,500,600]); divs=rng.choice([[3,4],[4,9],[6,8],[5,7],[8,15],[9,12],[7,10]]); v=sum(1 for x in range(1,N+1) if any(x%d==0 for d in divs)); nm=ctx(i,11)
        add(cands,CH,"HARD",f"{nm} applies inclusion-exclusion up to {N} for divisors {divs[0]} and {divs[1]} in a sieve exercise. How many integers qualify?",str(v),opts(v,4),f"Inclusion-exclusion gives {v} qualifying integers, i.e. {v}.","nsf_countdiv",{"kind":"count_divisible","N":N,"divisors":divs},audit_kind="ch610",rng=rng)
    for i in range(24):
        n=rng.choice([35,40,45,50,55,60,65,70,75,80,85,90,95,100,110,120,130,150]); v=tz(n); nm=ctx(i,12)
        add(cands,CH,"HARD",f"{nm} expands {n}! in a factorial-zeros challenge and counts only the factors of five. How many terminal zeroes appear?",str(v),opts(v,2),f"The factorial {n}! ends with {v} zeroes, i.e. {v}.","nsf_tz",{"kind":"trailing_zeros","n":n},audit_kind="ch610",rng=rng)
    for i in range(24):
        n=rng.randint(16,30); v=sum(k*k for k in range(1,n+1)); nm=ctx(i,13)
        add(cands,CH,"HARD",f"{nm} sums the square numbers from 1² all the way to {n}² in a series marathon. What grand total results?",str(v),opts(v,20),f"The sum of squares to {n} is {v}, i.e. {v}.","nsf_sumsq",{"kind":"sum_squares","n":n},audit_kind="ch610",rng=rng)
    for i in range(20):
        sol=rng.randint(20,180); mods=rng.choice([(3,5,8),(4,7,9),(3,8,11),(5,6,7),(4,9,10)]); rems=[sol%m for m in mods]; nm=ctx(i,14)
        if sol!=next((x for x in range(1,2000) if all(x%m==r for m,r in zip(mods,rems))),None):
            continue
        add(cands,CH,"HARD",f"{nm} hunts the least positive integer leaving remainders {rems[0]}, {rems[1]} and {rems[2]} upon division by {mods[0]}, {mods[1]} and {mods[2]} respectively. What is that least integer?",str(sol),opts(sol,3),f"The simultaneous congruences first meet at {sol}, i.e. {sol}.","nsf_crt",{"kind":"crt","moduli":list(mods),"remainders":rems},audit_kind="ch610",rng=rng)

    # ---------- SIMPLIFICATION fill ----------
    CH="simplification"
    for i in range(44):
        a=rng.randint(4,60); b=rng.randint(3,30); c=rng.randint(4,25); d=rng.randint(2,15)
        style=i%4
        if style==0: expr_py=f"({a}+{b})*{c}-{d}"; expr_txt=expr_py.replace("*","×")
        elif style==1: expr_py=f"{a*c}-{b}//{rng.choice([1])}" ; expr_py=f"{a*c}-{b}"; expr_txt=expr_py
        elif style==2: expr_py=f"({a}*{b})//{d}";
        else: expr_py=f"{a}+{b}*{c}//{d}" if False else f"{a}+{b}*{c}"
        if style==2:
            if (a*b)%d: continue
            expr_txt=f"({a} × {b}) ÷ {d}"
        elif style==3:
            expr_txt=f"{a} + {b} × {c}"
        v=Fraction(eval(expr_py.replace("//","/"))) if style!=2 else Fraction(a*b,d)
        if style==1: v=Fraction(a*c-b)
        if not (v*10000).denominator==1: continue
        nm=ctx(i,21)
        add(cands,CH,"EASY",f"{nm} performs the quick BODMAS drill: simplify {expr_txt}. What value emerges?",fmt(v),opts(v,3),f"Correct precedence gives {fmt(v)}, i.e. {fmt(v)}.","simpf_easy",{"kind":"arith_expr","expr":expr_py.replace("//","/")},audit_kind="ch610",rng=rng)
    for i in range(36):
        p=rng.choice([10,15,20,25,30,35,40,45,50,60,70,75,80]); N=rng.choice([80,90,120,140,160,180,200,240,250,300,360,400,450,500,600]); v=Fraction(p*N,100); nm=ctx(i,22)
        add(cands,CH,"EASY",f"{nm} converts a percentage entry: work out {p}% of {N} precisely. What number is obtained?",fmt(v),opts(v,5),f"{p}% of {N} equals {fmt(v)}, i.e. {fmt(v)}.","simpf_pct",{"kind":"percent_of","p":p,"N":N},audit_kind="ch610",rng=rng)
    for i in range(36):
        a=rng.choice([4,9,16,25,36,49,64,81,100,121,144,169,196,225]); d=rng.randint(3,40); v=math.isqrt(a)+d; nm=ctx(i,23)
        add(cands,CH,"EASY",f"{nm} reads the measurement line √{a} + {d} from a worksheet scrap. What is its exact value?",str(v),opts(v,2),f"√{a}={math.isqrt(a)} making the total {v}, i.e. {v}.","simpf_sqrt",{"kind":"sqrt_const","a":a,"b":d},audit_kind="ch610",rng=rng)
    # medium fraction templates
    for i in range(40):
        b=rng.choice([4,5,8,10,12,15,20]); a=rng.randint(1,b-1); d=rng.choice([3,6,8,12,16,20]); cc=rng.randint(1,d-1); k=rng.choice([12,18,24,30,36,48,60])
        v=(Fraction(a,b)+Fraction(cc,d))*k
        if not (v*100).denominator==1: continue
        nm=ctx(i,24); expr_py=f"({a}/{b}+{cc}/{d})*{k}"
        add(cands,CH,"MEDIUM",f"{nm} simplifies ({a}/{b} + {cc}/{d}) × {k} by first adding the fractions inside brackets. What result follows?",fmt(v),opts(v,1),f"The bracketed sum times {k} is {fmt(v)}, i.e. {fmt(v)}.","simpf_fracmed",{"kind":"arith_expr","expr":expr_py},audit_kind="ch610",rng=rng)
    for i in range(32):
        ladder=[rng.randint(2,5) for _ in range(rng.choice([3,4]))]; v=Fraction(ladder[-1])
        for x in reversed(ladder[:-1]): v=Fraction(x)+Fraction(1,v)
        txt=str(ladder[-1])
        for x in reversed(ladder[:-1]): txt=f"{x} + 1/({txt})"
        nm=ctx(i,25)
        add(cands,CH,"MEDIUM",f"{nm} collapses the nested fraction {txt} inward-out in a ladder exercise. What exact value is reached?",frac_str(v),[frac_str(v+Fraction(1,6)),frac_str(v-Fraction(1,6)),frac_str(v+Fraction(1,3))],f"Bottom-up evaluation gives {frac_str(v)}, i.e. {frac_str(v)}.","simpf_nestedmed",{"kind":"continued","ladder":ladder},audit_kind="ch610",rng=rng)
    for i in range(30):
        a=rng.choice([2,3,4,5,6,7,8,9]); b=rng.randint(6,14); cc=rng.randint(1,b-1); v=Fraction(a)**(b-cc); nm=ctx(i,26)
        if not (v*100).denominator==1: continue
        add(cands,CH,"MEDIUM",f"{nm} applies the exponent quotient rule to {a}^{b} ÷ {a}^{cc} in a powers drill. What simplified number results?",fmt(v),opts(v,2),f"The quotient law yields {fmt(v)}, i.e. {fmt(v)}.","simpf_powq",{"kind":"pow_quotient","a":a,"b":b,"c":cc},audit_kind="ch610",rng=rng)
    # hard
    for i in range(36):
        ladder=[rng.randint(2,5) for _ in range(rng.choice([5,6]))]; v=Fraction(ladder[-1])
        for x in reversed(ladder[:-1]): v=Fraction(x)+Fraction(1,v)
        txt=str(ladder[-1])
        for x in reversed(ladder[:-1]): txt=f"{x} + 1/({txt})"
        nm=ctx(i,27)
        add(cands,CH,"HARD",f"{nm} faces the deep continued-fraction ladder {txt} in a final-round drill. What fractional value does it equal?",frac_str(v),[frac_str(v+Fraction(1,12)),frac_str(v-Fraction(1,12)),frac_str(v+Fraction(1,4))],f"Layer-by-layer collapse gives {frac_str(v)}, i.e. {frac_str(v)}.","simpf_nestedhard",{"kind":"continued","ladder":ladder},audit_kind="ch610",rng=rng)
    for i in range(28):
        a=rng.choice([2,3,5]); n=rng.randint(4,12); v=sum(a**k for k in range(n+1)); nm=ctx(i,28)
        add(cands,CH,"HARD",f"{nm} sums the geometric run 1 + {a} + {a}² + … + {a}^{n} in a series challenge. What total is accumulated?",str(v),opts(v,24),f"The geometric sum is {v}, i.e. {v}.","simpf_geo",{"kind":"geosum","a":a,"n":n},audit_kind="ch610",rng=rng)
    for i in range(28):
        s=rng.randint(2,30); n=rng.randint(4,14);
        def st(v):
            kk,m=simplify_sqrt(v); return str(kk) if m==1 else (f"{kk}√{m}" if kk!=1 else f"√{m}")
        ans=f"{st(s+n)} − {st(s)}"; nm=ctx(i,29)
        add(cands,CH,"HARD",f"{nm} rationalises and adds the telescoping surds beginning 1/(√{s}+√{s+1}) and ending with the term involving √{s+n}. To what does the sum reduce?",ans,[f"{st(s+n)} + {st(s)}",f"{st(s+n)} − {st(s+2)}",f"{st(s+n+1)} − {st(s)}"],f"The telescoped sum reduces to {ans}, i.e. {ans}.","simpf_telescope",{"kind":"telescope","s":s,"n":n},audit_kind="ch610",rng=rng)

    # ---------- HCF fill ----------
    CH="hcf-and-lcm"
    for i in range(40):
        g=rng.randint(3,30); x=rng.randint(2,12); y=rng.randint(2,12)
        if math.gcd(x,y)!=1: continue
        a,b=g*x,g*y; nm=ctx(i,31)
        add(cands,CH,"EASY",f"{nm} writes the pair {a} and {b} on appeal cards. What is their greatest common divisor?",str(g),opts(g),f"The HCF of {a} and {b} is {g}, i.e. {g}.","hcff_hcf",{"kind":"hcf2","a":a,"b":b},audit_kind="ch610",rng=rng)
        add(cands,CH,"EASY",f"{nm} then asks for the least common multiple of {a} and {b} in the same exercise. What LCM is obtained?",str(g*x*y),opts(g*x*y,6),f"LCM({a},{b})={g*x*y}, i.e. {g*x*y}.","hcff_lcm",{"kind":"lcm2","a":a,"b":b},audit_kind="ch610",rng=rng)
    for i in range(30):
        intervals=rng.sample(range(6,40),3); L=math.lcm(*intervals); nm=ctx(i,32)
        add(cands,CH,"MEDIUM",f"{nm} synchronises three machines cycling every {intervals[0]}, {intervals[1]} and {intervals[2]} minutes. After how many minutes do they first coincide?",str(L),opts(L,10),f"First coincidence is at the LCM, {L} minutes, i.e. {L}.","hcff_lcm3",{"kind":"lcm_list","nums":intervals},audit_kind="ch610",rng=rng)
    for i in range(30):
        g=rng.randint(4,20); parts=[g*rng.randint(2,9) for _ in range(3)]; h=0
        for x in parts: h=math.gcd(h,x)
        nm=ctx(i,33)
        if h==0: continue
        add(cands,CH,"MEDIUM",f"{nm} seeks the longest common measuring rod for lengths {parts[0]}, {parts[1]} and {parts[2]} cm. What length is that rod?",str(h),opts(h,2),f"The common measure is the HCF {h} cm, i.e. {h}.","hcff_hcf3",{"kind":"hcf_list","nums":parts},audit_kind="ch610",rng=rng)
    for i in range(26):
        h=rng.randint(5,30); dd=rng.randint(2,12); dd2=rng.randint(2,12)
        if math.gcd(dd,dd2)!=1: continue
        a,b=h*dd,h*dd2; L=h*dd*dd2; nm=ctx(i,34)
        add(cands,CH,"HARD",f"{nm} reconstructs two numbers from HCF {h}, LCM {L} and difference {abs(b-a)}. What is their sum?",str(a+b),opts(a+b,10),f"The numbers are {a} and {b}; their sum is {a+b}, i.e. {a+b}.","hcff_pairdiff",{"kind":"pair_from_hl_diff","h":h,"l":L,"diff":abs(b-a)},audit_kind="ch610",rng=rng)
    for i in range(26):
        mods=rng.sample(range(6,30),3); r=rng.randint(1,10); nm=ctx(i,35)
        if any(r>=m for m in mods): continue
        L=math.lcm(*mods)
        add(cands,CH,"HARD",f"{nm} searches just above {L} for a number leaving remainder {r} under every divisor {mods[0]}, {mods[1]} and {mods[2]}. Which number is found?",str(L+r),opts(L+r,5),f"The first such number is LCM plus remainder = {L+r}, i.e. {L+r}.","hcff_smallrem",{"kind":"smallest_with_remainder","mods":mods,"r":r},audit_kind="ch610",rng=rng)
    for i in range(24):
        h=rng.randint(3,15); M=rng.choice([12,20,30,42]);
        cnt=sum(1 for a in range(1,h*h*M+1) if h*h*M%a==0 and a<h*h*M//a and math.gcd(a,h*h*M//a)==h)
        nm=ctx(i,36)
        add(cands,CH,"HARD",f"{nm} counts unordered factor pairs of {h*h*M} whose HCF is exactly {h} (distinct partners). How many pairs are there?",str(cnt),opts(cnt),f"Counting coprime reduced factor pairs gives {cnt}, i.e. {cnt}.","hcff_paircount",{"kind":"pair_count_product","product":h*h*M,"h":h},audit_kind="ch610",rng=rng)

    # ---------- ALGEBRA fill ----------
    CH="algebra"
    for i in range(40):
        a=rng.randint(1,5); b=rng.randint(-9,9); c=rng.randint(-15,20); x=rng.randint(-4,7); v=a*x*x+b*x+c; nm=ctx(i,41)
        add(cands,CH,"EASY",f"{nm} substitutes x={x} into the quadratic expression {a}x² {'+' if b>=0 else '−'} {abs(b)}x {'+' if c>=0 else '−'} {abs(c)}. What value appears?",str(v),opts(v,3),f"Substitution gives {v}, i.e. {v}.","algf_eval",{"kind":"eval_poly","coeffs":[a,b,c],"x":x},audit_kind="ch610",rng=rng)
    for i in range(30):
        a=rng.randint(2,20); x=rng.randint(-8,15); b=rng.randint(-10,20); c=a*x+b; nm=ctx(i,42)
        if c<=0: continue
        add(cands,CH,"EASY",f"{nm} solves {a}x {'+' if b>=0 else '−'} {abs(b)} = {c} in a linear-equation sprint. What is x?",str(x),opts(x),f"Isolating x gives x={x}, i.e. {x}.","algf_linear",{"kind":"linear_solve","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    for i in range(30):
        x=rng.choice([2,3,4,5,6,7]); pwr=rng.choice([2,3]); v=x**pwr+Fraction(1,x**pwr); s=x+Fraction(1,x); nm=ctx(i,43)
        add(cands,CH,"MEDIUM",f"{nm} climbs from x+1/x={frac_str(s)} to the next power sum. What is x^{pwr}+1/x^{pwr}?",frac_str(v),[frac_str(v+1),frac_str(v-1),frac_str(v+2)],f"The power sum is {frac_str(v)}, i.e. {frac_str(v)}.","algf_recip",{"kind":"recip_power","x":str(x),"power":pwr},audit_kind="ch610",rng=rng)
    for i in range(30):
        a=rng.randint(3,20); b=rng.randint(2,19)
        if a==b: continue
        v=a*a+b*b; nm=ctx(i,44)
        add(cands,CH,"MEDIUM",f"{nm} is told a+b={a+b} and ab={a*b}. What is a²+b² from the square identity?",str(v),opts(v,8),f"a²+b²=(a+b)²−2ab={v}, i.e. {v}.","algf_sumprod",{"kind":"sumprod_sq","a":a,"b":b},audit_kind="ch610",rng=rng)
    for i in range(28):
        x=rng.choice([2,3,4,5,6]); pwr=rng.choice([4,5,6]); v=x**pwr+Fraction(1,x**pwr); s=x+Fraction(1,x); nm=ctx(i,45)
        add(cands,CH,"HARD",f"{nm} continues the reciprocal power ladder from x+1/x={frac_str(s)} up to the {pwr}th power. What is x^{pwr}+1/x^{pwr}?",frac_str(v),[frac_str(v+16),frac_str(v-16),frac_str(v+40)],f"Successive power identities give {frac_str(v)}, i.e. {frac_str(v)}.","algf_recip_hard",{"kind":"recip_power","x":str(x),"power":pwr},audit_kind="ch610",rng=rng)
    for i in range(26):
        a=rng.randint(2,15); b=rng.randint(2,14); c=rng.randint(2,13); v=a*a+b*b+c*c; nm=ctx(i,46)
        add(cands,CH,"HARD",f"{nm} uses (a+b+c)² minus twice the pairwise sum, where a+b+c={a+b+c} and ab+bc+ca={a*b+b*c+c*a}. What is a²+b²+c²?",str(v),opts(v,8),f"The result is {v}, i.e. {v}.","algf_three",{"kind":"three_sq","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    for i in range(24):
        a=rng.randint(3,14); b=rng.randint(2,13); v=a**3+b**3; nm=ctx(i,47)
        add(cands,CH,"HARD",f"{nm} knows a+b={a+b} and ab={a*b} and needs the cube sum. What is a³+b³?",str(v),opts(v,30),f"The cube identity gives {v}, i.e. {v}.","algf_cube",{"kind":"cube_sum","a":a,"b":b},audit_kind="ch610",rng=rng)

    # ---------- QUADRATIC fill ----------
    CH="quadratic-equations"
    for i in range(40):
        r1=rng.randint(-6,12); r2=rng.randint(-6,12)
        if r1==r2 or r1==0 or r2==0: continue
        lo,hi=min(r1,r2),max(r1,r2); a=1; b=-(r1+r2); c=r1*r2; nm=ctx(i,51)
        add(cands,CH,"EASY",f"{nm} factors x² {'+' if b>=0 else '−'} {abs(b)}x {'+' if c>=0 else '−'} {abs(c)} = 0 and picks the greater root. Which root is greater?",str(hi),opts(hi),f"The roots are {r1} and {r2}; the greater is {hi}, i.e. {hi}.","quadf_larger",{"kind":"larger_root","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
        add(cands,CH,"EASY",f"{nm} next asks only for the sum of the roots of that same equation x² {'+' if b>=0 else '−'} {abs(b)}x {'+' if c>=0 else '−'} {abs(c)} = 0. What is the root sum?",fmt(Fraction(-b,a)),opts(Fraction(-b,a)),f"Vieta sum is {fmt(Fraction(-b,a))}, i.e. {fmt(Fraction(-b,a))}.","quadf_sum",{"kind":"vieta_sum","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    for i in range(34):
        r1,r2=rng.randint(1,15),rng.randint(1,15)
        if r1==r2: continue
        a=rng.choice([1,2,3]); b=-a*(r1+r2); c=a*r1*r2; known=r1; other=r2; nm=ctx(i,52)
        add(cands,CH,"MEDIUM",f"{nm} is given one root {known} of {a}x² {'+' if b>=0 else '−'} {abs(b)}x {'+' if c>=0 else '−'} {abs(c)} = 0. What is the companion root?",str(other),opts(other),f"Product of roots gives the companion root {other}, i.e. {other}.","quadf_other",{"kind":"other_root","a":a,"b":b,"c":c,"known":known},audit_kind="ch610",rng=rng)
    for i in range(30):
        r1=rng.randint(1,12); r2=rng.randint(1,12); a=1; b=-(r1+r2); c=r1*r2; s=Fraction(r1+r2); p=Fraction(r1*r2); v=s*s-2*p; nm=ctx(i,53)
        add(cands,CH,"MEDIUM",f"{nm} computes α²+β² for roots of x² {'+' if b>=0 else '−'} {abs(b)}x + {c} = 0 using Vieta. What value results?",fmt(v),opts(v,4),f"α²+β² equals {fmt(v)}, i.e. {fmt(v)}.","quadf_sumsq",{"kind":"sum_sq_roots","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    for i in range(28):
        r1=rng.randint(1,10); r2=rng.randint(1,10); t=rng.randint(1,5); a=1; b=-(r1+r2); c=r1*r2; v=Fraction(c + t*(r1+r2) + t*t); nm=ctx(i,54)
        add(cands,CH,"HARD",f"{nm} shifts both roots of x² {'+' if b>=0 else '−'} {abs(b)}x + {c} = 0 by {t} and multiplies the shifted roots. What product arises?",fmt(v),opts(v,4),f"The shifted product is {fmt(v)}, i.e. {fmt(v)}.","quadf_shiftprod",{"kind":"shifted_prod","a":a,"b":b,"c":c,"t":t},audit_kind="ch610",rng=rng)
    for i in range(26):
        r=rng.randint(1,10); o1=rng.randint(1,12); o2=rng.randint(1,12)
        if o1==r or o2==r or o1==o2: continue
        a1,b1,c1=1,-(r+o1),r*o1; a2,b2,c2=1,-(r+o2),r*o2; nm=ctx(i,55)
        add(cands,CH,"HARD",f"{nm} compares x² {'+' if b1>=0 else '−'} {abs(b1)}x + {c1} = 0 with x² {'+' if b2>=0 else '−'} {abs(b2)}x + {c2} = 0 and extracts their shared root. What is the shared root?",str(r),opts(r),f"Both equations vanish at x={r}, i.e. {r}.","quadf_common",{"kind":"common_root","a1":a1,"b1":b1,"c1":c1,"a2":a2,"b2":b2,"c2":c2},audit_kind="ch610",rng=rng)
    for i in range(24):
        r1=rng.randint(1,12); r2=rng.randint(1,12); a=1; b=-(r1+r2); c=r1*r2; s=Fraction(r1+r2); p=Fraction(r1*r2); v=s**3-3*p*s; nm=ctx(i,56)
        add(cands,CH,"HARD",f"{nm} evaluates α³+β³ for x² {'+' if b>=0 else '−'} {abs(b)}x + {c} = 0 purely through Vieta relations. What is α³+β³?",fmt(v),opts(v,20),f"The cubic root sum is {fmt(v)}, i.e. {fmt(v)}.","quadf_cubes",{"kind":"sum_cubes_vieta","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    return cands
