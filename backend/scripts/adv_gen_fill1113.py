"""Fill candidates for Ch11-13 deficits/surplus using auditor-supported kinds."""
from __future__ import annotations
import math, random
from fractions import Fraction
from adv_completion_common import NAMES, fmt, frac_str, add, surd as surd_fn
WORDS=["angle table drill","revision card set","mock angle worksheet","practice chart file","test series folder","classroom drill note"]
def ctx(i,base=0): return f"{NAMES[(i*17+base)%len(NAMES)]}'s {WORDS[(i+base)%len(WORDS)]}"
def opts(v,step=1):
    v=Fraction(v); out=[]
    for o in (step,-step,2*step):
        s=fmt(v+o)
        if s not in out: out.append(s)
    return out[:3]
STD={
0:{"sin":"0","cos":"1","tan":"0","sec":"1"},
30:{"sin":"1/2","cos":"√3/2","tan":"1/√3","cosec":"2","sec":"2/√3","cot":"√3"},
45:{"sin":"1/√2","cos":"1/√2","tan":"1","cosec":"√2","sec":"√2","cot":"1"},
60:{"sin":"√3/2","cos":"1/2","tan":"√3","cosec":"2/√3","sec":"2","cot":"1/√3"},
90:{"sin":"1","cos":"0","cosec":"1","cot":"0"},
}
def fill1113_candidates():
    cands=[]; rng=random.Random(1116)
    # Trig EASY surplus std values
    for i in range(44):
        deg=rng.choice([0,30,45,60,90]); fn=rng.choice(list(STD[deg].keys())); ans=STD[deg][fn]
        others=[v for k,v in STD[deg].items() if k!=fn and v!=ans]; rng.shuffle(others); nm=ctx(i,31)
        add(cands,"trigonometry","EASY",f"In {nm} (table revision round), state the exact standard value of {fn} {deg}°.",ans,others[:3],f"Standard table: {fn} {deg}° = {ans}, i.e. {ans}.","trigf_std",{"kind":"std_trig","fn":fn,"deg":deg},audit_kind="ch1113",rng=rng)
    triples=[(3,4,5),(6,8,10),(9,12,15),(5,12,13),(8,15,17),(7,24,25),(20,21,29),(12,16,20)]
    asks=[("sin","tan"),("cos","sec"),("tan","cot"),("sin","sec"),("cos","cosec")]
    for i in range(28):
        p,b,h=triples[i%len(triples)]; given,ask=asks[i%len(asks)]
        vals={"sin":Fraction(p,h),"cos":Fraction(b,h),"tan":Fraction(p,b),"sec":Fraction(h,b),"cosec":Fraction(h,p),"cot":Fraction(b,p)}
        nm=ctx(i,32)
        add(cands,"trigonometry","EASY",f"{nm} (triangle ratio round) fixes an acute angle with {given} = {frac_str(vals[given])}. Find {ask} of the same angle.",frac_str(vals[ask]),[frac_str(vals[ask]+1),frac_str(Fraction(1,1)/vals[ask]),frac_str(vals[ask]*2)],f"From sides {p},{b},{h}: {ask} = {frac_str(vals[ask])}, i.e. {frac_str(vals[ask])}.","trigf_pyth",{"kind":"pyth_ratio","p":p,"b":b,"h":h,"ask":ask},audit_kind="ch1113",rng=rng)
    # Trig HARD fill quadrant + identity + series + crisscross + lin_sinsq
    fnmap={"sin":math.sin,"cos":math.cos,"tan":math.tan,"sec":lambda x:1/math.cos(x),"cosec":lambda x:1/math.sin(x),"cot":lambda x:1/math.tan(x)}
    for i in range(30):
        deg=rng.choice([120,135,150,210,225,240,300,315,330,390,420,480,570,600])
        fn=rng.choice(["sin","cos","tan","sec","cosec","cot"])
        if fn in ("tan","sec") and deg%360==270: fn="sin"
        if fn in ("cosec","cot") and deg%360 in (0,180): fn="cos"
        val=fnmap[fn](math.radians(deg)); nm=ctx(i,33)
        if abs(val-round(val))<1e-9: ans=str(round(val))
        elif abs(abs(val)-0.5)<1e-9: ans="1/2" if val>0 else "-1/2"
        elif abs(abs(val)-math.sqrt(3))<1e-9: ans="√3" if val>0 else "-√3"
        elif abs(abs(val)-math.sqrt(3)/2)<1e-9: ans="√3/2" if val>0 else "-√3/2"
        elif abs(abs(val)-math.sqrt(2))<1e-9: ans="√2" if val>0 else "-√2"
        elif abs(abs(val)-1/math.sqrt(3))<1e-9: ans="1/√3" if val>0 else "-1/√3"
        elif abs(abs(val)-2/math.sqrt(3))<1e-9: ans="2/√3" if val>0 else "-2/√3"
        else: continue
        distract=[]
        for cand in [str(round(val)+1),str(round(val)-1),"-"+ans.lstrip("-") if not ans.startswith("-") else ans[1:]]:
            if cand!=ans and cand not in distract and cand!="-0": distract.append(cand)
        add(cands,"trigonometry","HARD",f"{nm} (quadrant extension round) evaluates {fn} {deg}° exactly, using periodicity and quadrant signs. What is {fn} {deg}°?",ans,distract[:3],f"Reducing {deg}° into the first quadrant with its sign gives {ans}, i.e. {ans}.","trigf_quadrant",{"kind":"std_trig","fn":fn,"deg":deg},audit_kind="ch1113",rng=rng)
    for i,(code,deg,ans) in enumerate([("prod_pair",15,"2"),("prod_pair",25,"2"),("prod_pair",35,"2"),("prod_pair",40,"2"),("prod_pair2",15,"2"),("prod_pair2",55,"2"),("sin4cos4",15,"7/8"),("sin4cos4",75,"7/8"),("sqrt_ratio",60,"2 + √3"),("tan_cot",45,"2")]):
        nm=ctx(i,34)
        exprs={"prod_pair":f"(1 + tan {deg}° + sec {deg}°)(1 + cot {deg}° − cosec {deg}°)","prod_pair2":f"(1 + cot {deg}° + cosec {deg}°)(1 + tan {deg}° − sec {deg}°)","sin4cos4":f"sin⁴ {deg}° + cos⁴ {deg}°","sqrt_ratio":f"√((1 + sin {deg}°) / (1 − sin {deg}°))","tan_cot":f"tan {deg}° + cot {deg}°"}
        distract=[x for x in ["0","1","2","7/8","4"] if x!=ans][:3]
        add(cands,"trigonometry","HARD",f"{nm} (identity simplification round) evaluates {exprs[code]} exactly. What value is obtained?",ans,distract,f"The identity simplifies the expression to {ans}, i.e. {ans}.","trigf_identity",{"kind":"identity_angle","expr":code,"deg":deg},audit_kind="ch1113",rng=rng)
    for i,(start,step,end) in enumerate([(2,4,88),(6,6,84),(2,2,88),(5,5,90),(4,4,84)]):
        terms=list(range(start,end+1,step)); nm=ctx(i,35)
        if terms[0]+terms[-1]!=90 and not (5 in terms and 90 in terms):
            continue
        val=sum(math.sin(math.radians(t))**2 for t in terms); ans=fmt(Fraction(val).limit_denominator(4))
        add(cands,"trigonometry","HARD",f"{nm} (series round) adds sin² {terms[0]}° + sin² {terms[1]}° + … + sin² {terms[-1]}° (step {step}°). What is the total?",ans,[fmt(Fraction(ans)+1),fmt(Fraction(ans)-1),fmt(Fraction(ans)+Fraction(1,2))],f"Complementary pairing gives {ans}, i.e. {ans}.","trigf_series",{"kind":"series_sin2","terms":terms},audit_kind="ch1113",rng=rng)
    for i,(a,b,c) in enumerate([(4,3,1),(7,24,2),(9,12,3),(11,60,5),(16,63,9),(5,12,4)]):
        d2=a*a+b*b-c*c; nm=ctx(i,36)
        add(cands,"trigonometry","HARD",f"{nm} (criss-cross round) is given {a} sin θ + {b} cos θ = {c}. Find ({b} sin θ − {a} cos θ)².",str(d2),[str(d2+7),str(abs(d2-16)),str(a*a-b*b)],f"Criss-cross: a²+b²=c²+d², so d²={d2}, i.e. {d2}.","trigf_criss",{"kind":"crisscross_sq","a":a,"b":b,"c":c},audit_kind="ch1113",rng=rng)
    for i in range(16):
        A=rng.randint(4,50); B=A+rng.randint(2,40); s2=Fraction(rng.choice([1,2,3,4]),rng.choice([7,8,9,11,20]))
        K=A+(B-A)*s2
        if (K*100).denominator!=1: continue
        nm=ctx(i,37)
        add(cands,"trigonometry","HARD",f"{nm} (linear sin² round) solves {A} cos² θ + {B} sin² θ = {fmt(K)} for acute θ. What is sin² θ?",frac_str(s2),[frac_str(1-s2),frac_str(s2+Fraction(1,20)),frac_str(s2*2)],f"sin²θ=(K−A)/(B−A)={frac_str(s2)}, i.e. {frac_str(s2)}.","trigf_linsq",{"kind":"lin_sinsq","A":A,"B":B,"K":str(K)},audit_kind="ch1113",rng=rng)
    # MaxMin EASY fill
    CH="maximum-and-minimum-value"
    for i in range(26):
        a=rng.choice([1,2,3,-1,-2]); xv=rng.randint(-7,9); k=rng.randint(-12,24); b=-2*a*xv; c=a*xv*xv+k; nm=ctx(i,41)
        ask="minimum" if a>0 else "maximum"
        add(cands,CH,"EASY",f"{nm} (vertex round) studies f(x) = {a}x² {'+' if b>=0 else '−'} {abs(b)}x {'+' if c>=0 else '−'} {abs(c)} over all real x. What is its {ask} value?",str(k),opts(k,4),f"Completing the square gives {ask} {k} at x={xv}, i.e. {k}.","mmf_vertex",{"kind":"quad_vertex","a":a,"b":b,"c":c},audit_kind="ch1113",rng=rng)
    for i,S in enumerate([10,17,19,23,27,31,33,15,21,25,29,35,38,42]):
        nm=ctx(i,42); v=Fraction(S*S,4)
        add(cands,CH,"EASY",f"{nm} (AM-GM round) takes positive reals x,y with sum {S}. What is the largest possible xy?",frac_str(v),[frac_str(v+1),frac_str(v-1),str(S*3)],f"Maximum at x=y={fmt(Fraction(S,2))} gives {frac_str(v)}, i.e. {frac_str(v)}.","mmf_fixedsum",{"kind":"fixed_sum_product","S":S},audit_kind="ch1113",rng=rng)
    for i,r in enumerate([11,12,13,14,15,2,16,18]):
        P=r*r; nm=ctx(i,43)
        add(cands,CH,"EASY",f"{nm} (AM-GM round) takes positive reals with product {P}. Find the least possible sum.",str(2*r),opts(2*r,2),f"Least sum is 2√{P}={2*r} at equality, i.e. {2*r}.","mmf_fixedprod",{"kind":"fixed_product_sum","P":P},audit_kind="ch1113",rng=rng)
    for i,a in enumerate([2,3,5,6,7,8,10,12,14,15,18,20,24,27,32,50]):
        nm=ctx(i,44); ans=surd_fn(2,a)
        add(cands,CH,"EASY",f"{nm} (reciprocal round) minimises x + {a}/x for x > 0. What is the minimum?",ans,[str(2*math.isqrt(a)),surd_fn(1,a),str(a)],f"AM-GM minimum is 2√{a}={ans}, attained at x=√{a}, i.e. {ans}.","mmf_recip",{"kind":"recip_min","a":a},audit_kind="ch1113",rng=rng)
    for i,P in enumerate([18,22,26,30,34,38,44,52,56,60,64,72]):
        nm=ctx(i,45); v=Fraction(P*P,16)
        add(cands,CH,"EASY",f"{nm} (fencing round) uses perimeter {P} m for a positive-sided rectangle. What is the greatest area?",frac_str(v),[frac_str(v+4),frac_str(v-4),str(P*4)],f"Greatest for a square of side {fmt(Fraction(P,4))} m: area {frac_str(v)}, i.e. {frac_str(v)}.","mmf_rect",{"kind":"rect_perim_maxarea","P":P},audit_kind="ch1113",rng=rng)
    return cands
