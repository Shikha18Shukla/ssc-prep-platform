"""Trigonometry candidates (Ch11-13). Auditor recomputes via math trig from _params."""
from __future__ import annotations
import math, random
from fractions import Fraction
from adv_completion_common import NAMES, fmt, frac_str, add
CH="trigonometry"
WORDS=["trigonometry drill sheet","revision worksheet","mock practice file","classroom angle chart","competitive exam notebook","weekly test folder","practice target sheet"]
def ctx(i,base=0): return f"{NAMES[(i*7+base)%len(NAMES)]}'s {WORDS[(i+base)%len(WORDS)]}"
def num_opts(v,step=1):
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
def rad_fmt(fr):
    fr=Fraction(fr)
    if fr.denominator==1:
        return "π" if fr.numerator==1 else f"{fr.numerator}π"
    if fr.numerator==1: return f"π/{fr.denominator}"
    return f"{fr.numerator}π/{fr.denominator}"

def trigonometry_candidates():
    cands=[]; rng=random.Random(1113)
    # EASY standard values
    for i in range(30):
        deg=rng.choice([0,30,45,60,90]); fn=rng.choice(list(STD[deg].keys()))
        ans=STD[deg][fn]
        others=[v for k,v in STD[deg].items() if k!=fn and v!=ans]
        rng.shuffle(others); nm=ctx(i,1)
        add(cands,CH,"EASY",f"In {nm}, the standard-angle table is used. What is the exact value of {fn} {deg}°?",ans,others[:3],f"From the standard table, {fn} {deg}° = {ans}, i.e. {ans}.","trig_std",{"kind":"std_trig","fn":fn,"deg":deg},audit_kind="ch1113",rng=rng)
    # EASY pyth ratio triplet
    triples=[(3,4,5),(6,8,10),(5,12,13),(8,15,17),(20,21,29)]
    asks=[("sin","cos"),("sin","tan"),("cos","tan"),("tan","sec"),("sin","cosec"),("cos","sec")]
    for i in range(24):
        p,b,h=triples[i%len(triples)]; given,ask=asks[i%len(asks)]
        vals={"sin":Fraction(p,h),"cos":Fraction(b,h),"tan":Fraction(p,b),"sec":Fraction(h,b),"cosec":Fraction(h,p),"cot":Fraction(b,p)}
        nm=ctx(i,2)
        add(cands,CH,"EASY",f"{nm} gives an acute angle θ with {given} θ = {frac_str(vals[given])}. What is {ask} θ?",frac_str(vals[ask]),[frac_str(vals[ask]+1),frac_str(vals[ask]-Fraction(1,2)) if vals[ask]>Fraction(1,2) else frac_str(vals[ask]*2),frac_str(Fraction(1,1)/vals[ask]) if vals[ask]!=0 else "1"],
            f"In the right triangle with sides {p},{b},{h}, {ask} θ = {frac_str(vals[ask])}, i.e. {frac_str(vals[ask])}.","trig_pyth_easy",{"kind":"pyth_ratio","p":p,"b":b,"h":h,"ask":ask},audit_kind="ch1113",rng=rng)
    # EASY radian conversion
    for i,deg in enumerate([30,45,60,90,120,150,180,210,240,270,300,315,330,360,75,135]):
        nm=ctx(i,3); ans=rad_fmt(Fraction(deg,180))
        distract=[rad_fmt(Fraction(deg,180)+Fraction(1,6)),rad_fmt(Fraction(deg,180)-Fraction(1,6)) if deg>30 else rad_fmt(Fraction(deg,180)*2),rad_fmt(Fraction(deg,360))]
        add(cands,CH,"EASY",f"{nm} converts the angle {deg}° into radians. Which radian measure equals {deg}°?",ans,distract,f"{deg}° = {deg}/180 π = {ans}, i.e. {ans}.","trig_radian",{"kind":"radian_deg","deg":deg},audit_kind="ch1113",rng=rng)
    # MEDIUM complementary pairs
    for i in range(30):
        a=rng.choice([10,15,20,25,35,40,50,55,65,70,75,80]); kind=rng.choice(["sin2","cos2","tanprod","cotprod","sinsec"])
        nm=ctx(i,4)
        if kind=="sin2": q=f"sin² {a}° + sin² {90-a}°"; ans="1"
        elif kind=="cos2": q=f"cos² {a}° + cos² {90-a}°"; ans="1"
        elif kind=="tanprod": q=f"tan {a}° × tan {90-a}°"; ans="1"
        elif kind=="cotprod": q=f"cot {a}° × cot {90-a}°"; ans="1"
        else: q=f"sin {a}° × sec {90-a}°"; ans="1"
        add(cands,CH,"MEDIUM",f"{nm} uses complementary angles in the expression {q}. What is its value?",ans,["0","2","-1"],f"Since {90-a}° = 90°−{a}°, the complementary identity gives {ans}, i.e. {ans}.","trig_complementary",{"kind":"complementary","a":a,"expr":kind},audit_kind="ch1113",rng=rng)
    # MEDIUM sec+tan / cosec+cot pair relations
    for i,x in enumerate([2,3,4,5,Fraction(5,2),Fraction(3,2),Fraction(7,2)]):
        x=Fraction(x); secv=(x*x+1)/(2*x); tanv=(x*x-1)/(2*x); nm=ctx(i,5)
        add(cands,CH,"MEDIUM",f"{nm} is given sec θ + tan θ = {frac_str(x)} for an acute angle θ. What is sec θ?",frac_str(secv),[frac_str(tanv),frac_str(x),frac_str(secv+1)],f"sec θ − tan θ = 1/{frac_str(x)}; adding gives sec θ = {frac_str(secv)}, i.e. {frac_str(secv)}.","trig_sec_tan_sum",{"kind":"sec_tan_pair","x":str(x),"ask":"sec"},audit_kind="ch1113",rng=rng)
        add(cands,CH,"MEDIUM",f"{nm} next uses the same condition sec θ + tan θ = {frac_str(x)} (θ acute). What is tan θ?",frac_str(tanv),[frac_str(secv),frac_str(Fraction(1,1)/x),frac_str(tanv+1)],f"Subtracting sec−tan=1/x from sec+tan gives tan θ = {frac_str(tanv)}, i.e. {frac_str(tanv)}.","trig_sec_tan_tan",{"kind":"sec_tan_pair","x":str(x),"ask":"tan"},audit_kind="ch1113",rng=rng)
    for i,x in enumerate([2,3,4,Fraction(5,2),Fraction(3,2)]):
        x=Fraction(x); csc=(x*x+1)/(2*x); cot=(x*x-1)/(2*x); nm=ctx(i,6)
        add(cands,CH,"MEDIUM",f"{nm} is given cosec θ + cot θ = {frac_str(x)} for an acute angle θ. What is cosec θ?",frac_str(csc),[frac_str(cot),frac_str(Fraction(1,1)/x),frac_str(csc-1)],f"cosec θ − cot θ = 1/x, so cosec θ = {frac_str(csc)}, i.e. {frac_str(csc)}.","trig_cosec_cot",{"kind":"cosec_cot_pair","x":str(x),"ask":"cosec"},audit_kind="ch1113",rng=rng)
    # MEDIUM double angle from tan
    for i,t in enumerate([Fraction(1,2),Fraction(3,4),Fraction(2,3),Fraction(1,3),Fraction(4,3),Fraction(3,5)]):
        nm=ctx(i,7)
        for ask,expr,val in [("tan2A",f"tan 2θ",2*t/(1-t*t)),("sin2A",f"sin 2θ",2*t/(1+t*t)),("cos2A",f"cos 2θ",(1-t*t)/(1+t*t))]:
            add(cands,CH,"MEDIUM",f"{nm} knows tan θ = {frac_str(t)} for an acute angle θ and needs {expr}. What is {expr} in terms of the given tan θ?",frac_str(val),[frac_str(val+1),frac_str(val-1) if val>1 else frac_str(val*2),frac_str(-val) if val<0 else frac_str(abs(val)+Fraction(1,2))],f"Using the double-angle formula in tan θ gives {frac_str(val)}, i.e. {frac_str(val)}.","trig_double_tan",{"kind":"double_tan","t":str(t),"ask":ask},audit_kind="ch1113",rng=rng)
    # MEDIUM linear sin2/cos2 solve
    for i in range(20):
        p=rng.randint(5,40); s2=Fraction(rng.choice([1,3,4,9]),rng.choice([4,5,10,13,25]))
        # choose K = p + q*s2 with q diff; simpler: given cos2 coefficient A sin2 coeff B, K = A*(1-s2)+B*s2 ensure s2 recoverable
        A=rng.randint(3,30); B=A+rng.randint(1,30); K=A+(B-A)*s2
        if (K*100).denominator!=1: continue
        nm=ctx(i,8)
        add(cands,CH,"MEDIUM",f"{nm} solves {frac_str(Fraction(A))} cos² θ + {B} sin² θ = {fmt(K)} for an acute angle θ. What is sin² θ?",frac_str(s2),[frac_str(1-s2),frac_str(s2+Fraction(1,10)),frac_str(s2-Fraction(1,10)) if s2>Fraction(1,10) else frac_str(s2*2)],f"Writing cos²θ=1−sin²θ gives sin²θ = {frac_str(s2)}, i.e. {frac_str(s2)}.","trig_lin_sinsq",{"kind":"lin_sinsq","A":A,"B":B,"K":str(K)},audit_kind="ch1113",rng=rng)
    # HARD quadrant values
    for i in range(28):
        deg=rng.choice([150,180,210,225,240,270,300,315,330,360,480,570])
        fn=rng.choice(["sin","cos","tan","sec","cosec","cot"])
        # skip undefined: tan/sec at 270, cosec/cot at 180/360
        if fn in ("tan","sec") and deg%360==270: fn="sin"
        if fn in ("cosec","cot") and deg%360 in (0,180): fn="cos"
        nm=ctx(i,9)
        # numeric distractors via floats formatted by helper in generator from math (auditor recomputes)
        import math as _m
        fnmap={"sin":_m.sin,"cos":_m.cos,"tan":_m.tan,"sec":lambda x:1/_m.cos(x),"cosec":lambda x:1/_m.sin(x),"cot":lambda x:1/_m.tan(x)}
        val=fnmap[fn](_m.radians(deg))
        if abs(val-round(val))<1e-9: ans=str(round(val))
        elif abs(abs(val)-0.5)<1e-9: ans="1/2" if val>0 else "-1/2"
        elif abs(abs(val)-math.sqrt(3))<1e-9: ans="√3" if val>0 else "-√3"
        elif abs(abs(val)-math.sqrt(3)/2)<1e-9: ans="√3/2" if val>0 else "-√3/2"
        elif abs(abs(val)-math.sqrt(2))<1e-9: ans="√2" if val>0 else "-√2"
        elif abs(abs(val)-1/math.sqrt(3))<1e-9: ans="1/√3" if val>0 else "-1/√3"
        elif abs(abs(val)-2/math.sqrt(3))<1e-9: ans="2/√3" if val>0 else "-2/√3"
        else: continue
        distract=[]
        for cand in [str(round(val)+1),str(round(val)-1),"-"+ans.lstrip("-") if not ans.startswith("-") else ans[1:], "0"]:
            if cand!=ans and cand not in distract and cand!="-0": distract.append(cand)
        add(cands,CH,"HARD",f"{nm} evaluates a quadrant value beyond the first quadrant. What is {fn} {deg}°?",ans,distract[:3],f"Reducing {deg}° by multiples of 90°/180° with the correct quadrant sign gives {fn} {deg}° = {ans}, i.e. {ans}.","trig_quadrant",{"kind":"std_trig","fn":fn,"deg":deg},audit_kind="ch1113",rng=rng)
    # HARD identity at angle
    id_cases=[("prod_pair",20,"2"),("prod_pair",30,"2"),("prod_pair",60,"2"),("prod_pair2",25,"2"),("sin4cos4",30,"5/8"),("sin4cos4",45,"1/2"),("sin4cos4",60,"5/8"),("sqrt_ratio",30,"√3"),("sqrt_ratio",45,"√2 + 1"),("tan_cot",30,"4/√3"),("tan_cot",60,"4/√3"),("sec2cosec2",30,"16/3"),("sec2cosec2",45,"4")]
    expr_txt={"prod_pair":lambda d:f"(1 + tan {d}° + sec {d}°)(1 + cot {d}° − cosec {d}°)","prod_pair2":lambda d:f"(1 + cot {d}° + cosec {d}°)(1 + tan {d}° − sec {d}°)","sin4cos4":lambda d:f"sin⁴ {d}° + cos⁴ {d}°","sqrt_ratio":lambda d:f"√((1 + sin {d}°) / (1 − sin {d}°))","tan_cot":lambda d:f"tan {d}° + cot {d}°","sec2cosec2":lambda d:f"sec² {d}° + cosec² {d}°"}
    for i,(code,deg,ans) in enumerate(id_cases):
        nm=ctx(i,10)
        distract=[x for x in ["0","1","2","4","5/8","1/2","16/3","√3","4/√3"] if x!=ans][:3]
        add(cands,CH,"HARD",f"{nm} simplifies the identity expression {expr_txt[code](deg)} without a calculator. What is its exact value?",ans,distract,f"Using quotient, reciprocal and Pythagorean identities, the expression simplifies to {ans}, i.e. {ans}.","trig_identity_angle",{"kind":"identity_angle","expr":code,"deg":deg},audit_kind="ch1113",rng=rng)
    # HARD criss-cross squared
    for i,(a,b,c) in enumerate([(3,4,2),(5,12,1),(8,15,5),(6,8,4),(20,21,10)]):
        d2=a*a+b*b-c*c
        if d2<=0: continue
        nm=ctx(i,11)
        add(cands,CH,"HARD",f"{nm} is given {a} sin θ + {b} cos θ = {c}. What is the value of ({b} sin θ − {a} cos θ)²?",str(d2),[str(d2+4),str(abs(d2-9)),str(a*a+b*b+c*c)],f"By the criss-cross relation a²+b²=c²+d² where d is the second expression, so d² = {d2}, i.e. {d2}.","trig_crisscross",{"kind":"crisscross_sq","a":a,"b":b,"c":c},audit_kind="ch1113",rng=rng)
    # HARD series sin2
    for i,(step,end) in enumerate([(1,89),(2,90),(3,87),(5,85),(3,90),(1,90)]):
        terms=list(range(step,end+1,step)) if end!=90 or step!=1 else list(range(1,91))
        if step==1 and end==90: terms=list(range(1,91))
        nm=ctx(i,12); val=sum(math.sin(math.radians(t))**2 for t in terms)
        ans=fmt(Fraction(val).limit_denominator(4)) if abs(val*2-round(val*2))<1e-9 else fmt(Fraction(val).limit_denominator(100))
        # exact .5 logic: auditor float compares
        add(cands,CH,"HARD",f"{nm} sums sin² at angles {terms[0]}°, {terms[1]}°, {terms[2]}°, … up to {terms[-1]}° in steps of {step}°. What is sin² {terms[0]}° + sin² {terms[1]}° + … + sin² {terms[-1]}°?",ans,[fmt(Fraction(ans)+1),fmt(Fraction(ans)-1),fmt(Fraction(ans)+Fraction(1,2))],f"Pairing complementary angles (each pair sums to 1) gives {ans}, i.e. {ans}.","trig_series",{"kind":"series_sin2","terms":terms},audit_kind="ch1113",rng=rng)
    # HARD product tan range
    for i,(step,end) in enumerate([(1,89),(5,85),(10,80),(3,87)]):
        terms=list(range(step,end+1,step)); nm=ctx(i,13)
        add(cands,CH,"HARD",f"{nm} multiplies tan at angles {terms[0]}°, {terms[1]}°, … up to {terms[-1]}° in steps of {step}°. What is tan {terms[0]}° × tan {terms[1]}° × … × tan {terms[-1]}°?","1",["0","2","-1"],f"Complementary pairs multiply to 1 and tan 45°=1, so the product is 1, i.e. 1.","trig_tan_product",{"kind":"product_tan","terms":terms},audit_kind="ch1113",rng=rng)
    # HARD sin+cos given / sin-cos squared type with standard angle params hidden via tan triplet
    for i,(p,b,h) in enumerate([(3,4,5),(5,12,13),(8,15,17),(20,21,29),(6,8,10)]):
        s=Fraction(p+b,h); diff2=Fraction(2)-s*s; nm=ctx(i,14)
        add(cands,CH,"HARD",f"{nm} knows sin θ + cos θ = {frac_str(s)} for an acute angle θ (with sin θ = {frac_str(Fraction(p,h))}). What is (sin θ − cos θ)²?",frac_str(diff2),[frac_str(diff2+1),frac_str(diff2-Fraction(1,2)) if diff2>Fraction(1,2) else frac_str(diff2+2),frac_str(2*s)],f"(sinθ−cosθ)²=2−(sinθ+cosθ)²={frac_str(diff2)}, i.e. {frac_str(diff2)}.","trig_sincos_diff_sq",{"kind":"sincos_diff_sq","s":str(s)},audit_kind="ch1113",rng=rng)
    return cands
