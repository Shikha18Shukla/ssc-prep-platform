"""Algebra candidates. Auditor substitutes underlying values / Horner independently."""
from __future__ import annotations
import math, random
from fractions import Fraction
from adv_completion_common import NAMES, fmt, frac_str, add
CH="algebra"
CTX=["workshop worksheet","coaching institute practice sheet","railway exam mock file","school algebra notebook","bank exam preparation diary","library desk note"]
def ctx(i): return f"{NAMES[(i*9+2)%len(NAMES)]}'s {CTX[i%len(CTX)]}"
def opts(v,step=1):
    v=Fraction(v); out=[]
    for o in (step,-step,2*step):
        s=fmt(v+o)
        if s not in out: out.append(s)
    return out[:3]

def algebra_candidates():
    cands=[]; rng=random.Random(6104)
    # EASY eval linear/quadratic poly at x
    polys=[([1,-3,5],2),([2,4,-1],3),([1,0,-9],4),([3,-2,7],1),([1,5,6],2),([2,-7,3],4)]
    for i,(coeffs,x) in enumerate(polys):
        # coeffs desc for degree2: a x^2+b x+c encoded as [a,b,c]
        a,b_,c=coeffs; v=a*x*x+b_*x+c; nm=ctx(i)
        add(cands,CH,"EASY",f"In {nm}, evaluate the expression {a}x² {'+' if b_>=0 else '−'} {abs(b_)}x {'+' if c>=0 else '−'} {abs(c)} at x = {x}. What is the value?",str(v),opts(v,3),f"Substituting x={x}: {a}×{x*x}{'+' if b_>=0 else '−'}{abs(b_)}×{x}{'+' if c>=0 else '−'}{abs(c)}={v}, i.e. {v}.","alg_eval_easy",{"kind":"eval_poly","coeffs":coeffs,"x":x},audit_kind="ch610",rng=rng)
    # EASY identity (a+b)^2 given a+b
    for i,(s) in enumerate([13,17,9,21,15,11]):
        nm=ctx(i+20); v=s*s
        add(cands,CH,"EASY",f"{nm} knows that a + b = {s} for two given numbers a and b. Using the identity (a+b)², what is the value of (a+b)²?",str(v),opts(v,10),f"(a+b)²={s}²={v}, i.e. {v}.","alg_identity_easy",{"kind":"identity_sq_sum","s":s},audit_kind="ch610",rng=rng)
    # EASY factorise value: x^2-... evaluate (x-3)(x+4) at x? pair with eval_poly covered; do (a-b)^2 given diff
    for i,d in enumerate([7,5,12,9,15,6]):
        nm=ctx(i+40); v=d*d
        add(cands,CH,"EASY",f"{nm} is given a − b = {d}. What is (a−b)² by direct substitution in the identity?",str(v),opts(v,8),f"(a−b)²={d}²={v}, i.e. {v}.","alg_diff_sq",{"kind":"identity_sq_diff","d":d},audit_kind="ch610",rng=rng)
    # EASY exponent eval
    for i,(base,m,n) in enumerate([(2,3,4),(3,2,3),(5,2,2),(2,5,3)]):
        nm=ctx(i+60); v=base**(m+n)
        add(cands,CH,"EASY",f"{nm} simplifies {base}^{m} × {base}^{n} using the product law of powers. What is the value?",str(v),opts(v,16),f"{base}^{m}×{base}^{n}={base}^{m+n}={v}, i.e. {v}.","alg_pow_easy",{"kind":"pow_product","a":base,"m":m,"n":n},audit_kind="ch610",rng=rng)
    # EASY linear equation solve  ax+b=c  ask x
    for i,(a,b_,c) in enumerate([(3,7,25),(4,5,29),(6,2,32),(5,9,34),(2,11,27)]):
        x=(c-b_)//a; nm=ctx(i+80)
        if a*x+b_!=c: continue
        add(cands,CH,"EASY",f"{nm} solves the linear equation {a}x + {b_} = {c}. What is the value of x?",str(x),opts(x),f"{a}x={c}−{b_}={c-b_}, so x={x}, i.e. {x}.","alg_linear_easy",{"kind":"linear_solve","a":a,"b":b_,"c":c},audit_kind="ch610",rng=rng)

    # MEDIUM reciprocal identity x+1/x
    for i,x in enumerate([2,3,4,Fraction(1,2),Fraction(3,2),5]):
        x=Fraction(x); s=x+1/x; v=x*x+1/(x*x)
        if not (s*2).denominator==1 and (v*100).denominator!=1: pass
        nm=ctx(i+100)
        add(cands,CH,"MEDIUM",f"{nm} is given x + 1/x = {frac_str(s)} with x > 0. Using the square identity, what is the value of x² + 1/x²?",frac_str(v),[frac_str(v+1),frac_str(v-1),frac_str(v+2)],f"x²+1/x²=(x+1/x)²−2={frac_str(v)}, i.e. {frac_str(v)}.","alg_recip_sq",{"kind":"recip_power","x":str(x),"power":2},audit_kind="ch610",rng=rng)
    # MEDIUM a^2+b^2 given sum product (hidden a,b values params)
    for i,(a,b_) in enumerate([(7,5),(11,4),(9,6),(13,8),(15,7)]):
        s=a+b_; p=a*b_; v=a*a+b_*b_; nm=ctx(i+120)
        add(cands,CH,"MEDIUM",f"{nm} knows a + b = {s} and ab = {p} for positive numbers a and b. What is a² + b²?",str(v),opts(v,10),f"a²+b²=(a+b)²−2ab={s*s}−{2*p}={v}, i.e. {v}.","alg_sumprod_sq",{"kind":"sumprod_sq","a":a,"b":b_},audit_kind="ch610",rng=rng)
    # MEDIUM eval algebraic fraction at values
    for i,(x,y) in enumerate([(4,2),(6,3),(5,5),(8,4),(3,6)]):
        v=Fraction(x*x-y*y, x+y) if x+y else None
        nm=ctx(i+140)
        add(cands,CH,"MEDIUM",f"{nm} evaluates (x² − y²)/(x + y) at x = {x} and y = {y}, first simplifying the algebraic fraction. What is the value?",fmt(v),opts(v,1),f"(x²−y²)/(x+y)=x−y={x}−{y}={fmt(v)}, i.e. {fmt(v)}.","alg_frac_eval",{"kind":"frac_diff_sq","x":x,"y":y},audit_kind="ch610",rng=rng)
    # MEDIUM remainder theorem eval p(k)
    for i,(coeffs,k) in enumerate([([1,0,-5,6],2),([2,-3,1],3),([1,-4,4],1),([1,2,-8],4),([3,0,-12],2)]):
        # coeffs desc degree len-1
        v=0
        for c in coeffs: v=v*k+c
        nm=ctx(i+160); deg=len(coeffs)-1
        coeffs_txt=" + ".join(f"{c}x^{deg-i}" if i<deg else f"{c}" for i,c in enumerate(coeffs))
        add(cands,CH,"MEDIUM",f"{nm} applies the Remainder Theorem to the polynomial in x with coefficients {coeffs} (highest degree first). What remainder is obtained on dividing by (x − {k})?",str(v),opts(v,4),f"The remainder equals the polynomial value at x={k}, which is {v}, i.e. {v}.","alg_remainder",{"kind":"eval_poly","coeffs":coeffs,"x":k},audit_kind="ch610",rng=rng)
    # MEDIUM x^3+1/x^3 from x+1/x
    for i,x in enumerate([2,3,4,5]):
        x=Fraction(x); s=x+1/x; v=x**3+1/x**3; nm=ctx(i+180)
        add(cands,CH,"MEDIUM",f"{nm} is given x + 1/x = {frac_str(s)} (x > 0). What is x³ + 1/x³ using the cube identity?",frac_str(v),[frac_str(v+2),frac_str(v-2),frac_str(v+5)],f"x³+1/x³=(x+1/x)³−3(x+1/x)={frac_str(v)}, i.e. {frac_str(v)}.","alg_recip_cube",{"kind":"recip_power","x":str(x),"power":3},audit_kind="ch610",rng=rng)
    # MEDIUM factorisation coefficient find k so (x-a) factor of x^2+bx+c? construct roots a,b other root
    for i,(r1,r2) in enumerate([(3,5),(2,7),(4,6),(5,9),(1,8)]):
        # polynomial x^2 -(r1+r2)x + k ; ask k given roots r1,r2 product
        k=r1*r2; s=r1+r2; nm=ctx(i+200)
        add(cands,CH,"MEDIUM",f"{nm} wants the constant term k in x² − {s}x + k so that (x − {r1}) is a factor and the other root is {r2}. What is k?",str(k),opts(k,3),f"By Vieta, k=product of roots={r1}×{r2}={k}, i.e. {k}.","alg_factor_k",{"kind":"factor_const","r1":r1,"r2":r2},audit_kind="ch610",rng=rng)

    # HARD reciprocal higher powers chain
    for i,(x,power) in enumerate([(2,4),(3,4),(2,5),(3,5),(4,3),(2,6)]):
        x=Fraction(x); s=x+1/x; v=x**power+1/x**power; nm=ctx(i+220)
        add(cands,CH,"HARD",f"{nm} is given x + 1/x = {frac_str(s)} with x > 1 and must climb the power ladder through x²+1/x² and x³+1/x³. What is x^{power} + 1/x^{power}?",frac_str(v),[frac_str(v+8),frac_str(v-8),frac_str(v+20)],f"Building powers successively from x+1/x gives {frac_str(v)}, i.e. {frac_str(v)}.","alg_recip_hard",{"kind":"recip_power","x":str(x),"power":power},audit_kind="ch610",rng=rng)
    # HARD a^3+b^3 given sum product hidden values
    for i,(a,b_) in enumerate([(6,4),(9,5),(11,7),(8,12)]):
        s=a+b_; p=a*b_; v=a**3+b_**3; nm=ctx(i+240)
        add(cands,CH,"HARD",f"{nm} knows a + b = {s} and ab = {p}. What is a³ + b³ computed from the cube identity?",str(v),opts(v,40),f"a³+b³=(a+b)³−3ab(a+b)={v}, i.e. {v}.","alg_cube_sum",{"kind":"cube_sum","a":a,"b":b_},audit_kind="ch610",rng=rng)
    # HARD a^2+b^2+c^2 given sum pairwise
    for i,(a,b_,c) in enumerate([(3,4,5),(2,5,7),(6,4,3),(5,8,4)]):
        s=a+b_+c; pair=a*b_+b_*c+c*a; v=a*a+b_*b_+c*c; nm=ctx(i+260)
        add(cands,CH,"HARD",f"{nm} is given a + b + c = {s} and ab + bc + ca = {pair} for positive a, b, c. What is a² + b² + c²?",str(v),opts(v,10),f"a²+b²+c²=(a+b+c)²−2(ab+bc+ca)={v}, i.e. {v}.","alg_three_sq",{"kind":"three_sq","a":a,"b":b_,"c":c},audit_kind="ch610",rng=rng)
    # HARD remainder with parameter: find k so x-a factor of cubic with k constant - construct coeff, root a other coeffs, solve k = -p(a without const)
    for i,(coeffs_wo,k_root) in enumerate([([1,-2,3],4),([1,3,-5],2),([2,-1,4],3),([1,-4,2],5)]):
        # polynomial coeffs desc [c3,c2,c1,k] degree3; p(root)=0 => k=-(...)
        a,b_,c=coeffs_wo; kval=-(a*k_root**3+b_*k_root**2+c*k_root); nm=ctx(i+280)
        add(cands,CH,"HARD",f"{nm} chooses the constant term k in the cubic polynomial {a}x³ {'+' if b_>=0 else '−'} {abs(b_)}x² {'+' if c>=0 else '−'} {abs(c)}x + k so that (x − {k_root}) is exactly a factor. What value must k have?",str(kval),opts(kval,10),f"Setting the polynomial value at x={k_root} to zero gives k={kval}, i.e. {kval}.","alg_param_factor",{"kind":"param_const","coeffs":coeffs_wo,"root":k_root},audit_kind="ch610",rng=rng)
    # HARD surd identity: x = a+sqrt(b) find x^2 -2a x ... construct value (x-a)^2-b =0 type ask x^2-2ax+? choose ask (x-a)^2
    for i,(a,b) in enumerate([(3,5),(2,7),(4,3),(5,2)]):
        nm=ctx(i+300); v=b  # ( (a+√b)-a )^2 = b
        add(cands,CH,"HARD",f"{nm} sets x = {a} + √{b}. What is the exact value of (x − {a})² before any approximation of the root?",str(v),opts(v),f"x−{a}=√{b}, so its square is {v}, i.e. {v}.","alg_surd_sq",{"kind":"surd_shift_sq","a":a,"b":b},audit_kind="ch610",rng=rng)
    # HARD exponents with fractions: (a^{m}/a^{n}) eval given a
    for i,(a,m,n) in enumerate([(2,9,4),(3,8,5),(2,12,7),(5,7,4)]):
        v=Fraction(a)**(m-n); nm=ctx(i+320)
        add(cands,CH,"HARD",f"{nm} simplifies ({a}^{m} ÷ {a}^{n})² into a single power and evaluates it. What is the resulting value?",fmt(Fraction(a)**(2*(m-n))),opts(Fraction(a)**(2*(m-n)),16),f"The expression equals {a}^{2*(m-n)}={fmt(Fraction(a)**(2*(m-n)))}, i.e. {fmt(Fraction(a)**(2*(m-n)))}.","alg_pow_hard",{"kind":"pow_quot_sq","a":a,"m":m,"n":n},audit_kind="ch610",rng=rng)
    # HARD nested identity (a+b+c)^2 -... value of (a-b)^2+(b-c)^2+(c-a)^2 given sums? hidden values compute directly
    for i,(a,b_,c) in enumerate([(9,4,7),(12,5,8),(6,11,3)]):
        v=(a-b_)**2+(b_-c)**2+(c-a)**2; nm=ctx(i+340)
        add(cands,CH,"HARD",f"{nm} is given the three numbers through successive differences encoded in a worksheet: the values themselves are a={a}, b={b_}, c={c} after solving the linear system. What is (a−b)² + (b−c)² + (c−a)²?",str(v),opts(v,10),f"Substituting a={a}, b={b_}, c={c} gives {v}, i.e. {v}.","alg_diff_squares3",{"kind":"diff_sq3","a":a,"b":b_,"c":c},audit_kind="ch610",rng=rng)
    return cands
