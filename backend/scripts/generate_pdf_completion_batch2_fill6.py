"""Fill 6 - diverse scenario variants."""
from __future__ import annotations
import json, random, sys
from collections import Counter
from pathlib import Path
SCRIPTS=Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from arithmetic_completion_validate import Registry, validate_question  # noqa: E402
BASE=SCRIPTS.parent; OUT=BASE/"data"/"pdf_completion"
CHAPTERS=["simple-interest","compound-interest","ratio-and-proportion","partnership","average"]
DIFFS=["EASY","MEDIUM","HARD"]
NAMES=["Asha","Bala","Chitra","Dilip","Esha","Farhan","Gita","Hema","Iqbal","Jaya","Kamal","Leela","Madan","Nitin","Om","Priti","Qadir","Rani","Sanjay","Tara"]
def num(v):
    if abs(v-round(v))<1e-9: return f"{int(round(v)):,}"
    return f"{v:,.2f}".rstrip("0").rstrip(".")
def money(v): return "Rs "+num(v)
def pct(v): return num(v)+"%"
def mr(ch,diff,text,answer,options,explanation,source,rng):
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
    return {"subject_slug":"maths","subcategory_slug":"arithmetic-maths","chapter_slug":ch,"question_text":text,"options":{k:v for k,v in zip("ABCD",opts)},"correct_option":correct,"explanation":explanation,"difficulty":diff,"is_pyq":False,"source":source}
SRC="Original: Batch 2 PDF-completion pattern (SI/CI/Ratio/Partnership/Average) with independently recomputed answer."
contexts_si = ["from a bank","from a money lender","from a cooperative society","from a friend","for a business","for house repair","for education","for buying a vehicle"]
contexts_ci = ["in a bank","in a post office scheme","in a fixed deposit","in a mutual fund scheme","in a savings certificate","in a recurring deposit scheme"]

