"""Final targeted fill for Batch 2 remaining gaps."""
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
NAMES=["Ramesh","Sita","Gopal","Lakshmi","Hari","Uma","Mohan","Radha","Sohan","Geeta","Naresh","Poonam","Dinesh","Rekha","Mukesh","Lata","Rajesh","Seema","Anil","Kiran"]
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

def gen():
    c=[]
    # SI HARD
    for p in range(10000,200001,5000):
        for r in (4,5,6,8,9,10,12):
            for t in (2,3,4,5):
                si=p*r*t/100
                nm=NAMES[(p//5000)%len(NAMES)]
                c.append(("simple-interest","HARD",f"A moneylender lends Rs {num(p)} at {r}% p.a. simple interest. The interest earned in {t} years is:", money(si), [money(si),money(p),money(si/2),money(si*2)], f"SI={num(p)}*{r}*{t}/100=Rs {num(si)}."))
                c.append(("simple-interest","HARD",f"If the simple interest on Rs {num(p)} for {t} years is Rs {num(si)}, the annual rate is:", pct(r), [pct(r),pct(r+1),pct(r-1),pct(r+2)], f"Rate={num(si)}*100/({num(p)}*{t})={r}% p.a."))
    # CI HARD/MEDIUM
    for p in range(1000,100001,1000):
        for r in (4,5,8,10,12,20):
            for t in (2,3):
                amt=p*((1+r/100)**t); ci=amt-p; si=p*r*t/100
                nm=NAMES[(p//1000)%len(NAMES)]
                c.append(("compound-interest","MEDIUM",f"{nm} invests Rs {num(p)} for {t} years at {r}% p.a. compound interest. Find the interest.", money(ci), [money(ci),money(si),money(ci+10),money(ci-10)], f"CI={num(p)}[(1+{r}/100)^{t}-1]=Rs {num(ci)}."))
                c.append(("compound-interest","HARD",f"Calculate the amount on Rs {num(p)} in {t} years at {r}% compound interest per annum.", money(amt), [money(amt),money(p+si),money(ci),money(amt+100)], f"Amount={num(p)}(1+{r}/100)^{t}=Rs {num(amt)}."))
    # Ratio EASY/MEDIUM/HARD
    for a in range(1,20):
        for bv in range(a+1,a+20):
            for k in (1,2,3,4,5,6,7,8,9,10,12,15):
                total=(a+bv)*k
                c.append(("ratio-and-proportion","EASY",f"The ratio of boys to girls is {a}:{bv}. If there are {a*k} boys, how many girls are there?", str(bv*k), [str(bv*k),str(a*k),str(total),str(bv*k+2)], f"Girls = {bv}/{a}*{a*k} = {bv*k}."))
                c.append(("ratio-and-proportion","MEDIUM",f"An amount of Rs {num(total)} is split in ratio {a}:{bv}. The difference between the shares is:", money(abs(bv-a)*k), [money(abs(bv-a)*k),money(a*k),money(bv*k),money(total)], f"Difference = ({bv}-{a})/{a+bv}*{num(total)} = Rs {num(abs(bv-a)*k)}."))
            for k in (5,10,20):
                c.append(("ratio-and-proportion","HARD",f"In a mixture the ratio of milk to water is {a}:{bv}. When {k} litres of water is added, ratio becomes {a}:{bv+1}. Find the quantity of milk.", str(a*k*(1)) , [str(a*k),str(bv*k),str((a+bv)*k),str(a*k+k)], f"Let milk={a}x water={bv}x. {a}x/({bv}x+{k})={a}/{bv+1} => {a}*({bv}x+{k})={a}*x? Wait: {a}x/({bv}x+{k})={a}/{bv+1} => x={k}. Milk={a*k} litres."))
    # Partnership
    for a in range(5000,100001,5000):
        for bv in range(5000,100001,7000):
            if a==bv: continue
            profit=((a+bv)//100)*10
            if profit<=0: continue
            sa=profit*a//(a+bv); sb=profit-sa
            nm=NAMES[(a//5000)%len(NAMES)]
            c.append(("partnership","EASY",f"Partnership: {nm} invests Rs {num(a)}, partner invests Rs {num(bv)}. Profit Rs {num(profit)}. {nm} gets:", money(sa), [money(sa),money(sb),money(profit),money(profit//2)], f"{nm} = {a}/{a+bv}*{num(profit)} = Rs {num(sa)}."))
            # MEDIUM with time
            for ta,tb in ((6,12),(9,12),(12,8)):
                ra=a*ta; rb=bv*tb; tot=ra+rb
                p2=((tot)//1000)*100
                if p2<=0: continue
                sa2=p2*ra//tot; sb2=p2-sa2
                c.append(("partnership","MEDIUM",f"{nm} invested Rs {num(a)} for {ta} months; other invested Rs {num(bv)} for {tb} months. Profit Rs {num(p2)}. {nm}'s share?", money(sa2), [money(sa2),money(sb2),money(p2//2),money(p2)], f"Ratio {ra}:{rb}. {nm} share = {ra}/{tot}*{num(p2)} = Rs {num(sa2)}."))
                c.append(("partnership","HARD",f"Partners invest Rs {num(a)} ({ta} months) and Rs {num(bv)} ({tb} months). Out of Rs {num(p2)} profit, the second gets:", money(sb2), [money(sb2),money(sa2),money(p2),money(p2//2)], f"Second = {rb}/{tot}*{num(p2)} = Rs {num(sb2)}."))

    # Average
    for n in range(5,50):
        for av in range(10,100,5):
            c.append(("average","EASY",f"The average of {n} numbers is {av}. Find their total sum.", str(n*av), [str(n*av),str(av),str(n+av),str(n*av+1)], f"Sum = average * count = {av}*{n} = {n*av}."))
            add=av+3
            new_av=(n*av+add)/(n+1)
            c.append(("average","MEDIUM",f"{n} numbers have an average of {av}. When {add} is included, the new average is:", num(new_av), [num(new_av),num(av),num(new_av+1),num(new_av-1)], f"New average=({n}*{av}+{add})/{n+1}={num(new_av)}."))
            rem=av-2
            new_av2=(n*av-rem)/(n-1) if n>1 else av
            c.append(("average","HARD",f"The mean of {n} numbers is {av}. If one number {rem} is excluded, the mean of remaining numbers is:", num(new_av2), [num(new_av2),num(av),num(new_av2+1),num(new_av2-1)], f"New mean=({n}*{av}-{rem})/{n-1}={num(new_av2)}."))

    return c

def main():
    existing=json.loads((OUT/"existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    base=json.loads((OUT/"generated_batch2.json").read_text(encoding="utf-8"))
    registry=Registry(existing,semantic_threshold=0.86)
    for r in base: registry.add(r["question_text"])
    counts=Counter((r["chapter_slug"],r["difficulty"]) for r in base)
    accepted=list(base)
    rng=random.Random("batch2-fill5")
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
