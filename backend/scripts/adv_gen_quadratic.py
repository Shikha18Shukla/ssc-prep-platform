"""Quadratic Equations candidates."""
from __future__ import annotations
import math, random
from fractions import Fraction
from adv_completion_common import NAMES, fmt, frac_str, add
CH="quadratic-equations"
CTX=["mock test practice file","coaching quadratic worksheet","railway arithmetic drill sheet","school maths assignment","bank exam algebra folder"]
def ctx(i): return f"{NAMES[(i*11+4)%len(NAMES)]}'s {CTX[i%len(CTX)]}"
def opts(v,step=1):
    v=Fraction(v); out=[]
    for o in (step,-step,2*step):
        s=fmt(v+o)
        if s not in out: out.append(s)
    return out[:3]
def eq_text(a,b,c):
    def term(coef,var):
        s="" if coef==1 else (str(coef) if coef!=-1 else "−")
        return f"{s}{var}"
    # simple format for a=1 mostly; generic build
    parts=[]
    if a: parts.append(f"{a}x²" if a!=1 else "x²")
    if b: parts.append(f"{'+' if b>0 else '−'} {abs(b)}x" if abs(b)!=1 else f"{'+' if b>0 else '−'} x")
    if c: parts.append(f"{'+' if c>=0 else '−'} {abs(c)}")
    return " ".join(parts)+" = 0"

