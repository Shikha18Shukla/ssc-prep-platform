"""Maximum & Minimum Value candidates (Ch11-13), SSC-pattern research based.
Coverage: quadratic vertex (all-real & restricted intervals), AM-GM fixed sum/product,
reciprocal minima, rectangle perimeter/area, integer constraints, trig amplitude/
sin^2-linear bounds, absolute/sum-of-squares minima, sup-no-max traps (few, explicit domains).
Auditor recomputes independently incl. equality/domain checks."""
from __future__ import annotations
import math, random
from fractions import Fraction
from adv_completion_common import NAMES, fmt, frac_str, add
CH="maximum-and-minimum-value"
WORDS=["optimisation drill sheet","bound-finding worksheet","algebra practice folder","mock test extrema set","classroom inequality note","revision target sheet"]
def ctx(i,base=0): return f"{NAMES[(i*13+base)%len(NAMES)]}'s {WORDS[(i+base)%len(WORDS)]}"
def opts(v,step=1):
    v=Fraction(v); out=[]
    for o in (step,-step,2*step):
        s=fmt(v+o)
        if s not in out: out.append(s)
    return out[:3]

def maxmin_candidates():
    cands=[]; rng=random.Random(1115)
    # EASY quadratic vertex all real
    for i in range(20):
        a=rng.choice([1,2,3]); xv=rng.randint(-6,8); k=rng.randint(-10,20)
        # f = a(x-xv)^2+k expanded ax^2+bx+c
        b=-2*a*xv; c=a*xv*xv+k; nm=ctx(i,1)
        if a>0:
            add(cands,CH,"EASY",f"{nm} considers f(x) = {a}x² {'+' if b>=0 else '−'} {abs(b)}x {'+' if c>=0 else '−'} {abs(c)} for all real x. What is the minimum value of f?",str(k),opts(k,3),f"Completing the square, f(x)={a}(x−({xv}))²+({k}); minimum {k} at x={xv}, i.e. {k}.","mm_quad_min",{"kind":"quad_vertex","a":a,"b":b,"c":c},audit_kind="ch1113",rng=rng)
        else:
            add(cands,CH,"EASY",f"{nm} considers f(x) = x²-style downward expression expanded as {a}x² {'+' if b>=0 else '−'} {abs(b)}x {'+' if c>=0 else '−'} {abs(c)} for all real x. What is the maximum value of f?",str(k),opts(k,3),f"Completing the square gives maximum {k} at x={xv}, i.e. {k}.","mm_quad_max",{"kind":"quad_vertex","a":a,"b":b,"c":c},audit_kind="ch1113",rng=rng)
    # EASY fixed sum max product / fixed product min sum
    for i,S in enumerate([12,16,20,24,30,14,18,26,22,36]):
        nm=ctx(i,2); v=Fraction(S*S,4)
        add(cands,CH,"EASY",f"{nm} has two positive numbers x and y with x + y = {S}. What is the maximum possible value of xy?",frac_str(v),[frac_str(v+4),frac_str(v-4),str(S*2)],f"By AM-GM the product is largest at x=y={S//2}, giving {frac_str(v)}, i.e. {frac_str(v)}.","mm_fixed_sum_prod",{"kind":"fixed_sum_product","S":S},audit_kind="ch1113",rng=rng)
    for i,r in enumerate([3,4,5,6,7,8,9,10]):
        P=r*r; nm=ctx(i,3)
        add(cands,CH,"EASY",f"{nm} has two positive numbers x and y with xy = {P}. What is the minimum possible value of x + y?",str(2*r),opts(2*r,2),f"By AM-GM x+y ≥ 2√(xy) = {2*r}, equality at x=y={r}, i.e. {2*r}.","mm_fixed_prod_sum",{"kind":"fixed_product_sum","P":P},audit_kind="ch1113",rng=rng)
    # EASY x + a/x min
    for i,r in enumerate([2,3,4,5,6,7]):
        a=r*r; nm=ctx(i,4)
        add(cands,CH,"EASY",f"{nm} considers x + {a}/x for x > 0. What is its minimum value?",str(2*r),opts(2*r,2),f"By AM-GM x+{a}/x ≥ 2√{a} = {2*r}, equality at x={r}, i.e. {2*r}.","mm_recip_easy",{"kind":"recip_min","a":a},audit_kind="ch1113",rng=rng)
    # EASY rectangle perimeter max area
    for i,P in enumerate([20,24,32,40,16,28,36,48]):
        nm=ctx(i,5); v=Fraction(P*P,16)
        add(cands,CH,"EASY",f"{nm} fences a rectangle with perimeter {P} m (sides positive). What is the maximum possible area in square metres?",frac_str(v),[frac_str(v+8),frac_str(v-8),str(P*2)],f"Area is greatest for a square of side {P//4} m, area {frac_str(v)}, i.e. {frac_str(v)}.","mm_rect_perim",{"kind":"rect_perim_maxarea","P":P},audit_kind="ch1113",rng=rng)
    # MEDIUM quadratic on closed interval (vertex inside or endpoint)
    for i in range(22):
        a=rng.choice([1,-1,2,-2]); xv=rng.randint(-3,10); k=rng.randint(0,15)
        b=-2*a*xv; c=a*xv*xv+k; lo=xv-rng.randint(1,6); hi=xv+rng.randint(1,6)
        nm=ctx(i,6)
        ask="minimum" if a>0 else "maximum"
        val=k
        add(cands,CH,"MEDIUM",f"{nm} considers f(x) = {a}x² {'+' if b>=0 else '−'} {abs(b)}x {'+' if c>=0 else '−'} {abs(c)} for x in the closed interval [{lo}, {hi}]. What is the {ask} value of f on this interval?",str(val),opts(val,2),f"The vertex x={xv} lies in [{lo},{hi}], so the {ask} is {val}, i.e. {val}.","mm_quad_interval",{"kind":"quad_interval","a":a,"b":b,"c":c,"lo":lo,"hi":hi,"ask":ask},audit_kind="ch1113",rng=rng)
    # MEDIUM scaled reciprocal p x + q/x
    for i in range(20):
        p=rng.choice([1,2,3,4]); r=rng.randint(2,9); q=p*r*r; nm=ctx(i,7); v=2*p*r
        add(cands,CH,"MEDIUM",f"{nm} minimises {p}x + {q}/x over x > 0. What is the minimum value?",str(v),opts(v,3),f"AM-GM gives minimum 2√({p}×{q}) = {v} at x={r}, i.e. {v}.","mm_recip_scaled",{"kind":"recip_scaled","p":p,"q":q},audit_kind="ch1113",rng=rng)
    # MEDIUM x^2 + k/x^2
    for i,r in enumerate([2,3,4,5,6,8]):
        k=r*r; nm=ctx(i,8)
        add(cands,CH,"MEDIUM",f"{nm} considers x² + {k}/x² for x ≠ 0. What is its minimum value?",str(2*r),opts(2*r,2),f"AM-GM gives at least 2√{k} = {2*r}, attained when x²=√{k}={r}, i.e. {2*r}.","mm_x2inv",{"kind":"x2_invx2","k":k},audit_kind="ch1113",rng=rng)
    # MEDIUM trig amplitude
    for i,(a,b) in enumerate([(3,4),(6,8),(5,12),(8,15),(9,12),(20,21)]):
        R=math.isqrt(a*a+b*b); nm=ctx(i,9)
        add(cands,CH,"MEDIUM",f"{nm} finds the maximum of {a} sin θ + {b} cos θ over all real θ. What is the maximum value?",str(R),opts(R,R//2 or 1),f"The amplitude √(a²+b²)=√{a*a+b*b}={R} is the maximum, i.e. {R}.","mm_trig_amp",{"kind":"trig_amp","a":a,"b":b},audit_kind="ch1113",rng=rng)
    # MEDIUM a sin^2 + b cos^2 bounds closed acute
    for i in range(16):
        a=rng.randint(2,15); b=rng.randint(2,15)
        if a==b: continue
        ask="maximum" if i%2==0 else "minimum"; val=max(a,b) if ask=="maximum" else min(a,b); nm=ctx(i,10)
        add(cands,CH,"MEDIUM",f"{nm} considers {a} sin²θ + {b} cos²θ for 0° ≤ θ ≤ 90°. What is the {ask} value?",str(val),opts(val,2),f"The expression equals {b}+({a}−{b})sin²θ and ranges between {min(a,b)} and {max(a,b)}; the {ask} is {val}, i.e. {val}.","mm_sin2lin",{"kind":"sin2_cos2_lin","a":a,"b":b,"ask":ask},audit_kind="ch1113",rng=rng)
    # MEDIUM integer fixed sum max product
    for i,S in enumerate([13,15,17,19,21,11,25,27]):
        nm=ctx(i,11); v=(S//2)*(S-S//2)
        add(cands,CH,"MEDIUM",f"{nm} takes positive integers x and y with x + y = {S}. What is the maximum possible product xy?",str(v),opts(v,2),f"The product is largest for the closest integer pair, giving {v}, i.e. {v}.","mm_int_sum",{"kind":"int_fixed_sum","S":S},audit_kind="ch1113",rng=rng)
    # MEDIUM rectangle area min perimeter
    for i,r in enumerate([4,5,6,7,8,9,10,12]):
        A=r*r; nm=ctx(i,12)
        add(cands,CH,"MEDIUM",f"{nm} encloses area {A} square metres with a rectangle of positive sides. What is the minimum possible perimeter in metres?",str(4*r),opts(4*r,4),f"Perimeter is least for a square of side {r} m, perimeter {4*r} m, i.e. {4*r}.","mm_rect_area",{"kind":"rect_area_minperim","A":A},audit_kind="ch1113",rng=rng)
    # HARD quadratic in sin on [0,90]
    for i in range(18):
        # t=sinθ in [0,1]; f = -t^2 + b t + c vertex inside, variants endpoint min
        b=rng.choice([1,2]); c=rng.randint(0,10); nm=ctx(i,13)
        # f(θ)= -sin²θ + b sinθ + c ; max at t=b/2
        ask="maximum"; val=Fraction(c)+Fraction(b*b,4)
        add(cands,CH,"HARD",f"{nm} considers −sin²θ + {b} sinθ + {c} for acute θ with 0° ≤ θ ≤ 90°. What is the maximum value?",frac_str(val),[frac_str(val+1),frac_str(val-1),frac_str(Fraction(c))],f"With t=sinθ∈[0,1], the quadratic −t²+{b}t+{c} peaks at t={fmt(Fraction(b,2))} giving {frac_str(val)}, i.e. {frac_str(val)}.","mm_sin_quad",{"kind":"sin_quad","b":b,"c":c},audit_kind="ch1113",rng=rng)
    # HARD sum of squares two centers / abs sum
    for i in range(14):
        a=rng.randint(-8,10); b=a+rng.randint(2,14); nm=ctx(i,14)
        v=Fraction((a-b)**2,2)
        add(cands,CH,"HARD",f"{nm} minimises (x − ({a}))² + (x − ({b}))² over all real x. What is the minimum value?",frac_str(v),[frac_str(v+2),frac_str(abs(a-b)),frac_str(abs(a-b)**2)],f"The minimum occurs at the midpoint x={fmt(Fraction(a+b,2))} and equals {frac_str(v)}, i.e. {frac_str(v)}.","mm_sq_two",{"kind":"sq_two_centers","a":a,"b":b},audit_kind="ch1113",rng=rng)
    for i in range(12):
        a=rng.randint(-10,5); b=a+rng.randint(3,16); nm=ctx(i,15); v=b-a
        add(cands,CH,"HARD",f"{nm} minimises |x − ({a})| + |x − ({b})| over all real x. What is the minimum value?",str(v),opts(v,2),f"By the triangle inequality on the line the minimum is the distance {v}, attained between {a} and {b}, i.e. {v}.","mm_abs_sum",{"kind":"abs_sum","a":a,"b":b},audit_kind="ch1113",rng=rng)
    # HARD integer fixed product min sum brute
    for i,P in enumerate([36,48,60,72,84,96,120,144,180,210]):
        nm=ctx(i,16); pairs=[(d,P//d) for d in range(1,P+1) if P%d==0]; v=min(x+y for x,y in pairs)
        add(cands,CH,"HARD",f"{nm} takes positive integers x and y with xy = {P}. What is the minimum possible value of x + y?",str(v),opts(v,2),f"Checking factor pairs, the closest pair gives the least sum {v}, i.e. {v}.","mm_int_prod",{"kind":"int_fixed_product","P":P},audit_kind="ch1113",rng=rng)
    # HARD restricted interval vertex outside -> endpoint extremum (genuine check)
    for i in range(14):
        a=rng.choice([1,2]); xv=rng.randint(8,14); k=rng.randint(1,12); b=-2*a*xv; c=a*xv*xv+k
        lo=0; hi=rng.randint(2,5); nm=ctx(i,17)
        # min on [lo,hi] at x=hi (decreasing towards vertex >hi)
        val=a*hi*hi+b*hi+c
        add(cands,CH,"HARD",f"{nm} considers f(x) = {a}x² − {abs(b)}x + {c} on the closed interval [{lo}, {hi}]. The vertex lies to the right of the interval. What is the minimum value on this interval?",str(val),opts(val,3),f"f decreases up to its vertex, so on [{lo},{hi}] the minimum is at x={hi}: f={val}, i.e. {val}.","mm_quad_interval_out",{"kind":"quad_interval","a":a,"b":b,"c":c,"lo":lo,"hi":hi,"ask":"minimum"},audit_kind="ch1113",rng=rng)
    # HARD sup no maximum (explicit open domain, few only)
    sup_cases=[
        ("x²/(x²+1)","all real x","No maximum; supremum is 1",["Maximum is 1","Minimum is 0","Supremum is 0"]),
        ("x/(x+1)","x > 0","No maximum; supremum is 1",["Maximum is 1","Minimum is 1","Supremum is 0"]),
    ]
    for i,(expr,dom,ans,dist) in enumerate(sup_cases):
        nm=ctx(i,18)
        kind="sup_x2" if i==0 else "sup_x1"
        add(cands,CH,"HARD",f"{nm} studies g(x) = {expr} for {dom}. Which statement about its greatest value is correct?",ans,dist,f"g(x) approaches 1 but never reaches it on this domain, so there is no maximum; supremum is 1, i.e. {ans}.","mm_supremum",{"kind":kind},audit_kind="ch1113",rng=rng)
    # HARD nested: min of (x-a)^2 + k via AM? use (x^2+...)/(...) simple: min of x^2-... already; add fixed product with scaled terms: min x + y given 2x*y? Use xy=P weighted sum min p*x+q*y with xy=P ->2√(pqP)
    for i in range(12):
        p=rng.choice([1,2,3]); q=rng.choice([1,2,4]); P=rng.choice([9,16,25,36])
        v2=p*q*P; r=math.isqrt(v2)
        if r*r!=v2: continue
        nm=ctx(i,19); v=2*r
        add(cands,CH,"HARD",f"{nm} minimises {p}x + {q}y subject to x > 0, y > 0 and xy = {P}. What is the minimum value?",str(v),opts(v,2),f"By AM-GM {p}x+{q}y ≥ 2√({p}·{q}·xy) = {v}, equality attainable with positive x,y, i.e. {v}.","mm_weighted_fixedprod",{"kind":"weighted_fixed_product","p":p,"q":q,"P":P},audit_kind="ch1113",rng=rng)
    return cands
