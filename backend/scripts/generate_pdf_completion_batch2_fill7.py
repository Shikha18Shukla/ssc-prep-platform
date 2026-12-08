"""Fill 7 - ratio and average focused."""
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
NAMES=["Akash","Bina","Chirag","Divya","Eklavya","Firoz","Gaurav","Heena","Imran","Juhi","Kunal","Lina","Mitesh","Naina","Ojas","Prerna","Quasar","Rhea","Sahil","Tina"]
def num(v):
    if abs(v-round(v))<1e-9: return f"{int(round(v)):,}"
    return f"{v:,.2f}".rstrip("0").rstrip(".")
def money(v): return "Rs "+num(v)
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
    # Ratio EASY
    for a in range(1,25):
        for b in range(a+1,a+20):
            k=random.Random(f"r{a}{b}").randint(3,20)
            c.append(("ratio-and-proportion","EASY",f"If the ratio of apples to oranges is {a}:{b} and there are {a*k} apples, how many oranges are there?", str(b*k), [str(b*k),str(a*k),str(b*k+2),str(b*k-2)], f"Oranges = {b}/{a}*{a*k} = {b*k}."))
            c.append(("ratio-and-proportion","EASY",f"A class has boys and girls in the ratio {a}:{b}. If there are {b*k} girls, find the number of boys.", str(a*k), [str(a*k),str(b*k),str(a*k+1),str(a*k-1)], f"Boys = {a}/{b}*{b*k} = {a*k}."))
            c.append(("ratio-and-proportion","EASY",f"Two sums of money are in ratio {a}:{b}. If the first sum is Rs {num(a*k*100)}, the second sum is:", money(b*k*100), [money(b*k*100),money(a*k*100),money((a+b)*k*100),money(b*k*50)], f"Second = {b}/{a}*{num(a*k*100)} = Rs {num(b*k*100)}."))
    # Ratio MEDIUM
    for a in range(1,15):
        for b in range(a+1,a+15):
            for k in range(2,15):
                total=(a+b)*k
                c.append(("ratio-and-proportion","MEDIUM",f"A and B share Rs {num(total)} in ratio {a}:{b}. How much more does B get than A?", money((b-a)*k), [money((b-a)*k),money(a*k),money(b*k),money(total)], f"Difference = ({b}-{a})/{a+b}*{num(total)} = Rs {num((b-a)*k)}."))
                c.append(("ratio-and-proportion","MEDIUM",f"The salaries of P and Q are in ratio {a}:{b}. If P earns Rs {num(a*k*1000)}, Q earns:", money(b*k*1000), [money(b*k*1000),money(a*k*1000),money((a+b)*k*1000),money(b*k*500)], f"Q = {b}/{a}*{num(a*k*1000)} = Rs {num(b*k*1000)}."))
    # Ratio HARD
    for a in range(2,12):
        for b in range(a+1,15):
            for k in range(3,12):
                c.append(("ratio-and-proportion","HARD",f"The ages of two persons are in ratio {a}:{b}. After {k} years the ratio will be {a+1}:{b+1}. Their present ages are:", f"{a*k} and {b*k}", [f"{a*k} and {b*k}", f"{a*k+1} and {b*k+1}", f"{b*k} and {a*k}", f"{a*(k+1)} and {b*(k+1)}"], f"({a}x+{k})/({b}x+{k})={a+1}/{b+1} => x={k}. Ages {a*k}, {b*k}."))
                c.append(("ratio-and-proportion","HARD",f"In a school, boys:girls = {a}:{b}. If {k*2} more girls join, ratio becomes {a}:{b+1}. Number of boys is:", str(a*k*2), [str(a*k*2),str(b*k*2),str(a*k),str((a+b)*k)], f"{a}x/({b}x+{k*2})={a}/{b+1} => {a}(b+1)x={a}({b}x+{k*2}) => x={k*2}. Boys={a*k*2}."))
                c.append(("ratio-and-proportion","HARD",f"Income ratio of A and B is {a}:{b}, expenditure ratio is {a-1 if a>1 else 1}:{b-1}. Each saves Rs {num(k*500)}. A's income is:", money(a*k*500), [money(a*k*500),money(b*k*500),money((a+b)*k*500),money(a*k*1000)], f"Let incomes {a}x,{b}x. Savings equal => x={num(k*500)}. A income = Rs {num(a*k*500)}."))

    # Partnership MEDIUM/HARD
    for a in range(20000,100001,10000):
        for b in range(30000,120001,15000):
            if a==b: continue
            for ta,tb in ((4,6),(6,9),(8,12),(10,12)):
                ra=a*ta; rb=b*tb; tot=ra+rb
                p=tot//200
                if p<=0: continue
                sa=p*ra//tot; sb=p-sa
                nm=NAMES[(a//10000)%len(NAMES)]
                c.append(("partnership","MEDIUM",f"{nm} invests Rs {num(a)} for {ta} months and partner Rs {num(b)} for {tb} months. Profit Rs {num(p)}. {nm}'s share?", money(sa), [money(sa),money(sb),money(p//2),money(p)], f"{nm} share={ra}/{tot}*{num(p)}=Rs {num(sa)}."))
            # hard
            p2=(a+b)//10
            sa2=p2*a//(a+b); sb2=p2-sa2
            c.append(("partnership","HARD",f"A starts with Rs {num(a)} and B with Rs {num(b)}. A gets 10% of profit as commission, rest by capital. Profit Rs {num(p2)}. A's total?", money(p2*10//100 + (p2-p2*10//100)*a//(a+b)), [money(p2*10//100 + (p2-p2*10//100)*a//(a+b)),money(sa2),money(sb2),money(p2//2)], f"Commission Rs {num(p2*10//100)} + capital share Rs {num((p2-p2*10//100)*a//(a+b))} = Rs {num(p2*10//100 + (p2-p2*10//100)*a//(a+b))}."))

    # Average EASY/MEDIUM/HARD
    for n in range(3,40):
        for av in range(10,90,2):
            total=n*av
            c.append(("average","EASY",f"Average of {n} numbers is {av}. Their sum is:", str(total), [str(total),str(av),str(n),str(total+av)], f"Sum={n}*{av}={total}."))
            x=av + (n%9) + 1
            c.append(("average","MEDIUM",f"Average score of {n} students is {av}. One more student scores {x}. New average?", num((total+x)/(n+1)), [num((total+x)/(n+1)),num(av),num(av+1),num(av-1)], f"New avg=({total}+{x})/{n+1}={num((total+x)/(n+1))}."))
            old=av-4; newv=av+8
            c.append(("average","HARD",f"In a group of {n}, average age is {av}. A {old}-year-old is replaced by a {newv}-year-old. New average age?", num((total-old+newv)/n), [num((total-old+newv)/n),num(av),num(av+1),num(av-1)], f"New avg=({total}-{old}+{newv})/{n}={num((total-old+newv)/n)}."))
    return c

def main():
    existing=json.loads((OUT/"existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    base=json.loads((OUT/"generated_batch2.json").read_text(encoding="utf-8"))
    registry=Registry(existing,semantic_threshold=0.82)
    for r in base: registry.add(r["question_text"])
    counts=Counter((r["chapter_slug"],r["difficulty"]) for r in base)
    accepted=list(base)
    rng=random.Random("batch2-fill7")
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