def quadratic_candidates():
    cands=[]; rng=random.Random(6105)
    # EASY sum/product/discriminant from coefficients (factorable mostly but Vieta ask)
    eqs=[(1,-5,6),(1,-7,12),(1,-3,-10),(2,-10,12),(1,-9,20),(1,-11,30),(3,-15,12),(1,-4,-12)]
    for i,(a,b,c) in enumerate(eqs):
        nm=ctx(i); s=Fraction(-b,a); p=Fraction(c,a); D=b*b-4*a*c
        add(cands,CH,"EASY",f"{nm} considers the equation {eq_text(a,b,c)}. What is the sum of its roots?",fmt(s),opts(s),f"By Vieta sum of roots = −b/a = {fmt(s)}, i.e. {fmt(s)}.","quad_sum_easy",{"kind":"vieta_sum","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
        add(cands,CH,"EASY",f"{nm} considers the same equation {eq_text(a,b,c)} again. What is the product of its roots?",fmt(p),opts(p),f"By Vieta product = c/a = {fmt(p)}, i.e. {fmt(p)}.","quad_prod_easy",{"kind":"vieta_prod","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
        add(cands,CH,"EASY",f"{nm} checks the discriminant of {eq_text(a,b,c)}. What is b² − 4ac for this equation?",str(D),opts(D,8),f"Discriminant = {b}² − 4×{a}×{c} = {D}, i.e. {D}.","quad_disc_easy",{"kind":"discriminant","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    # EASY larger root factorable
    for i,(r1,r2) in enumerate([(2,3),(4,5),(3,7),(1,6),(5,9),(2,11)]):
        a,b,c=1,-(r1+r2),r1*r2; nm=ctx(i+20); ans=max(r1,r2)
        add(cands,CH,"EASY",f"{nm} factorises {eq_text(a,b,c)} completely. What is the larger root of the equation?",str(ans),opts(ans),f"The factorisation gives roots {r1} and {r2}; the larger is {ans}, i.e. {ans}.","quad_larger_root",{"kind":"larger_root","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    # EASY form equation from roots sum/prod (monic)
    for i,(r1,r2) in enumerate([(3,5),(2,7),(4,9),(1,6),(5,8)]):
        s=r1+r2; p=r1*r2; ans=f"x² − {s}x + {p} = 0"
        distract=[f"x² + {s}x + {p} = 0", f"x² − {s}x − {p} = 0", f"x² + {s}x − {p} = 0"]
        nm=ctx(i+40)
        add(cands,CH,"EASY",f"{nm} wants the monic quadratic equation whose roots are {r1} and {r2}. Which equation has these roots?",ans,distract,f"x²−(sum)x+(product)=x²−{s}x+{p}=0, i.e. {ans}.","quad_form_easy",{"kind":"form_from_roots","r1":r1,"r2":r2},audit_kind="ch610",rng=rng)

    # MEDIUM other root given one root
    for i,(a,b,c,root) in enumerate([(1,-8,15,3),(2,-14,20,2),(1,-11,30,5),(3,-18,24,2),(1,-6,-16,8)]):
        other=Fraction(c,a*root); nm=ctx(i+60)
        add(cands,CH,"MEDIUM",f"{nm} knows that x = {root} is one root of {eq_text(a,b,c)}. What is the other root?",fmt(other),opts(other),f"Product of roots=c/a={fmt(Fraction(c,a))}; dividing by {root} gives the other root {fmt(other)}, i.e. {fmt(other)}.","quad_other_root",{"kind":"other_root","a":a,"b":b,"c":c,"known":root},audit_kind="ch610",rng=rng)
    # MEDIUM sum of squares / reciprocal sum from Vieta
    for i,(a,b,c) in enumerate([(1,-7,12),(1,-9,20),(2,-12,16),(1,-5,6)]):
        s=Fraction(-b,a); p=Fraction(c,a); v=s*s-2*p; nm=ctx(i+80)
        add(cands,CH,"MEDIUM",f"{nm} needs α² + β² for the roots α,β of {eq_text(a,b,c)} without solving the equation. What is α²+β²?",fmt(v),opts(v,4),f"α²+β²=(α+β)²−2αβ={fmt(v)}, i.e. {fmt(v)}.","quad_sumsq_med",{"kind":"sum_sq_roots","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    for i,(a,b,c) in enumerate([(1,-7,12),(1,-9,20),(2,-12,16)]):
        if c==0: continue
        s=Fraction(-b,a); p=Fraction(c,a); v=s/p; nm=ctx(i+100)
        add(cands,CH,"MEDIUM",f"{nm} needs 1/α + 1/β for the roots of {eq_text(a,b,c)}. What is 1/α+1/β?",frac_str(v),[frac_str(v+Fraction(1,2)),frac_str(v-Fraction(1,2)),frac_str(v+1)],f"1/α+1/β=(α+β)/(αβ)={frac_str(v)}, i.e. {frac_str(v)}.","quad_recipsum",{"kind":"recip_sum_vieta","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    # MEDIUM discriminant nature / equal roots condition numeric
    for i,(a,b,c) in enumerate([(1,-6,9),(1,4,5),(2,4,-6),(1,-4,3)]):
        D=b*b-4*a*c; nm=ctx(i+120)
        if D==0: ans="Equal roots"; distract=["Real and distinct roots","No real roots","One root zero"]
        elif D>0: ans="Real and distinct roots"; distract=["Equal roots","No real roots","One root zero"]
        else: ans="No real roots"; distract=["Equal roots","Real and distinct roots","One root zero"]
        add(cands,CH,"MEDIUM",f"{nm} classifies the roots of {eq_text(a,b,c)} from its discriminant {D}. What is the nature of the roots?",ans,distract,f"Discriminant = {D}, so the roots are: {ans}, i.e. {ans}.","quad_nature",{"kind":"nature","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    # MEDIUM missing coefficient given root
    for i,(a,c,root) in enumerate([(1,6,2),(2,10,5),(1,-8,4),(3,-12,3)]):
        # b = -(a r^2 + c)/r
        bval=Fraction(-(a*root*root+c),root); nm=ctx(i+140)
        btxt=f"{'−' if bval<0 else '+'} {abs(bval)}x"
        add(cands,CH,"MEDIUM",f"{nm} requires x = {root} to be a root of {a}x² {btxt} + {c} = 0 (with the sign as written for the middle term). What value of the middle coefficient (call it b, in {a}x² + bx + ({c}) = 0) makes this true?",fmt(bval),opts(bval,2),f"Substituting x={root} and solving gives b={fmt(bval)}, i.e. {fmt(bval)}.","quad_missing_b",{"kind":"missing_b","a":a,"c":c,"root":root},audit_kind="ch610",rng=rng)
    # MEDIUM transformed roots sum: roots shifted by t ask new sum
    for i,(a,b,c,t) in enumerate([(1,-5,6,2),(1,-9,20,3),(2,-12,16,1)]):
        s=Fraction(-b,a); v=s+2*t; nm=ctx(i+160)
        add(cands,CH,"MEDIUM",f"{nm} transforms each root α,β of {eq_text(a,b,c)} by adding {t}. What is the sum of the transformed roots (α+{t})+(β+{t})?",fmt(v),opts(v,2),f"New sum=(α+β)+2×{t}={fmt(v)}, i.e. {fmt(v)}.","quad_shift_sum",{"kind":"shifted_sum","a":a,"b":b,"c":c,"t":t},audit_kind="ch610",rng=rng)

    # HARD equal roots parameter
    for i,(a,c) in enumerate([(1,16),(4,9),(1,25),(9,4)]):
        # x^2 + p x + c with a=1 variant a param: use eq a x^2 + b x + ac? construct b=2*sqrt(a*c?) discriminant 0 b = ±2 sqrt(a c) choose a such ac square
        A=a; C=c; bval=2*math.isqrt(A*C)
        nm=ctx(i+180)
        add(cands,CH,"HARD",f"{nm} chooses the middle coefficient b in {A}x² + bx + {C} = 0 so that the roots are equal. Taking the positive value of b, what is b?",str(bval),opts(bval,2),f"Equal roots need discriminant zero: b²=4×{A}×{C}={4*A*C}, so b={bval}, i.e. {bval}.","quad_equal_param",{"kind":"equal_b","a":A,"c":C},audit_kind="ch610",rng=rng)
    # HARD common root
    common_cases=[((1,-5,6),(1,-9,20)),((1,-7,10),(1,-8,12)),((2,-11,15),(1,-6,8)),((1,-10,21),(1,-12,32))]
    for i,((a1,b1,c1),(a2,b2,c2)) in enumerate(common_cases):
        # find common root brute rational roots candidates divisors
        roots=set()
        for r_num in range(-12,13):
            if a1*r_num*r_num+b1*r_num+c1==0 and a2*r_num*r_num+b2*r_num+c2==0: roots.add(r_num)
        if len(roots)!=1: continue
        root=list(roots)[0]; nm=ctx(i+200)
        add(cands,CH,"HARD",f"{nm} finds the common root shared by {eq_text(a1,b1,c1)} and {eq_text(a2,b2,c2)}. What is the common root?",str(root),opts(root),f"Subtracting the equations gives a linear equation whose solution also satisfies either quadratic: the common root is {root}, i.e. {root}.","quad_common_root",{"kind":"common_root","a1":a1,"b1":b1,"c1":c1,"a2":a2,"b2":b2,"c2":c2},audit_kind="ch610",rng=rng)
    # HARD sum of cubes of roots Vieta
    for i,(a,b,c) in enumerate([(1,-5,6),(1,-8,15),(2,-10,12),(1,-11,30)]):
        s=Fraction(-b,a); p=Fraction(c,a); v=s**3-3*p*s; nm=ctx(i+220)
        add(cands,CH,"HARD",f"{nm} computes α³ + β³ for the roots of {eq_text(a,b,c)} using Vieta's formulas only. What is α³+β³?",fmt(v),opts(v,20),f"α³+β³=(α+β)³−3αβ(α+β)={fmt(v)}, i.e. {fmt(v)}.","quad_cubesum_hard",{"kind":"sum_cubes_vieta","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    # HARD roots in ratio: roots α,2α sum given via equation coefficients construct ask larger root
    for i,(r1,ratio) in enumerate([(3,2),(4,3),(5,2),(2,5)]):
        r2=r1*ratio; a,b,c=1,-(r1+r2),r1*r2; nm=ctx(i+240)
        add(cands,CH,"HARD",f"{nm} writes a monic quadratic whose roots are in the ratio 1:{ratio} and whose sum of roots is {r1+r2}. What is the larger root?",str(r2),opts(r2,2),f"Let roots be t and {ratio}t; their sum {r1+r2} gives t={r1}, larger root {r2}, i.e. {r2}.","quad_ratio_hard",{"kind":"ratio_larger","r1":r1,"ratio":ratio},audit_kind="ch610",rng=rng)
    # HARD transformed product (α+t)(β+t)
    for i,(a,b,c,t) in enumerate([(1,-5,6,1),(1,-9,20,2),(1,-7,12,3)]):
        s=Fraction(-b,a); p=Fraction(c,a); v=p+t*s+t*t; nm=ctx(i+260)
        add(cands,CH,"HARD",f"{nm} shifts each root of {eq_text(a,b,c)} by {t} and multiplies the shifted roots (α+{t})(β+{t}). What is this product?",fmt(v),opts(v,4),f"(α+{t})(β+{t})=αβ+{t}(α+β)+{t}²={fmt(v)}, i.e. {fmt(v)}.","quad_shift_prod",{"kind":"shifted_prod","a":a,"b":b,"c":c,"t":t},audit_kind="ch610",rng=rng)
    # HARD α/β + β/α
    for i,(a,b,c) in enumerate([(1,-5,6),(1,-9,20),(2,-14,20)]):
        s=Fraction(-b,a); p=Fraction(c,a); v=(s*s-2*p)/p if p else None; nm=ctx(i+280)
        if v is None: continue
        add(cands,CH,"HARD",f"{nm} evaluates α/β + β/α for the roots of {eq_text(a,b,c)} from Vieta's formulas. What is its value?",frac_str(v),[frac_str(v+Fraction(1,2)),frac_str(v-Fraction(1,2)),frac_str(v+1)],f"α/β+β/α=(α²+β²)/(αβ)={frac_str(v)}, i.e. {frac_str(v)}.","quad_ratio_sum_hard",{"kind":"root_ratio_sum","a":a,"b":b,"c":c},audit_kind="ch610",rng=rng)
    # HARD discriminant parameter range numeric boundary: find k>0 such that roots equal for x^2+kx+... choose value
    for i,cval in enumerate([36,49,64,81]):
        kval=2*math.isqrt(cval); nm=ctx(i+300)
        add(cands,CH,"HARD",f"{nm} sets the middle coefficient k (positive) in x² + kx + {cval} = 0 at the exact boundary where the discriminant vanishes. What is k?",str(kval),opts(kval,2),f"Discriminant k²−4×{cval}=0 gives k={kval}, i.e. {kval}.","quad_disc_param",{"kind":"equal_b","a":1,"c":cval},audit_kind="ch610",rng=rng)
    return cands
