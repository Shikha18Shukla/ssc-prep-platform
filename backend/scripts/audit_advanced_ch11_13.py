"""Independent audit for Advanced Ch11-13. Does NOT import generator modules."""
from __future__ import annotations
import json, math, re, sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
SCRIPTS=Path(__file__).resolve().parent; BASE=SCRIPTS.parent
sys.path.insert(0,str(SCRIPTS))
from arithmetic_completion_validate import Registry, content_tokens, jaccard
OUT=BASE/"data"/"advanced_completion"
BATCH=OUT/(sys.argv[1] if len(sys.argv)>1 else "generated_advanced_ch11_13.json")
EXISTING=OUT/"existing_all_texts_ch11_13.json"

def parse_num(text):
    if text is None: return None
    s=str(text).strip()
    if re.match(r"^-?\d+(?:\.\d+)?(?:/\d+)?$", s):
        try: return float(Fraction(s))
        except Exception: pass
    s2=s.replace("−","-").replace("°","")
    s2=re.sub(r"√(\d+(?:\.\d+)?)", r"sqrt(\1)", s2)
    s2=re.sub(r"(\d)sqrt\(", r"\1*sqrt(", s2)
    s2=re.sub(r"[^0-9\.\+\-\*/\(\)sqrt ]","",s2).replace(" ","")
    if not s2 or s2 in ("-","+"): return None
    try: return float(eval(s2,{"__builtins__":{}},{"sqrt":math.sqrt}))
    except Exception: return None

def close(a,b):
    if a is None or b is None: return False
    return abs(float(a)-float(b))<=1e-9*max(1.0,abs(float(a)),abs(float(b)))
def F(x): return Fraction(x)
TRIG={"sin":math.sin,"cos":math.cos,"tan":math.tan,"cosec":lambda x:1/math.sin(x),"sec":lambda x:1/math.cos(x),"cot":lambda x:1/math.tan(x)}
def rad_fmt(fr):
    fr=Fraction(fr)
    if fr.denominator==1: return "π" if fr.numerator==1 else f"{fr.numerator}π"
    return f"π/{fr.denominator}" if fr.numerator==1 else f"{fr.numerator}π/{fr.denominator}"

