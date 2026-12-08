"""Simplification candidates. Audit evaluates expressions with its own AST parser."""
from __future__ import annotations
import math, random
from fractions import Fraction
from adv_completion_common import NAMES, fmt, frac_str, add, simplify_sqrt
CH="simplification"
CTX=["billing desk","workshop ledger","sports club accounts","library purchase register","railway refund counter","school office file","warehouse invoice pile","clinic stock register","bookshop cash book","exam cell record"]
def ctx(i): return f"{NAMES[(i*5+11)%len(NAMES)]} at the {CTX[i%len(CTX)]}"
def opts(v,step=1):
    v=Fraction(v); out=[]
    for o in (step,-step,2*step):
        s=fmt(v+o)
        if s not in out: out.append(s)
    return out[:3]
def clean(fr): return (Fraction(fr)*10000).denominator==1

def simple_candidates():
    cands=[]; rng=random.Random(6102)
    # EASY arith expressions (integer)
    expr_easy=[("(12 + 8) × 5 − 14",86),("(25 − 9) × 4 + 6",70),("144 ÷ 12 + 7 × 6",54),("9² + 5 × 8",121),("(18 + 6) ÷ 4 × 9",54),("15 × 4 − 36 ÷ 6",54),("(7 + 13)² ÷ 10",40),("100 − (6 × 9) + 18",64),("8³ ÷ 16 + 9",41),("(30 ÷ 5 + 4) × 3",30),("17 + 6 × (11 − 4)",59),("225 ÷ 15 × 4 − 12",48)]
    for i,(expr,val) in enumerate(expr_easy):
        nm=ctx(i); assert eval(expr.replace("×","*").replace("÷","/").replace("−","-").replace("²","**2").replace("³","**3").replace("−","-"))==val, expr
        add(cands,CH,"EASY",f"{nm} simplifies the expression {expr} using BODMAS. What is the value of the expression?",str(val),opts(val,2),f"Applying BODMAS, {expr} simplifies to {val}, i.e. {val}.","simp_bodmas_easy",{"kind":"arith_expr","expr":expr.replace("×","*").replace("÷","/").replace("−","-").replace("²","**2").replace("³","**3").replace("−","-")},audit_kind="ch610",rng=rng)
    # fraction easy
    for i,(a,b,c,d) in enumerate([(3,4,1,6),(5,8,7,16),(2,5,3,10),(7,12,5,6),(4,9,2,3),(11,20,3,5),(6,7,1,14),(9,16,5,8)]):
        v=Fraction(a,b)+Fraction(c,d)
        if not clean(v): continue
        nm=ctx(i+20)
        add(cands,CH,"EASY",f"{nm} adds the fractions {a}/{b} and {c}/{d} in a stock calculation. What is their sum as a decimal fraction?",fmt(v),opts(v,Fraction(1,12) if v.denominator==12 else 1),f"{a}/{b}+{c}/{d}={fmt(v)}, i.e. {fmt(v)}.","simp_frac_add",{"kind":"arith_expr","expr":f"{a}/{b}+{c}/{d}"},audit_kind="ch610",rng=rng)
    # percent easy
    for i,(p,N) in enumerate([(25,240),(40,150),(15,200),(60,90),(35,160),(12,250),(45,120),(80,75)]):
        v=Fraction(p*N,100); nm=ctx(i+40)
        add(cands,CH,"EASY",f"{nm} works out {p}% of {N} for a discount entry. What is {p}% of {N}?",fmt(v),opts(v,5),f"{p}% of {N} is {fmt(v)}, i.e. {fmt(v)}.","simp_percent",{"kind":"percent_of","p":p,"N":N},audit_kind="ch610",rng=rng)
    # sqrt/cbrt perfect easy
    for i,(a,b_,c) in enumerate([(49,3,16),(81,2,25),(64,4,36),(121,3,9),(36,5,49),(100,2,64),(25,6,81),(144,2,16)]):
        v=math.isqrt(a)+b_*math.isqrt(c) if False else None
        # expression sqrt(a) + b * sqrt?? use sqrt(a)+cbrt(b^3?) simpler values: sqrt(a) + b where b given cube root result third param naming messy; reframe: sqrt(a) + d, where d listed
        pass
    for i,(a,d) in enumerate([(49,14),(81,9),(64,12),(121,6),(36,23),(100,7),(25,31),(144,5)]):
        nm=ctx(i+60); v=math.isqrt(a)+d
        add(cands,CH,"EASY",f"{nm} evaluates √{a} + {d} in a measurement note. What is the value of √{a} + {d}?",str(v),opts(v,2),f"√{a}={math.isqrt(a)}, so the sum is {v}, i.e. {v}.","simp_sqrt_easy",{"kind":"sqrt_const","a":a,"b":d},audit_kind="ch610",rng=rng)
    # powers easy
    for i,(a,b) in enumerate([(2,5),(3,3),(5,2),(2,8),(4,3),(10,2),(3,4),(2,6)]):
        nm=ctx(i+80); v=a**b
        add(cands,CH,"EASY",f"{nm} computes the power {a}^{b} for a stock doubling note. What is {a}^{b}?",str(v),opts(v,max(1,v//10)),f"{a}^{b}={v}, i.e. {v}.","simp_pow_easy",{"kind":"pow_val","a":a,"b":b},audit_kind="ch610",rng=rng)
    # decimal easy
    for i,(a,b,c) in enumerate([("2.5","1.4","3.2"),("7.8","2.6","1.5"),("4.25","0.75","6"),("9.6","3.2","2.4"),("1.8","2.7","4.1")]):
        v=Fraction(a)+Fraction(b)*Fraction(c)
        if not clean(v): continue
        nm=ctx(i+100)
        add(cands,CH,"EASY",f"{nm} simplifies the decimal calculation {a} + {b} × {c} following BODMAS. What is the result?",fmt(v),opts(v,Fraction(1,2)),f"By BODMAS the decimal value is {fmt(v)}, i.e. {fmt(v)}.","simp_decimal_easy",{"kind":"arith_expr","expr":f"{a}+{b}*{c}"},audit_kind="ch610",rng=rng)

    # MEDIUM nested brackets fractions
    cases=[("((5/8+3/4)×16−7)",15),("(7/9+5/6)×18÷5",None),("(3/4×28−9)÷3",4),("((9/10−2/5)×20+6)",16),("(5/6+7/12)×24−18",16),("((13/15−4/5)×60÷4)",None),("(11/12+7/18)×36÷13",None)]
    for i,(expr,_) in enumerate(cases):
        v=eval(expr.replace("×","*").replace("÷","/").replace("−","-"))
        v=Fraction(v).limit_denominator(1000)
        if not clean(v): continue
        nm=ctx(i+120)
        add(cands,CH,"MEDIUM",f"{nm} simplifies {expr} step by step, clearing brackets first. What value does the expression take?",fmt(v),opts(v,1),f"Simplifying the bracketed fractional expression gives {fmt(v)}, i.e. {fmt(v)}.","simp_bracket_frac",{"kind":"arith_expr","expr":expr.replace("×","*").replace("÷","/").replace("−","-")},audit_kind="ch610",rng=rng)
    # mixed operations with roots perfect
    for i,(a,b,c,d) in enumerate([(144,3,25,7),(81,4,36,5),(100,2,49,9),(64,5,16,3),(121,6,25,4),(49,3,81,8)]):
        v=math.isqrt(a)+b*math.isqrt(c)-d  # expr sqrt(a)+b*sqrt(c)-d? wait b as multiplier param naming: use second as multiplier
        # Actually define expression: √a + b×√c − d  -> compute
        v=math.isqrt(a)+b*math.isqrt(c)-d
        nm=ctx(i+140)
        add(cands,CH,"MEDIUM",f"{nm} evaluates √{a} + {b}×√{c} − {d} after replacing each root by its integer value. What is the result?",str(v),opts(v,2),f"√{a}={math.isqrt(a)} and √{c}={math.isqrt(c)}, giving {v}, i.e. {v}.","simp_root_medium",{"kind":"sqrt_lin","a":a,"b":b,"c":c,"d":d},audit_kind="ch610",rng=rng)
    # exponent laws medium
    for i,(a,b,c) in enumerate([(2,7,3),(3,5,2),(5,4,2),(2,9,4),(4,3,1),(6,4,2)]):
        v=Fraction(a**(b-c)) if b>=c else Fraction(1,a**(c-b))
        if not clean(v): continue
        nm=ctx(i+160)
        add(cands,CH,"MEDIUM",f"{nm} simplifies {a}^{b} ÷ {a}^{c} using the quotient law of exponents. What is the simplified value?",fmt(v),opts(v,3),f"{a}^{b}÷{a}^{c}={a}^{b-c}={fmt(v)}, i.e. {fmt(v)}.","simp_exp_law",{"kind":"pow_quotient","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    # nested fraction medium: 1+ 1/(1+1/(...)) ladder
    for i,ladder in enumerate([[2,3],[3,2,4],[2,2,3,2],[4,3,2],[2,5,3],[3,3,3]]):
        # continued fraction 1+1/(a1+1/(a2+...))? define value bottom-up: v=last; for a reversed: v=a+1/v ; final maybe 1+...
        v=Fraction(ladder[-1])
        for a in reversed(ladder[:-1]): v=Fraction(a)+Fraction(1,v)
        if not clean(v): continue
        nm=ctx(i+180); expr="1 + 1/("+ " + ".join(map(str,ladder)) +")" # not literal; instead build textual nested
        # Build text:  a1 + 1/(a2 + 1/(a3 ...))
        txt=str(ladder[-1])
        for a in reversed(ladder[:-1]): txt=f"{a} + 1/({txt})"
        if not clean(v): continue
        add(cands,CH,"MEDIUM",f"{nm} evaluates the nested fraction {txt} from the innermost bracket outward. What is its value?",fmt(v),opts(v,Fraction(1,3)),f"Working from the innermost fraction upward gives {fmt(v)}, i.e. {fmt(v)}.","simp_nested_med",{"kind":"continued","ladder":ladder},audit_kind="ch610",rng=rng)
    # surd sum easy-med: sqrt(12)+sqrt(27) etc answer surd form, options surds
    for i,(x,y) in enumerate([(12,27),(8,18),(20,45),(28,63),(50,18),(32,72)]):
        # sqrt(x)+sqrt(y)=k*sqrt(m)
        kx,mx=simplify_sqrt(x); ky,my=simplify_sqrt(y)
        if mx!=my: continue
        from adv_completion_common import surd as surd_fn
        ans=surd_fn(kx+ky,mx)
        distract=[surd_fn(kx+ky+1,mx),surd_fn(abs(kx-ky)+1,mx),surd_fn(kx+ky,mx+5)]
        nm=ctx(i+200)
        add(cands,CH,"MEDIUM",f"{nm} simplifies √{x} + √{y} by writing each root in the form k√m with the same radicand. What is the simplified surd?",ans,distract,f"√{x}+√{y} simplifies to {ans}, i.e. {ans}.","simp_surd_sum",{"kind":"surd_sum","x":x,"y":y},audit_kind="ch610",rng=rng)
    # BODMAS medium decimal/fraction mixed via expr generation random ints
    for i in range(14):
        a=rng.randint(6,40); b=rng.randint(3,15); c=rng.randint(4,20); d=rng.randint(2,9)
        expr=f"({a}+{b}×{c})÷{d}" if (a+b*c)%d==0 else f"({a}×{c}−{b*3})÷{d}"
        v=eval(expr.replace("×","*").replace("÷","/").replace("−","-").replace("−","-"))
        if not clean(Fraction(v)): continue
        nm=ctx(i+220)
        add(cands,CH,"MEDIUM",f"{nm} tackles the mixed calculation {expr} in a quarterly worksheet. What is the exact value?",fmt(Fraction(v)),opts(Fraction(v),2),f"Evaluating {expr} with correct precedence gives {fmt(Fraction(v))}, i.e. {fmt(Fraction(v))}.","simp_mixed_med",{"kind":"arith_expr","expr":expr.replace("×","*").replace("÷","/").replace("−","-").replace("−","-")},audit_kind="ch610",rng=rng)

    # HARD continued fraction deeper
    for i,ladder in enumerate([[2,3,4,2],[3,2,5,3],[2,2,3,4,2],[4,3,2,3],[2,5,2,3,2],[3,4,3,2]]):
        v=Fraction(ladder[-1])
        for a in reversed(ladder[:-1]): v=Fraction(a)+Fraction(1,v)
        if v.denominator>20 and not clean(v):
            # answer as fraction string is fine
            pass
        nm=ctx(i+240); txt=str(ladder[-1])
        for a in reversed(ladder[:-1]): txt=f"{a} + 1/({txt})"
        from adv_completion_common import frac_str as fs
        ans=fs(v)
        distract=[fs(v+Fraction(1,10)),fs(v-Fraction(1,10)),fs(v+Fraction(1,3))]
        add(cands,CH,"HARD",f"{nm} evaluates the deep nested fraction {txt} by collapsing it from the bottom layer upward. What is the exact fractional value?",ans,distract,f"Collapsing the nested fraction layer by layer gives {ans}, i.e. {ans}.","simp_nested_hard",{"kind":"continued","ladder":ladder},audit_kind="ch610",rng=rng)
    # telescoping surd reciprocals hard: sum_{k=s}^{s+n-1} 1/(sqrt(k)+sqrt(k+1)) = sqrt(s+n)-sqrt(s)
    for i,(s,n) in enumerate([(3,5),(8,7),(15,9),(24,8),(5,11),(10,13)]):
        from adv_completion_common import surd as surd_fn
        # answer sqrt(s+n)-sqrt(s) simplified may be diff of surds; use text form with simplified each
        def s_text(v):
            k,m=simplify_sqrt(v)
            if m==1: return str(k)
            return f"{k}√{m}" if k!=1 else f"√{m}"
        ans=f"{s_text(s+n)} − {s_text(s)}"
        # distractors swap terms
        distract=[f"{s_text(s+n)} + {s_text(s)}", f"{s_text(s+n-1)} − {s_text(s)}", f"{s_text(s+n)} − {s_text(s+1)}"]
        nm=ctx(i+260)
        add(cands,CH,"HARD",f"{nm} sums the reciprocal surds 1/(√{s}+√{s+1}) + 1/(√{s+1}+√{s+2}) + … up to the term with √{s+n}, rationalising each term. What does the whole sum simplify to?",ans,distract,f"Each term rationalises to a difference of consecutive roots and the sum telescopes to {ans}, i.e. {ans}.","simp_telescope",{"kind":"telescope","s":s,"n":n},audit_kind="ch610",rng=rng)
    # geometric power sum hard: (x^{k+1}-1)/(x-1) type via direct sum 2^0+...+2^n
    for i,(a,n) in enumerate([(2,8),(3,5),(2,10),(5,4),(3,6),(2,12)]):
        v=sum(a**k for k in range(n+1)); nm=ctx(i+280)
        add(cands,CH,"HARD",f"{nm} adds the geometric progression 1 + {a} + {a}² + … up to {a}^{n}. What is the sum of this geometric series?",str(v),opts(v,16),f"The geometric sum formula (or direct addition) gives {v}, i.e. {v}.","simp_geosum",{"kind":"geosum","a":a,"n":n},audit_kind="ch610",rng=rng)
    # surd rationalisation hard: (sqrt(a)+sqrt(b))/(sqrt(a)-sqrt(b)) simplified numeric value when a-b divides... compute float then express? choose values giving integer: (5+? ) use (√9+√4)/(√9-√4)=(3+2)/(3-2)=5 trivial roots avoid: (√25+√9)/(√25-√9)=8/16=1/2 ; (√49+√16)/(√49-√16)=11/3 fraction
    for i,(a,b) in enumerate([(25,9),(49,16),(36,9),(81,36),(64,16),(100,36)]):
        v=Fraction(math.isqrt(a)+math.isqrt(b), math.isqrt(a)-math.isqrt(b))
        nm=ctx(i+300)
        add(cands,CH,"HARD",f"{nm} rationalises the quotient (√{a} + √{b}) ÷ (√{a} − √{b}) by replacing each root with its integer value. What is the simplified value?",frac_str(v),[frac_str(v+Fraction(1,2)),frac_str(v-Fraction(1,2)),frac_str(v+1)],f"√{a}={math.isqrt(a)} and √{b}={math.isqrt(b)}, so the quotient is {frac_str(v)}, i.e. {frac_str(v)}.","simp_rationalise",{"kind":"surd_quotient","a":a,"b":b},audit_kind="ch610",rng=rng)
    # hard multi-step BODMAS with fractions powers roots combined expr string (auditor AST)
    hard_exprs=[("(7/12+5/18)×(36÷(8−5))−9/4",None),("(9/14−3/7)×56÷(2³−4)",None),("((5/6)²+(7/12)²)×144÷25",None),("(13/20+9/10)×40−(3/8×64)",None),("√196×(5/7+9/14)−18÷3",None)]
    for i,(expr,_) in enumerate(hard_exprs):
        ev=expr.replace("×","*").replace("÷","/").replace("−","-").replace("²","**2").replace("³","**3").replace("−","-").replace("√196","14")
        v=Fraction(eval(ev)).limit_denominator(1000)
        if not clean(v): continue
        nm=ctx(i+320)
        add(cands,CH,"HARD",f"{nm} works through the combined-operation challenge {expr} without a calculator. What is the exact simplified value?",fmt(v),opts(v,1),f"Simplifying the combined fractional and power operations gives {fmt(v)}, i.e. {fmt(v)}.","simp_combined_hard",{"kind":"arith_expr","expr":ev},audit_kind="ch610",rng=rng)
    # hard exponent tower-lite: (2^3)^2 /2^4 etc
    for i,(a,b,c) in enumerate([(2,3,4),(3,2,5),(2,4,3),(5,2,3)]):
        v=a**(b*2-c); nm=ctx(i+340)
        expr_txt=f"({a}^{b})² ÷ {a}^{c}"
        add(cands,CH,"HARD",f"{nm} simplifies the exponent expression {expr_txt} into a single power before evaluating it. What is the value?",str(v),opts(v,4),f"({a}^{b})²÷{a}^{c}={a}^{b*2-c}={v}, i.e. {v}.","simp_pow_hard",{"kind":"pow_tower","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    return cands
