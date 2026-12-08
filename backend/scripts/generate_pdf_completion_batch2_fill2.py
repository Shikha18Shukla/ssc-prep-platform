"""Second fill pass: more parameterized candidates for Batch 2 gaps."""
from __future__ import annotations
import json, random, sys
from collections import Counter
from pathlib import Path
SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from arithmetic_completion_validate import Registry, validate_question  # noqa: E402
BASE=SCRIPTS.parent
OUT=BASE/"data"/"pdf_completion"
CHAPTERS=["simple-interest","compound-interest","ratio-and-proportion","partnership","average"]
DIFFS=["EASY","MEDIUM","HARD"]
NAMES=["Rohan","Meera","Amit","Priya","Karan","Neha","Vikram","Anita","Suresh","Pooja","Rahul","Sneha","Arjun","Kavita","Deepak","Sunita","Manoj","Ritu","Vikas","Nisha"]
def num(v):
    if abs(v-round(v))<1e-9: return f"{int(round(v)):,}"
    return f"{v:,.2f}".rstrip("0").rstrip(".")
def money(v): return "Rs "+num(v)
def pct(v): return num(v)+"%"

def make_record(chapter,difficulty,text,answer,options,explanation,source,rng):
    opts=list(options)
    if answer not in opts: opts[0]=answer
    seen=set(); uniq=[]
    for o in opts:
        if o not in seen: uniq.append(o); seen.add(o)
    for f in ["None of these","Cannot be determined","Data inadequate",str(answer)+" "]:
        if len(uniq)>=4: break
        if f not in seen: uniq.append(f); seen.add(f)
    opts=uniq[:4]; rng.shuffle(opts)
    correct="ABCD"[opts.index(answer)]
    return {"subject_slug":"maths","subcategory_slug":"arithmetic-maths","chapter_slug":chapter,"question_text":text,"options":{k:v for k,v in zip("ABCD",opts)},"correct_option":correct,"explanation":explanation,"difficulty":difficulty,"is_pyq":False,"source":source}

SRC="Original: Batch 2 PDF-completion pattern (SI/CI/Ratio/Partnership/Average) with independently recomputed answer."

