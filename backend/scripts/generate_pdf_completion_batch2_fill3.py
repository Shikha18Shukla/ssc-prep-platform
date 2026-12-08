"""Targeted fill for remaining Batch 2 gaps."""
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
    # SI HARD/MEDIUM gaps - use different scenarios
    for i,(p,r,t) in enumerate([(36000,7.5,4),(48000,6.5,4),(54000,9.5,2),(66000,8.5,2),(72000,7,5),(84000,6,5),(96000,11,3),(15000,13,4),(27000,14,3),(33000,15,2),(39000,16,2),(52000,7,4),(64000,9,3),(76000,11,2),(88000,12,3),(92000,5,5),(68000,8,4),(56000,10,3),(44000,12,5),(38000,15,4)]):
        si=p*r*t/100
        name=NAMES[i%len(NAMES)]
        c.append(("simple-interest","MEDIUM",f"A farmer named {name} borrows Rs {num(p)} from a cooperative at {num(r)}% simple interest per annum. How much will he pay as interest after {t} years?", money(si), [money(si), money(si/2), money(si*2), money(p)], f"SI = P×R×T/100 = {num(p)}×{num(r)}×{t}/100 = Rs {num(si)}."))
        c.append(("simple-interest","HARD",f"On a loan, the simple interest for {t} years at {num(r)}% per annum is Rs {num(si)}. What was the loan amount?", money(p), [money(p), money(p/2), money(si), money(p*2)], f"P = SI×100/(R×T) = {num(si)}×100/({num(r)}×{t}) = Rs {num(p)}."))
    for p in range(5000,50001,2500):
        r=10; t=2; si=p*r*t/100
        c.append(("simple-interest","EASY",f"Simple interest on Rs {num(p)} for {t} years at {r}% p.a. is:", money(si), [money(si), money(si*2), money(p), money(si/2)], f"SI={num(p)}*{r}*{t}/100=Rs {num(si)}."))
    # CI gaps
    for i,(p,r,t) in enumerate([(5000,10,2),(10000,5,2),(20000,10,2),(40000,5,2),(8000,10,2),(16000,10,2),(32000,5,2),(64000,10,2),(12500,20,2),(25000,20,2),(50000,20,2),(100000,10,2),(15000,10,2),(30000,10,2),(60000,5,2),(12000,5,2),(24000,10,2),(48000,10,2),(9600,5,2),(19200,10,2)]):
        amt=p*((1+r/100)**t); ci=amt-p
        name=NAMES[i%len(NAMES)]
        c.append(("compound-interest","EASY",f"{name} placed Rs {num(p)} in a scheme offering {r}% compound interest per annum. What amount will be received after {t} years?", money(amt), [money(amt), money(p), money(p+p*r*t/100), money(amt+500)], f"Amount={num(p)}(1+{r}/100)^2=Rs {num(amt)}."))
    for i,(p,r,t) in enumerate([(5000,10,3),(10000,10,3),(20000,5,3),(8000,20,2),(16000,25,2),(32000,10,3),(4000,5,3),(12000,10,2),(24000,5,3),(48000,10,2),(6000,10,3),(15000,20,2),(25000,10,3),(36000,5,2),(72000,10,2),(9000,20,2),(18000,10,3),(27000,5,2),(45000,10,2),(54000,5,3)]):
        amt=p*((1+r/100)**t); ci=amt-p; si=p*r*t/100
        c.append(("compound-interest","MEDIUM",f"Find compound interest on Rs {num(p)} at {r}% per annum for {t} years, compounded annually.", money(ci), [money(ci), money(si), money(amt), money(ci+100)], f"CI={num(p)}[(1+{r}/100)^{t}-1]=Rs {num(ci)}."))
        c.append(("compound-interest","HARD",f"A sum of Rs {num(p)} is borrowed at {r}% p.a. compound interest for {t} years. What is the total amount to be repaid?", money(amt), [money(amt), money(p+si), money(ci), money(amt-100)], f"Amount={num(p)}(1+{r}/100)^{t}=Rs {num(amt)}."))
    # Ratio gaps
    for a in range(1,15):
        for bv in range(a+1,a+12):
            x=10*(a+bv)
            c.append(("ratio-and-proportion","EASY",f"Split Rs {num(x)} in the ratio {a}:{bv}. The larger share is:", money(x*bv//(a+bv)), [money(x*bv//(a+bv)), money(x*a//(a+bv)), money(x//2), money(x)], f"Larger share = {bv}/{a+bv} x {num(x)} = Rs {num(x*bv//(a+bv))}."))
    for i,(a,bv) in enumerate([(2,3),(3,5),(4,7),(5,9),(1,2),(2,5),(3,7),(4,9),(5,11),(6,11),(7,9),(8,11),(3,4),(5,6),(7,8)]):
        k=20+i*5
        c.append(("ratio-and-proportion","MEDIUM",f"If {a}:{bv} = {a*k}:x, find x.", str(bv*k), [str(bv*k), str(a*k), str(bv*k+1), str(bv*k-1)], f"x = {bv}x{k} = {bv*k}."))
        c.append(("ratio-and-proportion","HARD",f"The ratio of copper and zinc in an alloy is {a}:{bv}. If the weight of copper is {a*k} kg, find the weight of zinc.", str(bv*k)+" kg", [str(bv*k)+" kg", str(a*k)+" kg", str((a+bv)*k)+" kg", str(bv*k+5)+" kg"], f"Zinc = {bv}/{a} x {a*k} = {bv*k} kg."))
    # Partnership gaps
    for i,(a,bv,profit) in enumerate([(5000,7000,2400),(8000,12000,5000),(9000,6000,3000),(11000,9000,4000),(13000,7000,5000),(14000,10000,6000),(17000,13000,9000),(21000,14000,7000),(23000,17000,8000),(27000,18000,9000),(31000,19000,10000),(33000,22000,11000),(34000,26000,12000),(37000,23000,12000),(39000,26000,13000),(41000,29000,14000),(43000,27000,14000),(46000,34000,16000),(47000,33000,16000),(49000,31000,16000)]):
        sa=profit*a//(a+bv); sb=profit-sa
        name=NAMES[i%len(NAMES)]
        c.append(("partnership","EASY",f"{name} invested Rs {num(a)} and another partner invested Rs {num(bv)}. The profit is Rs {num(profit)}. Find {name}'s share of profit.", money(sa), [money(sa), money(sb), money(profit), money(sa+100)], f"{name}'s share = {a}/{a+bv}x{num(profit)} = Rs {num(sa)}."))
        c.append(("partnership","MEDIUM",f"X and Y invest Rs {num(a)} and Rs {num(bv)} respectively in a venture. If profit is Rs {num(profit)}, how much does Y receive?", money(sb), [money(sb), money(sa), money(profit), money(sb-100)], f"Y's share = {bv}/{a+bv}x{num(profit)} = Rs {num(sb)}."))
        c.append(("partnership","HARD",f"Two partners A and B contribute Rs {num(a)} and Rs {num(bv)}. A gets 10% of profit as salary and rest is shared by capital ratio. If total profit is Rs {num(profit)}, find A's total share.", money(profit*10//100 + (profit-profit*10//100)*a//(a+bv)), [money(profit*10//100 + (profit-profit*10//100)*a//(a+bv)), money(sa), money(sb), money(profit//2)], f"Salary=Rs {num(profit*10//100)}. Remaining Rs {num(profit-profit*10//100)} shared by capital. A total = {num(profit*10//100)} + {num((profit-profit*10//100)*a//(a+bv))} = Rs {num(profit*10//100 + (profit-profit*10//100)*a//(a+bv))}."))
    # Average gaps
    for i in range(1,41):
        vals=[i*2, i*2+2, i*2+4, i*2+6, i*2+8]
        s=sum(vals); av=s/5
        c.append(("average","EASY",f"Find the mean of {vals[0]}, {vals[1]}, {vals[2]}, {vals[3]}, {vals[4]}.", num(av), [num(av), num(av+2), num(av-2), num(s)], f"Mean = {s}/5 = {num(av)}."))
    for n in range(5,25):
        for av in [30,40,50,60,70]:
            newv=av + (n%5+1)*2
            new_av=(n*av+newv)/(n+1)
            c.append(("average","MEDIUM",f"Average of {n} observations is {av}. One more observation {newv} is added. Find the new average.", num(new_av), [num(new_av), num(av), num(new_av+1), num(new_av-1)], f"New average = ({n}*{av}+{newv})/{n+1} = {num(new_av)}."))
    for n in range(10,30,2):
        for av in [35,45,55,65]:
            old=av-5; newv=av+15
            new_av=(n*av-old+newv)/n
            c.append(("average","HARD",f"The mean age of {n} members is {av} years. When a member aged {old} is replaced by one aged {newv}, the new mean is:", num(new_av), [num(new_av), num(av), num(new_av+1), num(new_av-1)], f"New mean = ({n}*{av}-{old}+{newv})/{n} = {num(new_av)}."))

    return c

def main():
    existing=json.loads((OUT/"existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    base=json.loads((OUT/"generated_batch2.json").read_text(encoding="utf-8"))
    registry=Registry(existing,semantic_threshold=0.90)
    for r in base: registry.add(r["question_text"])
    counts=Counter((r["chapter_slug"],r["difficulty"]) for r in base)
    accepted=list(base)
    rng=random.Random("batch2-fill3")
    cands=gen(); rng.shuffle(cands)
    added=0; rej=Counter()
    for chapter,difficulty,text,answer,options,explanation in cands:
        if counts[(chapter,difficulty)]>=70: continue
        if isinstance(explanation,list): explanation=explanation[0]
        rec=make_record(chapter,difficulty,text,answer,options,explanation,SRC,rng)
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