def recompute(row):
    p=row.get("_params") or {}; kind=p.get("kind"); ans=row["options"][row["correct_option"]]
    def num_want(w):
        got=parse_num(ans)
        return got is not None and close(w,got), f"want={w} got={got} ans={ans}"
    # trig
    if kind=="std_trig": return num_want(TRIG[p["fn"]](math.radians(p["deg"])))
    if kind=="pyth_ratio":
        pp,bb,hh=p["p"],p["b"],p["h"]
        vals={"sin":pp/hh,"cos":bb/hh,"tan":pp/bb,"sec":hh/bb,"cosec":hh/pp,"cot":bb/pp}
        return num_want(vals[p["ask"]])
    if kind=="radian_deg":
        want=rad_fmt(Fraction(p["deg"],180)); return ans==want, f"want={want} ans={ans}"
    if kind=="complementary":
        a=math.radians(p["a"]); b=math.radians(90-p["a"]); e=p["expr"]
        if e=="sin2": w=math.sin(a)**2+math.sin(b)**2
        elif e=="cos2": w=math.cos(a)**2+math.cos(b)**2
        elif e=="tanprod": w=math.tan(a)*math.tan(b)
        elif e=="cotprod": w=(1/math.tan(a))*(1/math.tan(b))
        elif e=="sinsec": w=math.sin(a)/math.cos(b)
        else: return None,"unknown complementary"
        return num_want(w)
    if kind=="sec_tan_pair":
        x=float(Fraction(p["x"])); sec=(x*x+1)/(2*x); tan=(x*x-1)/(2*x)
        w=sec if p["ask"]=="sec" else tan
        return num_want(w)
    if kind=="cosec_cot_pair":
        x=float(Fraction(p["x"])); csc=(x*x+1)/(2*x)
        return num_want(csc)  # only cosec asked in generator
    if kind=="double_tan":
        t=float(Fraction(p["t"]))
        w={"tan2A":2*t/(1-t*t),"sin2A":2*t/(1+t*t),"cos2A":(1-t*t)/(1+t*t)}[p["ask"]]
        return num_want(w)
    if kind=="lin_sinsq":
        A,B,K=Fraction(p["A"]),Fraction(p["B"]),Fraction(p["K"])
        return num_want((K-A)/(B-A))
    if kind=="identity_angle":
        th=math.radians(p["deg"]); s,c,t=math.sin(th),math.cos(th),math.tan(th)
        csc,sec,cot=1/s,1/c,1/t; e=p["expr"]
        if e=="prod_pair": w=(1+t+sec)*(1+cot-csc)
        elif e=="prod_pair2": w=(1+cot+csc)*(1+t-sec)
        elif e=="sin4cos4": w=s**4+c**4
        elif e=="sqrt_ratio": w=math.sqrt((1+s)/(1-s))
        elif e=="tan_cot": w=t+cot
        elif e=="sec2cosec2": w=sec**2+csc**2
        else: return None,"unknown identity expr"
        return num_want(w)
    if kind=="crisscross_sq": return num_want(Fraction(p["a"]**2+p["b"]**2-p["c"]**2))
    if kind=="series_sin2": return num_want(sum(math.sin(math.radians(t))**2 for t in p["terms"]))
    if kind=="product_tan":
        w=1.0
        for t in p["terms"]: w*=math.tan(math.radians(t))
        return num_want(w)
    if kind=="sincos_diff_sq":
        s=Fraction(p["s"]); return num_want(2-s*s)
    # height & distance
    T=lambda d: math.tan(math.radians(d))
    if kind=="tan_height":
        if "dist_sqrt" in p: dist=p["dist_sqrt"][0]*math.sqrt(p["dist_sqrt"][1])
        else: dist=p["dist"]
        return num_want(dist*T(p["deg"]))
    if kind=="tan_dist": return num_want(p["h"]/T(p["deg"]))
    if kind=="tan_dist_surd": return num_want(p["h_coeff"]*math.sqrt(p["h_rad"])/T(p["deg"]))
    if kind=="shadow_ratio": return num_want(Fraction(p["h1"])*Fraction(p["s2"])/p["s1"])
    if kind=="ladder_pyth": return num_want(math.hypot(p["foot"],p["top"]))
    if kind=="two_points": return num_want(p["gap"]/(1/T(p["far"])-1/T(p["near"])))
    if kind=="opposite_dep": return num_want(p["h"]*(1/T(p["a1"])+1/T(p["a2"])))
    if kind=="eye_offset_sqrt":
        return num_want(float(Fraction(p["eye"]))+p["k"]*math.sqrt(3)*T(p["deg"]))
    if kind=="eye_offset": return num_want(float(Fraction(p["eye"]))+p["dist"]*T(p["deg"]))
    if kind=="eye_offset_surd": return num_want(float(Fraction(p["eye"]))+p["dist"]*T(p["deg"]))
    if kind=="complementary_dist": return num_want(math.sqrt(p["d1"]*p["d2"]))
    if kind=="pole_tower":
        dist=p["small"]/T(p["dep"]); return num_want(p["small"]+dist*T(p["elev"]))
    if kind=="broken_tree":
        d=p["d"]; return num_want(d*T(p["deg"])+d/math.cos(math.radians(p["deg"])))
    if kind=="pole_on_tower":
        L=p["L"]; ratio=T(p["elev"])/T(p["dep"]); return num_want(L/(ratio-1))
    if kind=="unfinished": return num_want(p["dist"]*(T(p["a2"])-T(p["a1"])))
    if kind=="collinear_eye":
        eye,tree,d1,d2=p["eye"],p["tree"],p["d1"],p["d2"]
        return num_want(eye+(tree-eye)*(d1+d2)/d1)
    if kind=="ladder_slip":
        L,foot,slip=p["L"],p["foot"],p["slip"]
        h=math.sqrt(L*L-foot*foot); nh=h-slip; nf=math.sqrt(L*L-nh*nh)
        return num_want(nf-foot)
    if kind=="shadow_increase": return num_want(p["delta"]/(1/T(30)-1/T(45)))
    if kind=="moving_towards": return num_want(p["h"]*(1/T(p["far"])-1/T(p["near"])))
    if kind=="two_pillars_tan":
        t1,t2=Fraction(p["t1"]),Fraction(p["t2"])
        return num_want(Fraction(p["width"])/(1/t1+1/t2))
    # max-min
    if kind=="quad_vertex":
        a,b,c=Fraction(p["a"]),Fraction(p["b"]),Fraction(p["c"])
        return num_want(c-b*b/(4*a))
    if kind=="quad_interval":
        a,b,c=Fraction(p["a"]),Fraction(p["b"]),Fraction(p["c"]),; lo,hi=Fraction(p["lo"]),Fraction(p["hi"])
        cand=[lo,hi]
        if a!=0:
            xv=-b/(2*a)
            if lo<=xv<=hi: cand.append(xv)
        vals=[a*x*x+b*x+c for x in cand]
        w=min(vals) if p["ask"]=="minimum" else max(vals)
        return num_want(w)
    if kind=="fixed_sum_product":
        S=p["S"]; x=Fraction(S,2)
        # equality point attainability + AM-GM identity S^2/4-xy=(x-y)^2/4>=0
        return num_want(x*(S-x))
    if kind=="fixed_product_sum": return num_want(2*math.sqrt(p["P"]))
    if kind=="recip_min":
        a=p["a"]; x=math.sqrt(a)  # equality point
        if x<=0: return False,"equality point not positive"
        return num_want(x+a/x)
    if kind=="recip_scaled":
        pp,q=p["p"],p["q"]; x=math.sqrt(q/pp)
        return num_want(pp*x+q/x)
    if kind=="x2_invx2":
        k=p["k"]; x=k**0.25  # AM-GM equality: x^2 = k/x^2  =>  x^4 = k
        return num_want(x*x+k/(x*x))
    if kind=="rect_perim_maxarea":
        side=Fraction(p["P"],4); return num_want(side*side)
    if kind=="rect_area_minperim": return num_want(4*math.sqrt(p["A"]))
    if kind=="trig_amp": return num_want(math.hypot(p["a"],p["b"]))
    if kind=="sin2_cos2_lin":
        a,b=p["a"],p["b"]; vals=[]
        for deg in (0,90):
            th=math.radians(deg); vals.append(a*math.sin(th)**2+b*math.cos(th)**2)
        w=max(vals) if p["ask"]=="maximum" else min(vals)
        return num_want(w)
    if kind=="int_fixed_sum":
        S=p["S"]; return num_want(max(x*(S-x) for x in range(1,S)))
    if kind=="int_fixed_product":
        P=p["P"]; return num_want(min(d+P//d for d in range(1,P+1) if P%d==0))
    if kind=="sin_quad":
        b,c=Fraction(p["b"]),Fraction(p["c"]); cand=[Fraction(0),Fraction(1)]
        xv=b/2
        if 0<=xv<=1: cand.append(xv)
        return num_want(max(-t*t+b*t+c for t in cand))
    if kind=="sq_two_centers":
        a,b=p["a"],p["b"]; x=(a+b)/2; return num_want((x-a)**2+(x-b)**2)
    if kind=="abs_sum":
        a,b=p["a"],p["b"]; x=(a+b)/2; return num_want(abs(x-a)+abs(x-b))
    if kind=="weighted_fixed_product":
        pp,q,P=p["p"],p["q"],p["P"]; return num_want(2*math.sqrt(pp*q*P))
    if kind=="sup_x2":
        want="No maximum; supremum is 1"; return ans==want, f"want={want} ans={ans}"
    if kind=="sup_x1":
        want="No maximum; supremum is 1"; return ans==want, f"want={want} ans={ans}"
    return None, f"unknown kind {kind}"

def main():
    rows=json.loads(BATCH.read_text(encoding="utf-8"))
    existing=json.loads(EXISTING.read_text(encoding="utf-8"))
    problems=[]
    for i,row in enumerate(rows):
        qid=f"{row['chapter_slug']}/{row['difficulty']}#{i}"
        opts=[row["options"][k] for k in "ABCD"]
        if len(set(opts))!=4: problems.append((qid,"duplicate_options",str(opts)))
        if any(not o.strip() for o in opts): problems.append((qid,"empty_option",str(opts)))
        ans=row["options"][row["correct_option"]]
        if opts.count(ans)!=1: problems.append((qid,"answer_count",ans))
        parsed=[parse_num(o) for o in opts]
        nums=[v for v in parsed if v is not None]
        if len(nums)==4 and len(set(round(v,9) for v in nums))<4:
            problems.append((qid,"numeric_equal_options",str(opts)))
        if not re.search(r"[?.]$",row["question_text"]): problems.append((qid,"no_qmark",row["question_text"][-80:]))
        text=row["question_text"]+" "+row["explanation"]
        for pat,code in [(r"\bNone\b","template_none"),(r"\bnan\b","template_nan"),(r"Rs\s*-","neg_rs")]:
            if re.search(pat,text): problems.append((qid,code,text[:140]))
        if row.get("is_pyq") is not False: problems.append((qid,"pyq_flag",str(row.get("is_pyq"))))
        try: ok,detail=recompute(row)
        except Exception as e: ok,detail=False,f"exception {type(e).__name__}: {e}"
        if ok is False: problems.append((qid,"recompute_mismatch",f"{row.get('_family')} :: {detail} :: ans={ans} :: {row['question_text'][:130]}"))
        elif ok is None: problems.append((qid,"recompute_unknown",f"{row.get('_family')} {detail}"))
    registry=Registry(existing,semantic_threshold=0.93)
    for i,row in enumerate(rows):
        reason=registry.duplicate_reason(row["question_text"])
        if reason: problems.append((f"{row['chapter_slug']}#{i}",f"dup_{reason}",row["question_text"][:140]))
        registry.add(row["question_text"])
    by_ch=defaultdict(list)
    for i,row in enumerate(rows): by_ch[row["chapter_slug"]].append((i,content_tokens(row["question_text"])))
    cross=[]; chs=list(by_ch)
    for a in range(len(chs)):
        for b in range(a+1,len(chs)):
            for ia,ta in by_ch[chs[a]]:
                for ib,tb in by_ch[chs[b]]:
                    j=jaccard(ta,tb)
                    if j>=0.85: cross.append((chs[a],ia,chs[b],ib,round(j,3)))
    print(f"rows={len(rows)} problems={len(problems)} cross_pairs_ge_0.85={len(cross)}")
    counts=Counter(c for _,c,_ in problems)
    for code,n in counts.most_common():
        print(f"  {code}: {n}")
        shown=0
        for qid,c,d in problems:
            if c==code and shown<3:
                print(f"    {qid}: {d[:260]}"); shown+=1
    for item in cross[:20]: print("  CROSS",item)
    print("\ncounts by chapter/difficulty")
    for key,n in sorted(Counter((r["chapter_slug"],r["difficulty"]) for r in rows).items()): print(f"  {key}: {n}")
    out=OUT/"audit_problems_ch11_13.json"
    out.write_text(json.dumps({"problems":problems,"cross":cross},ensure_ascii=False,indent=1),encoding="utf-8")
    return 1 if problems else 0
if __name__=="__main__": raise SystemExit(main())