def gen():
    c=[]
    # SI EASY
    for p in range(2000,20001,1000):
        for r in (4,5,6,8,10,12):
            for t in (1,2,3):
                si=p*r*t/100
                c.append(("simple-interest","EASY",f"Calculate the simple interest on Rs {num(p)} at {r}% per annum for {t} year{'s' if t>1 else ''}.", num(si), [num(si), num(si*2), num(p+si), num(p-si)],[f"SI = {num(p)} x {r} x {t}/100 = {num(si)}."]))
                c.append(("simple-interest","EASY",f"What amount will Rs {num(p)} become in {t} year{'s' if t>1 else ''} at {r}% p.a. simple interest?", money(p+si), [money(p+si), money(si), money(p), money(p+2*si)], [f"SI={num(si)}; Amount={num(p)}+{num(si)}=Rs {num(p+si)}."]))
    # SI MEDIUM
    for p in range(10000,100001,5000):
        for r in (5,7,8,9,10,12):
            for t in (2,3,4,5):
                si=p*r*t/100
                c.append(("simple-interest","MEDIUM",f"A sum of Rs {num(p)} is lent at simple interest of {r}% per annum. Find the interest for {t} years.", money(si), [money(si), money(si/2), money(p), money(si*2)], [f"SI = {num(p)} x {r} x {t}/100 = Rs {num(si)}."]))
                c.append(("simple-interest","MEDIUM",f"Rs {num(p)} amounts to what sum in {t} years at {r}% per annum simple interest?", money(p+si), [money(p+si), money(si), money(p), money(p-si)], [f"Amount = {num(p)} + {num(p)}x{r}x{t}/100 = Rs {num(p+si)}."]))
                c.append(("simple-interest","MEDIUM",f"At {r}% p.a. simple interest, in how many years will Rs {num(p)} earn Rs {num(si)} as interest?", str(t), [str(t), str(t+1), str(t+2), str(max(1,t-1))], [f"T = SIx100/(PxR) = {num(si)}x100/({num(p)}x{r}) = {t} years."]))
    # SI HARD
    for p in range(20000,150001,10000):
        for r in (6,8,10,12):
            for t in (2,3,4,5):
                si=p*r*t/100
                c.append(("simple-interest","HARD",f"A certain sum amounts to Rs {num(p+si)} in {t} years and to Rs {num(p+p*r*(t+1)/100)} in {t+1} years at simple interest. Find the sum.", money(p), [money(p), money(si), money(p+si), money(p/2)], [f"1 year interest = Rs {num(p*r/100)}. Sum = {num(p+si)} - {t}x{num(p*r/100)} = Rs {num(p)}."]))
                c.append(("simple-interest","HARD",f"Simple interest on a certain sum for {t} years at {r}% p.a. is Rs {num(si)}. Find the sum.", money(p), [money(p), money(si), money(p*2), money(si*2)], [f"P = SIx100/(RxT) = {num(si)}x100/({r}x{t}) = Rs {num(p)}."]))
                c.append(("simple-interest","HARD",f"The simple interest on Rs {num(p)} for {t} years is Rs {num(si)}. The rate of interest per annum is?", pct(r), [pct(r), pct(r+2), pct(r-2), pct(r+5)], [f"R = SIx100/(PxT) = {num(si)}x100/({num(p)}x{t}) = {r}%." ]))
    # CI EASY
    for p in range(2000,20001,1000):
        for r in (5,10,20):
            for t in (2,):
                amt=p*((1+r/100)**t); ci=amt-p
                c.append(("compound-interest","EASY",f"Find the compound interest on Rs {num(p)} for {t} years at {r}% per annum compounded annually.", money(ci), [money(ci), money(p*r*t/100), money(amt), money(ci+200)], [f"CI = {num(p)}[(1+{r}/100)^2 - 1] = Rs {num(ci)}."]))
                c.append(("compound-interest","EASY",f"What is the compound amount on Rs {num(p)} at {r}% p.a. for {t} years?", money(amt), [money(amt), money(p), money(p+ci-100), money(ci)], [f"Amount = {num(p)}(1+{r}/100)^2 = Rs {num(amt)}."]))
    # CI MEDIUM
    for p in range(5000,80001,5000):
        for r in (5,10):
            for t in (2,3):
                amt=p*((1+r/100)**t); ci=amt-p; si=p*r*t/100
                c.append(("compound-interest","MEDIUM",f"Compute compound interest on Rs {num(p)} at {r}% p.a. for {t} years (compounded annually).", money(ci), [money(ci), money(si), money(amt), money(ci+500)], [f"CI = {num(p)}[(1+{r}/100)^{t}-1] = Rs {num(ci)}."]))
                c.append(("compound-interest","MEDIUM",f"The compound interest on Rs {num(p)} at {r}% per annum for {t} years is how much more than simple interest?", money(ci-si), [money(ci-si), money(ci), money(si), money(ci+si)], [f"CI-SI = Rs {num(ci)} - Rs {num(si)} = Rs {num(ci-si)}."]))
                c.append(("compound-interest","MEDIUM",f"Rs {num(p)} invested at {r}% compound interest per annum becomes what amount after {t} years?", money(amt), [money(amt), money(ci), money(p+si), money(amt+1000)], [f"Amount = {num(p)}(1+{r}/100)^{t} = Rs {num(amt)}."]))
    # CI HARD
    for p in range(10000,100001,10000):
        for r in (5,10,20):
            for t in (2,3):
                amt=p*((1+r/100)**t); ci=amt-p; si=p*r*t/100
                c.append(("compound-interest","HARD",f"A sum of Rs {num(p)} is placed at {r}% p.a. compound interest. Find the interest earned in {t} years.", money(ci), [money(ci), money(si), money(ci+100), money(ci-100)], [f"CI = {num(p)}[(1+{r}/100)^{t}-1] = Rs {num(ci)}."]))
                c.append(("compound-interest","HARD",f"If Rs {num(p)} becomes Rs {num(amt)} at compound interest in {t} years, the rate of interest is:", pct(r), [pct(r), pct(r+5), pct(r-2), pct(r+10)], [f"{num(p)}(1+R/100)^{t}={num(amt)} => R={r}%." ]))
    # Ratio EASY
    for a in range(1,11):
        for bv in range(a+1,a+10):
            for k in (2,3,4,5,6,10):
                c.append(("ratio-and-proportion","EASY",f"Two numbers are in the ratio {a}:{bv}. If the first number is {a*k}, find the second.", str(bv*k), [str(bv*k), str(a*k), str(bv*k+k), str(bv*k-k)], [f"Second = {bv}/{a} x {a*k} = {bv*k}."]))
    # Ratio MEDIUM
    for a in range(2,10):
        for bv in range(a+1,12):
            for s in (50,100,150,200,300):
                total=(a+bv)*s
                c.append(("ratio-and-proportion","MEDIUM",f"Divide Rs {num(total)} between X and Y in the ratio {a}:{bv}. What is X's share?", money(a*s), [money(a*s), money(bv*s), money(total//2), money(a*s+50)], [f"X's share = {a}/({a}+{bv}) x {num(total)} = Rs {num(a*s)}."]))
    # Ratio HARD
    for a in range(2,8):
        for bv in range(a+1,10):
            for x in (2,3,4,5):
                c.append(("ratio-and-proportion","HARD",f"The ratio of two numbers is {a}:{bv}. If {x} is added to each, the ratio becomes {a+1}:{bv+1}. Find the smaller number.", str(a*(bv-a-x) if False else a*x*((bv-a))//( (bv-a) ) ), [str(a*x), str(bv*x), str(a*x+1), str(bv*x-1)], [f"Let numbers be {a}k and {bv}k. ({a}k+{x})/({bv}k+{x})={a+1}/{bv+1}. Solving gives k={x}; smaller = {a*x}."]))
    # Partnership EASY
    for a in range(10000,100001,10000):
        for bv in range(10000,100001,15000):
            profit=(a+bv)//10
            sa=profit*a//(a+bv); sb=profit-sa
            c.append(("partnership","EASY",f"Two persons invest Rs {num(a)} and Rs {num(bv)} in a business. Profit is Rs {num(profit)}. Find the first person's share.", money(sa), [money(sa), money(sb), money(profit), money(sa+500)], [f"Share = {a}/{a+bv} x {num(profit)} = Rs {num(sa)}."]))
    # Partnership MEDIUM
    for a in range(20000,80001,20000):
        for bv in range(30000,90001,30000):
            for ta,tb in ((6,12),(12,8),(9,12)):
                profit=((a*ta+bv*tb)//1000)*100
                if profit<=0: continue
                sa=profit*(a*ta)//(a*ta+bv*tb); sb=profit-sa
                c.append(("partnership","MEDIUM",f"A puts Rs {num(a)} for {ta} months, B puts Rs {num(bv)} for {tb} months. Profit is Rs {num(profit)}. A's share is?", money(sa), [money(sa), money(sb), money(profit//2), money(sa-1000)], [f"Ratio {a*ta}:{bv*tb}. A gets {a*ta}/{a*ta+bv*tb} x {num(profit)} = Rs {num(sa)}."]))
    # Partnership HARD
    for a in range(30000,90001,15000):
        for bv in range(20000,80001,20000):
            profit=((a+bv)//5)
            sa=profit*a//(a+bv); sb=profit-sa
            c.append(("partnership","HARD",f"A invests Rs {num(a)} and B invests Rs {num(bv)}. B is a sleeping partner and gets 25% of profit; rest is divided in capital ratio. Profit is Rs {num(profit)}. Find A's share.", money((profit-profit*25//100)*a//(a+bv)), [money((profit-profit*25//100)*a//(a+bv)), money(sa), money(sb), money(profit//2)], [f"Sleeping partner gets 25% = Rs {num(profit*25//100)}. Remaining Rs {num(profit-profit*25//100)} divided by capital ratio. A = {a}/{a+bv} x {num(profit-profit*25//100)} = Rs {num((profit-profit*25//100)*a//(a+bv))}."]))
    # Average EASY
    for base in range(10,101,5):
        vals=[base,base+10,base+20,base+30,base+40]
        s=sum(vals); av=s/5
        c.append(("average","EASY",f"What is the average of {vals[0]}, {vals[1]}, {vals[2]}, {vals[3]} and {vals[4]}?", num(av), [num(av), num(av+5), num(av-5), num(s)], [f"Average = {s}/5 = {num(av)}."]))
    # Average MEDIUM
    for n in range(5,31,5):
        for av in range(20,81,10):
            extra=av+10
            new_av=(n*av+extra)/(n+1)
            c.append(("average","MEDIUM",f"The average of {n} numbers is {av}. If {extra} is added, the new average is?", num(new_av), [num(new_av), num(av), num(new_av+1), num(new_av-1)], [f"New average = ({n}x{av}+{extra})/{n+1} = {num(n*av+extra)}/{n+1} = {num(new_av)}."]))
    # Average HARD
    for n in range(8,26,2):
        for av in range(30,71,10):
            old=av-10; new=av+20
            new_av=(n*av-old+new)/n
            c.append(("average","HARD",f"Average age of {n} people is {av} years. A person aged {old} leaves and another aged {new} joins. New average?", num(new_av), [num(new_av), num(av), num(new_av+2), num(new_av-2)], [f"New average = ({n}x{av}-{old}+{new})/{n} = {num(n*av-old+new)}/{n} = {num(new_av)}."]))
    return c

def main():
    existing=json.loads((OUT/"existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    base=json.loads((OUT/"generated_batch2.json").read_text(encoding="utf-8"))
    registry=Registry(existing,semantic_threshold=0.93)
    for r in base: registry.add(r["question_text"])
    counts=Counter((r["chapter_slug"],r["difficulty"]) for r in base)
    accepted=list(base)
    rng=random.Random("batch2-fill2")
    cands=gen()
    rng.shuffle(cands)
    added=0; rej=Counter()
    for chapter,difficulty,text,answer,options,explanation in cands:
        if counts[(chapter,difficulty)]>=70: continue
        if isinstance(explanation,list): explanation=explanation[0]
        # fix options type
        opts=options
        rec=make_record(chapter,difficulty,text,answer,opts,explanation,SRC,rng)
        issues=validate_question(chapter,difficulty,rec["question_text"],rec["options"][rec["correct_option"]],[rec["options"][k] for k in "ABCD"],rec["explanation"],registry)
        if issues:
            for iss in issues: rej[iss.code]+=1
            continue
        registry.add(rec["question_text"]); accepted.append(rec); counts[(chapter,difficulty)]+=1; added+=1
    accepted.sort(key=lambda r:(CHAPTERS.index(r["chapter_slug"]),DIFFS.index(r["difficulty"]),r["question_text"]))
    (OUT/"generated_batch2.json").write_text(json.dumps(accepted,ensure_ascii=False,indent=2),encoding="utf-8")
    print("added",added,"total",len(accepted))
    for ch in CHAPTERS:
        for d in DIFFS: print(ch,d,counts[(ch,d)])
    print("rejections",dict(rej.most_common(10)))

if __name__=='__main__':
    main()