def gen():
    c=[]
    # SI HARD
    for p in range(15000,150001,3000):
        for r in (5,7.5,8,10,12.5):
            for t in (2,3,4):
                si=p*r*t/100
                nm=NAMES[(p//3000)%len(NAMES)]
                ctx=contexts_si[(p//3000)%len(contexts_si)]
                c.append(("simple-interest","HARD",f"{nm} borrowed Rs {num(p)} {ctx} at {num(r)}% per annum simple interest. How much interest is due after {t} years?", money(si), [money(si),money(p),money(si/2),money(si*1.5)], f"SI = {num(p)}*{num(r)}*{t}/100 = Rs {num(si)}."))
                c.append(("simple-interest","HARD",f"Principal = Rs {num(p)}, rate = {num(r)}% p.a. simple interest, time = {t} years. The amount is:", money(p+si), [money(p+si),money(si),money(p),money(p+si+500)], f"Amount = {num(p)} + {num(si)} = Rs {num(p+si)}."))
    # CI HARD
    for p in range(2000,120001,2000):
        for r in (5,10,12,20):
            for t in (2,3):
                amt=p*((1+r/100)**t); ci=amt-p; si=p*r*t/100
                nm=NAMES[(p//2000)%len(NAMES)]
                ctx=contexts_ci[(p//2000)%len(contexts_ci)]
                c.append(("compound-interest","HARD",f"{nm} deposited Rs {num(p)} {ctx} at {r}% p.a. compound interest for {t} years. The maturity amount is:", money(amt), [money(amt),money(p+si),money(ci),money(amt-100)], f"A={num(p)}(1+{r}/100)^{t}=Rs {num(amt)}."))
                c.append(("compound-interest","HARD",f"Find CI on Rs {num(p)} at {r}% per annum for {t} years (annual compounding).", money(ci), [money(ci),money(si),money(ci+10),money(ci-10)], f"CI={num(p)}[(1+{r}/100)^{t}-1]=Rs {num(ci)}."))
    # Ratio all
    for a in range(1,30):
        for b in range(a+1,a+15):
            for k in range(2,15):
                total=(a+b)*k
                c.append(("ratio-and-proportion","EASY",f"Rs {num(total)} is shared between two persons in ratio {a}:{bv if False else b}. The smaller share is:", money(min(a,b)*k), [money(a*k),money(b*k),money(total//2),money(total)], f"Smaller share = {min(a,b)}/{a+b}*{num(total)} = Rs {num(min(a,b)*k)}."))
            for k in range(3,12):
                c.append(("ratio-and-proportion","MEDIUM",f"Two quantities are in ratio {a}:{b}. If their sum is { (a+b)*k }, find the larger quantity.", str(max(a,b)*k), [str(max(a,b)*k),str(min(a,b)*k),str((a+b)*k),str(max(a,b)*k+1)], f"Larger = {max(a,b)}*{k} = {max(a,b)*k}."))
                c.append(("ratio-and-proportion","HARD",f"In an alloy, copper and tin are in ratio {a}:{b}. If total alloy is { (a+b)*k } kg, copper is:", str(a*k)+" kg", [str(a*k)+" kg",str(b*k)+" kg",str((a+b)*k)+" kg",str(a*k+1)+" kg"], f"Copper = {a}/{a+b}*{(a+b)*k} = {a*k} kg."))
    # Partnership
    for a in range(10000,120001,5000):
        for b in range(15000,120001,10000):
            if a==b: continue
            p1=(a+b)//20
            sa=p1*a//(a+b); sb=p1-sa
            nm=NAMES[(a//5000)%len(NAMES)]
            c.append(("partnership","MEDIUM",f"{nm} and partner invest Rs {num(a)} and Rs {num(b)}. Profit Rs {num(p1)}. Share of {nm}?", money(sa), [money(sa),money(sb),money(p1),money(p1//2)], f"{nm}={a}/{a+b}*{num(p1)}=Rs {num(sa)}."))
            for ta,tb in ((6,12),(12,9)):
                ra=a*ta; rb=b*tb; tot=ra+rb
                p2=tot//100
                if p2<=0: continue
                sa2=p2*ra//tot; sb2=p2-sa2
                c.append(("partnership","HARD",f"Capital Rs {num(a)} for {ta} months and Rs {num(b)} for {tb} months. Profit Rs {num(p2)}. Second share?", money(sb2), [money(sb2),money(sa2),money(p2),money(p2//2)], f"Ratio {ra}:{rb}. Second={rb}/{tot}*{num(p2)}=Rs {num(sb2)}."))
    # Average
    for n in range(4,60):
        for av in range(15,100,5):
            c.append(("average","EASY",f"Average of {n} values is {av}. The total is:", str(n*av), [str(n*av),str(av),str(n),str(n*av+n)], f"Total={n}*{av}={n*av}."))
            x=av+7
            c.append(("average","MEDIUM",f"Mean of {n} numbers is {av}. Adding {x} gives new mean:", num((n*av+x)/(n+1)), [num((n*av+x)/(n+1)),num(av),num(av+1),num(av-1)], f"New mean=({n}*{av}+{x})/{n+1}={num((n*av+x)/(n+1))}."))
            old=av-3; newv=av+9
            c.append(("average","HARD",f"{n} observations average {av}. Replace {old} by {newv}. New average is:", num((n*av-old+newv)/n), [num((n*av-old+newv)/n),num(av),num(av+1),num(av-1)], f"New avg=({n}*{av}-{old}+{newv})/{n}={num((n*av-old+newv)/n)}."))
    return c

def main():
    existing=json.loads((OUT/"existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    base=json.loads((OUT/"generated_batch2.json").read_text(encoding="utf-8"))
    registry=Registry(existing,semantic_threshold=0.84)
    for r in base: registry.add(r["question_text"])
    counts=Counter((r["chapter_slug"],r["difficulty"]) for r in base)
    accepted=list(base)
    rng=random.Random("batch2-fill6")
    cands=gen(); rng.shuffle(cands)
    added=0; rej=Counter()
    for chapter,difficulty,text,answer,options,explanation in cands:
        if counts[(chapter,difficulty)]>=70: continue
        if isinstance(explanation,list): explanation=explanation[0]
        rec=mr(chapter,difficulty,text,answer,options,explanation,SRC,rng)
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

if __name__=='__main__': main()
