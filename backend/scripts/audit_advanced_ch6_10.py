"""Independent audit for Advanced Ch6-10. Does NOT import generator modules.
Recomputes from _params with separate algorithms per kind."""
from __future__ import annotations
import ast, json, math, re, sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
SCRIPTS=Path(__file__).resolve().parent; BASE=SCRIPTS.parent
sys.path.insert(0,str(SCRIPTS))
from arithmetic_completion_validate import Registry, content_tokens, jaccard
OUT=BASE/"data"/"advanced_completion"
BATCH=OUT/(sys.argv[1] if len(sys.argv)>1 else "generated_advanced_ch6_10.json")
EXISTING=OUT/"existing_all_texts_ch6_10.json"

def parse_num(text):
    if text is None: return None
    s=str(text).strip()
    # fraction / decimal / integer exact-ish
    m=re.match(r"^-?\d+(?:\.\d+)?(?:/\d+)?$", s)
    if m:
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

def F(x): return Fraction(x) if not isinstance(x,Fraction) else x
def is_prime(n):
    if n<2: return False
    i=2
    while i*i<=n:
        if n%i==0: return False
        i+=1 if i==2 else 2
    return True
def divisors(n):
    out=[]; d=1
    while d*d<=n:
        if n%d==0:
            out.append(d)
            if d*d!=n: out.append(n//d)
        d+=1
    return out
def eval_ast(node):
    if isinstance(node, ast.Expression): return eval_ast(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value,int): return Fraction(node.value)
        return Fraction(str(node.value))
    if isinstance(node, ast.UnaryOp):
        v=eval_ast(node.operand)
        if isinstance(node.op, ast.USub): return -v
        if isinstance(node.op, ast.UAdd): return v
        raise ValueError("unary")
    if isinstance(node, ast.BinOp):
        l=eval_ast(node.left); r=eval_ast(node.right)
        if isinstance(node.op, ast.Add): return l+r
        if isinstance(node.op, ast.Sub): return l-r
        if isinstance(node.op, ast.Mult): return l*r
        if isinstance(node.op, ast.Div): return l/r
        if isinstance(node.op, ast.Pow):
            if r.denominator!=1: raise ValueError("pow exp")
            return l**int(r)
        raise ValueError("op")
    raise ValueError(f"node {type(node)}")

def recompute(row):
    p=row.get("_params") or {}; kind=p.get("kind"); ans=row["options"][row["correct_option"]]
    def num_want(w):
        if isinstance(w,Fraction):
            got=parse_num(ans)
            return got is not None and close(float(w),got), f"want={w} ({float(w)}) got={got} ans={ans}"
        got=parse_num(ans)
        return got is not None and close(w,got), f"want={w} got={got} ans={ans}"
    # --- number system ---
    if kind=="rem_direct": return num_want(p["n"]%p["d"])
    if kind=="unit_digit":
        v=1
        for a,b in p["terms"]: v=v*pow(a,b,10)%10
        return num_want(v)
    if kind=="unit_digit2":
        if p["op"]=="prod":
            v=1
            for a,b in p["terms"]: v=v*pow(a,b,10)%10
        else: v=sum(pow(a,b,10) for a,b in p["terms"])%10
        return num_want(v)
    if kind=="unit_digit3":
        v=1
        for a,b in p["terms"]: v=v*pow(a,b,10)%10
        return num_want(v)
    if kind=="prime_pick":
        primes=[x for x in p["options"] if is_prime(x)]
        return (len(primes)==1 and str(primes[0])==str(ans)), f"primes={primes} ans={ans}"
    if kind=="factor_count": return num_want(len(divisors(p["n"])))
    if kind=="factor_sum": return num_want(sum(divisors(p["n"])))
    if kind=="sum_series":
        n=p["n"]; s=p["series"]
        if s=="nat": w=sum(range(1,n+1))
        elif s=="even": w=sum(2*k for k in range(1,n+1))
        else: w=sum(2*k-1 for k in range(1,n+1))
        return num_want(w)
    if kind=="trailing_zeros":
        w=0; q=p["n"]
        while q>=5: q//=5; w+=q
        return num_want(w)
    if kind=="squares_count": return num_want(sum(1 for x in range(p["lo"],p["hi"]+1) if math.isqrt(x)**2==x))
    if kind=="cubes_count": return num_want(sum(1 for x in range(p["lo"],p["hi"]+1) if round(x**(1/3))**3==x and int(round(x**(1/3)))**3==x) if False else sum(1 for k in range(1,40) if p["lo"]<=k**3<=p["hi"]))
    if kind=="digit_sum": return num_want(sum(map(int,str(p["n"]))))
    if kind=="digit_sum_count": return num_want(sum(1 for x in range(p["lo"],p["hi"]+1) if sum(map(int,str(x)))==p["k"]))
    if kind=="next_multiple":
        x=p["n"]+1
        while x%p["d"]!=0: x+=1
        return num_want(x)
    if kind=="missing_digit":
        shown=p["shown"]; pos=p["pos"]; sols=[]
        for d in range(10):
            if shown[0]=="?" and d==0: continue
            t=shown[:pos]+str(d)+shown[pos+1:]
            if "?" not in t and int(t)%p["div"]==0: sols.append(d)
        return (sols==[int(ans)] if ans.isdigit() else False), f"sols={sols} ans={ans}"
    if kind=="consecutive":
        # solve start from total
        k=p["k"]; tot=p["total"]; start=Fraction(tot - k*(k-1)//2 if (k*(k-1))%2==0 else tot,1)
        # brute
        for st in range(1,500):
            if sum(range(st,st+k))==tot: start=st; break
        else: return False,"no series"
        w=start+k-1 if p.get("ask")=="largest" else start
        return num_want(w)
    if kind=="two_digit":
        sols=[10*a+b for a in range(1,10) for b in range(10) if a+b==p["digit_sum"] and abs(a-b)==abs(p["digit_diff"]) and a-b==p["digit_diff"] or (a+b==p["digit_sum"] and a-b==p["digit_diff"])]
        sols=[x for x in sols if int(str(x)[0])-int(str(x)[1])==p["digit_diff"]]
        return (len(sols)==1 and str(sols[0])==ans), f"sols={sols} ans={ans}"
    if kind=="reverse_hard":
        sols=[]
        for num in range(10,100):
            rev=int(str(num)[::-1])
            if sum(map(int,str(num)))==p["digit_sum"] and num-rev==p["diff"]: sols.append(num)
        return (len(sols)==1 and str(sols[0])==ans), f"sols={sols} ans={ans}"
    if kind=="prime_count": return num_want(sum(1 for x in range(p["lo"],p["hi"]+1) if is_prime(x)))
    if kind=="mod_pow": return num_want(pow(p["a"],p["b"],p["m"]))
    if kind=="mod_pow_sum": return num_want((pow(p["a"],p["b"],p["m"])+pow(p["c"],p["d"],p["m"]))%p["m"])
    if kind=="recurring":
        # 0.a bbb.. = (9a+b)/90  (a nonrep digit, b repeating)
        w=Fraction(p["whole"])+Fraction(9*p["nonrep"]+p["rep"],90)
        return num_want(w)
    if kind=="crt":
        L=1
        for m in p["moduli"]: L=L*m//math.gcd(L,m)
        sol=next((x for x in range(1,L+1) if all(x%m==r for m,r in zip(p["moduli"],p["remainders"]))),None)
        return num_want(sol)
    if kind=="count_divisible": return num_want(sum(1 for x in range(1,p["N"]+1) if any(x%d==0 for d in p["divisors"])))
    if kind=="sum_squares": return num_want(sum(k*k for k in range(1,p["n"]+1)))
    # --- simplification ---
    if kind=="arith_expr": return num_want(eval_ast(ast.parse(p["expr"],mode="eval")))
    if kind=="percent_of": return num_want(Fraction(p["p"]*p["N"],100))
    if kind=="sqrt_const": return num_want(math.isqrt(p["a"])+p["b"]) if math.isqrt(p["a"])**2==p["a"] else (False,"not perfect")
    if kind=="pow_val": return num_want(p["a"]**p["b"])
    if kind=="sqrt_lin": return num_want(math.isqrt(p["a"])+p["b"]*math.isqrt(p["c"])-p["d"])
    if kind=="pow_quotient": return num_want(Fraction(p["a"])**(p["b"]-p["c"]))
    if kind=="pow_product": return num_want(p["a"]**(p["m"]+p["n"]))
    if kind=="continued":
        v=Fraction(p["ladder"][-1])
        for a in reversed(p["ladder"][:-1]): v=Fraction(a)+Fraction(1,v)
        return num_want(v)
    if kind=="surd_sum":
        w=math.sqrt(p["x"])+math.sqrt(p["y"]); got=parse_num(ans)
        return got is not None and abs(w-got)<=1e-9*max(1,abs(w)), f"want={w} got={got} ans={ans}"
    if kind=="telescope":
        w=sum(1/(math.sqrt(k)+math.sqrt(k+1)) for k in range(p["s"],p["s"]+p["n"]))
        got=parse_num(ans)
        return got is not None and abs(w-got)<=1e-9*max(1,abs(w)), f"want={w} got={got} ans={ans}"
    if kind=="geosum": return num_want(sum(p["a"]**k for k in range(p["n"]+1)))
    if kind=="surd_quotient": return num_want(Fraction(math.isqrt(p["a"])+math.isqrt(p["b"]), math.isqrt(p["a"])-math.isqrt(p["b"])))
    if kind=="pow_tower": return num_want(p["a"]**(2*p["b"]-p["c"]))
    if kind=="pow_quot_sq": return num_want(Fraction(p["a"])**(2*(p["m"]-p["n"])))
    # --- HCF/LCM ---
    if kind=="hcf2": return num_want(math.gcd(p["a"],p["b"]))
    if kind=="lcm2": return num_want(math.lcm(p["a"],p["b"]))
    if kind=="hcf_list":
        h=0
        for x in p["nums"]: h=math.gcd(h,x)
        return num_want(h)
    if kind=="lcm_list": return num_want(math.lcm(*p["nums"]))
    if kind=="missing_other":
        if (p["h"]*p["l"])%p["known"]: return False,"not divisible"
        return num_want(p["h"]*p["l"]//p["known"])
    if kind=="next_lcm_after":
        L=math.lcm(*p["nums"]); return num_want((p["T"]//L+1)*L)
    if kind=="frac_hcf":
        f1=Fraction(p["f1"]); f2=Fraction(p["f2"]); return num_want(Fraction(math.gcd(f1.numerator,f2.numerator),math.lcm(f1.denominator,f2.denominator)))
    if kind=="frac_lcm":
        f1=Fraction(p["f1"]); f2=Fraction(p["f2"]); return num_want(Fraction(math.lcm(f1.numerator,f2.numerator),math.gcd(f1.denominator,f2.denominator)))
    if kind=="ratio_pair_sum":
        sols=[]
        for k in range(1,100):
            a,b=k*p["ra"],k*p["rb"]
            if math.lcm(a,b)==p["lcm"]: sols.append(a+b)
        return (len(sols)==1 and str(sols[0])==ans), f"sols={sols} ans={ans}"
    if kind=="ratio_pair_min":
        sols=[]
        for k in range(1,200):
            a,b=k*p["ra"],k*p["rb"]
            if math.lcm(a,b)==p["lcm"]: sols.append(min(a,b))
        return (len(sols)==1 and str(sols[0])==ans), f"sols={sols} ans={ans}"
    if kind=="decimal_hcf": return num_want(Fraction(math.gcd(int(Fraction(p["x"])*10),int(Fraction(p["y"])*10)),10))
    if kind=="max_divisor_remainders":
        diffs=[n-r for n,r in zip(p["nums"],p["rems"])]; return num_want(math.gcd(*diffs))
    if kind=="pair_from_hl_diff":
        sols=[]
        for a in range(1,500):
            for b in range(a+1,500):
                if math.gcd(a,b)==p["h"] and math.lcm(a,b)==p["l"] and b-a==p["diff"]: sols.append(a+b)
        return (sols==[int(ans)] if ans.lstrip("-").isdigit() else False), f"sols={sols} ans={ans}"
    if kind=="pair_count_product":
        cnt=0
        for a in divisors(p["product"]):
            b=p["product"]//a
            if a<b and math.gcd(a,b)==p["h"]: cnt+=1
        return num_want(cnt)
    if kind=="smallest_with_remainder":
        L=math.lcm(*p["mods"]); return num_want(L+p["r"])
    if kind=="bells_delay":
        sol=next((t for t in range(0,10000) if all(t%iv==off for iv,off in zip(p["intervals"],p["offsets"]))),None)
        return num_want(sol)
    if kind=="equal_packs_total":
        h=0
        for x in p["qs"]: h=math.gcd(h,x)
        return num_want(sum(x//h for x in p["qs"]))
    # --- algebra ---
    if kind=="eval_poly":
        x=Fraction(p["x"]); v=Fraction(0)
        for c in p["coeffs"]: v=v*x+Fraction(c)
        return num_want(v)
    if kind=="identity_sq_sum": return num_want(p["s"]**2)
    if kind=="identity_sq_diff": return num_want(p["d"]**2)
    if kind=="linear_solve": return num_want(Fraction(p["c"]-p["b"],p["a"]))
    if kind=="recip_power":
        x=Fraction(p["x"]); return num_want(x**p["power"]+ (Fraction(1,1)/x)**p["power"])
    if kind=="sumprod_sq": return num_want(p["a"]**2+p["b"]**2)
    if kind=="frac_diff_sq": return num_want(Fraction(p["x"]**2-p["y"]**2,p["x"]+p["y"]))
    if kind=="factor_const": return num_want(p["r1"]*p["r2"])
    if kind=="cube_sum": return num_want(p["a"]**3+p["b"]**3)
    if kind=="three_sq": return num_want(p["a"]**2+p["b"]**2+p["c"]**2)
    if kind=="param_const":
        a,b_,c=p["coeffs"]; r=p["root"]; return num_want(-(a*r**3+b_*r**2+c*r))
    if kind=="surd_shift_sq": return num_want(p["b"])
    if kind=="diff_sq3": return num_want((p["a"]-p["b"])**2+(p["b"]-p["c"])**2+(p["c"]-p["a"])**2)
    # --- quadratic ---
    if kind in ("vieta_sum","sum_sq_roots","recip_sum_vieta","sum_cubes_vieta","root_ratio_sum","shifted_sum","shifted_prod"):
        a,b,c=Fraction(p["a"]),Fraction(p["b"]),Fraction(p["c"]); s=-b/a; pr=c/a
        if kind=="vieta_sum": return num_want(s)
        if kind=="sum_sq_roots": return num_want(s*s-2*pr)
        if kind=="recip_sum_vieta": return num_want(s/pr)
        if kind=="sum_cubes_vieta": return num_want(s**3-3*pr*s)
        if kind=="root_ratio_sum": return num_want((s*s-2*pr)/pr)
        if kind=="shifted_sum": return num_want(s+2*p["t"])
        if kind=="shifted_prod": return num_want(pr+p["t"]*s+p["t"]*p["t"])
    if kind=="vieta_prod": return num_want(Fraction(p["c"],p["a"]))
    if kind=="discriminant": return num_want(p["b"]**2-4*p["a"]*p["c"])
    if kind=="larger_root":
        D=p["b"]**2-4*p["a"]*p["c"]; sd=math.isqrt(D)
        if sd*sd!=D: return False,"disc not square"
        r1=Fraction(-p["b"]+sd,2*p["a"]); r2=Fraction(-p["b"]-sd,2*p["a"]); return num_want(max(r1,r2))
    if kind=="form_from_roots":
        want=f"x² − {p['r1']+p['r2']}x + {p['r1']*p['r2']} = 0"
        return (ans==want), f"want={want} ans={ans}"
    if kind=="other_root": return num_want(Fraction(p["c"],p["a"]*p["known"]))
    if kind=="nature":
        D=p["b"]**2-4*p["a"]*p["c"]
        want="Equal roots" if D==0 else ("Real and distinct roots" if D>0 else "No real roots")
        return (ans==want), f"D={D} want={want} ans={ans}"
    if kind=="missing_b": return num_want(Fraction(-(p["a"]*p["root"]**2+p["c"]),p["root"]))
    if kind=="equal_b":
        v=4*p["a"]*p["c"]; sd=math.isqrt(v)
        if sd*sd!=v: return False,"4ac not square"
        return num_want(sd)
    if kind=="common_root":
        sols=[r for r in range(-30,31) if p["a1"]*r*r+p["b1"]*r+p["c1"]==0 and p["a2"]*r*r+p["b2"]*r+p["c2"]==0]
        return (len(sols)==1 and str(sols[0])==ans), f"sols={sols} ans={ans}"
    if kind=="ratio_larger": return num_want(p["r1"]*p["ratio"])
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
        # numeric-equal distinct options check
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
    out=OUT/"audit_problems_ch6_10.json"
    out.write_text(json.dumps({"problems":problems,"cross":cross},ensure_ascii=False,indent=1),encoding="utf-8")
    return 1 if problems else 0
if __name__=="__main__": raise SystemExit(main())
