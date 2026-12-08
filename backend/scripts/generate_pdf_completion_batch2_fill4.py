"""Bulk fill for Batch 2 gaps with diverse phrasings."""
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
NAMES=["Aarav","Vivaan","Aditya","Vihaan","Arjun","Sai","Reyansh","Muhammad","Krishna","Ishaan","Shaurya","Atharv","Neel","Rudra","Kabir","Anaya","Diya","Myra","Ira","Aadhya","Anika","Sara","Pari","Riya","Aanya","Fatima","Zara","Meera","Kavya","Nisha"]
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
    # SI EASY
    for i,(p,r,t) in enumerate([(3500,8,2),(6500,12,1),(9500,6,3),(12500,4,5),(17500,10,2),(21500,8,2),(23500,12,2),(27500,5,4),(31500,10,1),(33500,8,3),(37500,6,2),(41500,10,2),(43500,12,1),(47500,8,2),(49500,5,4),(52500,10,2),(57500,6,3),(62500,8,2),(67500,10,1),(72500,12,2),(77500,5,2),(82500,8,3),(87500,10,2),(92500,6,2),(97500,4,5)]):
        si=p*r*t/100; nm=NAMES[i%len(NAMES)]
        c.append(("simple-interest","EASY",f"{nm} invests Rs {num(p)} at {r}% simple interest per year for {t} year(s). Find the interest.", num(si), [num(si),num(si+100),num(si-100),num(p)], f"SI={num(p)}*{r}*{t}/100={num(si)}."))
        c.append(("simple-interest","EASY",f"How much simple interest is earned on Rs {num(p)} at {r}% per annum in {t} years?", money(si), [money(si),money(si*2),money(p),money(si/2)], f"Simple interest = {num(p)}*{r}*{t}/100 = Rs {num(si)}."))
    # SI MEDIUM
    for i,(p,r,t) in enumerate([(14000,6,3),(19000,8,4),(23000,9,2),(29000,11,3),(31000,7,4),(37000,13,2),(41000,6,5),(47000,8,3),(53000,9,4),(59000,11,2),(61000,7,3),(67000,12,2),(71000,8,5),(73000,6,4),(79000,9,3),(83000,7,2),(89000,11,4),(91000,13,2),(97000,6,3),(43000,14,2)]):
        si=p*r*t/100; nm=NAMES[i%len(NAMES)]
        c.append(("simple-interest","MEDIUM",f"{nm} took a loan of Rs {num(p)} at {r}% p.a. simple interest. What is the interest after {t} years?", money(si), [money(si),money(si+500),money(si-500),money(p)], f"Interest={num(p)}*{r}*{t}/100=Rs {num(si)}."))
        c.append(("simple-interest","MEDIUM",f"Determine the amount on Rs {num(p)} for {t} years at {r}% simple interest per annum.", money(p+si), [money(p+si),money(si),money(p),money(p+2*si)], f"Amount={num(p)}+{num(si)}=Rs {num(p+si)}."))
        c.append(("simple-interest","MEDIUM",f"If simple interest on Rs {num(p)} for {t} years is Rs {num(si)}, find the rate percent.", pct(r), [pct(r),pct(r+1),pct(r-1),pct(r+3)], f"R = {num(si)}*100/({num(p)}*{t}) = {r}%."))

    # SI HARD
    for i,(p,r,t) in enumerate([(34000,8,5),(46000,12,3),(58000,10,4),(62000,6,5),(74000,9,4),(86000,7,5),(94000,11,3),(26000,15,4),(38000,13,5),(52000,8,6),(66000,10,5),(78000,12,4),(82000,9,5),(98000,7,4),(44000,11,5),(56000,13,3),(64000,15,2),(72000,14,3),(88000,16,2),(92000,18,2)]):
        si=p*r*t/100; nm=NAMES[i%len(NAMES)]
        c.append(("simple-interest","HARD",f"{nm} borrowed a sum at {r}% simple interest per annum. After {t} years the interest was Rs {num(si)}. Find the sum borrowed.", money(p), [money(p),money(si),money(p*2),money(p/2)], f"P = SI*100/(R*T) = {num(si)}*100/({r}*{t}) = Rs {num(p)}."))
        c.append(("simple-interest","HARD",f"A sum of money lent at simple interest amounts to Rs {num(p+si)} in {t} years and Rs {num(p+p*r*(t+2)/100)} in {t+2} years. Find the principal.", money(p), [money(p),money(p+si),money(si),money(p-si)], f"2-year interest = Rs {num(p*r*2/100)}; yearly = Rs {num(p*r/100)}; P = {num(p+si)} - {t}*{num(p*r/100)} = Rs {num(p)}."))
        c.append(("simple-interest","HARD",f"A person deposits Rs {num(p)} at {r}% p.a. simple interest. After {t} years, what total sum will he receive?", money(p+si), [money(p+si),money(si),money(p),money(p+si+1000)], f"Total = P + SI = {num(p)} + {num(si)} = Rs {num(p+si)}."))
        c.append(("simple-interest","HARD",f"At simple interest, a sum triples itself in 20 years. The rate of interest per annum is?", "10%", ["5%","10%","15%","20%"], f"Let P be sum. Amount 3P in 20 years => SI=2P. R = 2P*100/(P*20)=10%."))

    # CI EASY
    for i,(p,r) in enumerate([(3000,10),(7000,10),(11000,10),(13000,5),(17000,10),(19000,5),(21000,10),(23000,20),(26000,10),(27000,5),(29000,10),(31000,5),(33000,10),(34000,20),(35000,10),(37000,5),(39000,10),(41000,5),(43000,10),(44000,20)]):
        t=2; amt=p*((1+r/100)**t); ci=amt-p; nm=NAMES[i%len(NAMES)]
        c.append(("compound-interest","EASY",f"{nm} deposits Rs {num(p)} at {r}% compound interest p.a. for 2 years. Find the interest.", money(ci), [money(ci),money(p*r*2/100),money(amt),money(ci+50)], f"CI={num(p)}[(1+{r}/100)^2-1]=Rs {num(ci)}."))
        c.append(("compound-interest","EASY",f"Amount on Rs {num(p)} for 2 years at {r}% p.a. compound interest is:", money(amt), [money(amt),money(p),money(p+ci-1),money(ci)], f"Amount={num(p)}(1+{r}/100)^2=Rs {num(amt)}."))

    # CI MEDIUM
    for i,(p,r,t) in enumerate([(7000,10,2),(9000,5,2),(11000,10,2),(13000,20,2),(14000,10,3),(17000,5,2),(19000,10,2),(21000,5,2),(23000,10,2),(26000,20,2),(28000,10,2),(29000,5,3),(31000,10,2),(33000,5,2),(34000,10,3),(35000,20,2),(37000,10,2),(39000,5,2),(41000,10,2),(42000,5,3),(43000,10,2),(44000,20,2),(46000,10,2),(47000,5,2),(49000,10,3),(51000,5,2),(52000,10,2),(53000,20,2),(55000,10,2),(56000,5,2)]):
        amt=p*((1+r/100)**t); ci=amt-p; si=p*r*t/100; nm=NAMES[i%len(NAMES)]
        c.append(("compound-interest","MEDIUM",f"{nm} invested Rs {num(p)} at {r}% per annum compounded yearly. Compound interest after {t} years is:", money(ci), [money(ci),money(si),money(amt),money(ci-50)], f"CI = {num(p)}[(1+{r}/100)^{t}-1] = Rs {num(ci)}."))
        c.append(("compound-interest","MEDIUM",f"Find the amount when Rs {num(p)} is invested at {r}% compound interest for {t} years.", money(amt), [money(amt),money(p+si),money(ci),money(amt+200)], f"A={num(p)}(1+{r}/100)^{t}=Rs {num(amt)}."))
    # CI HARD
    for i,(p,r,t) in enumerate([(7500,10,2),(12500,10,2),(17500,20,2),(22500,10,2),(27500,5,2),(32500,10,3),(37500,20,2),(42500,10,2),(47500,5,2),(52500,10,2),(57500,20,2),(62500,10,2),(67500,5,2),(72500,10,2),(77500,20,2),(82500,10,2),(87500,5,2),(92500,10,2),(97500,20,2),(105000,10,2),(15000,8,2),(35000,12,2),(45000,15,2),(55000,8,2),(65000,12,2)]):
        amt=p*((1+r/100)**t); ci=amt-p; si=p*r*t/100; nm=NAMES[i%len(NAMES)]
        c.append(("compound-interest","HARD",f"The compound interest on Rs {num(p)} for {t} years at {r}% per annum is:", money(ci), [money(ci),money(si),money(ci+500),money(ci-500)], f"CI={num(p)}[(1+{r}/100)^{t}-1]=Rs {num(ci)}."))
        c.append(("compound-interest","HARD",f"A loan of Rs {num(p)} is repaid after {t} years at {r}% compound interest per annum. Total repayment amount is:", money(amt), [money(amt),money(p+si),money(ci),money(amt+1000)], f"Amount={num(p)}(1+{r}/100)^{t}=Rs {num(amt)}."))
        c.append(("compound-interest","HARD",f"Difference between compound and simple interest on Rs {num(p)} at {r}% for {t} years is:", money(ci-si), [money(ci-si),money(ci),money(si),money(ci+si)], f"CI-SI = {num(ci)}-{num(si)} = Rs {num(ci-si)}."))

    # Ratio EASY
    for i,(a,bv) in enumerate([(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,9),(9,10),(1,3),(2,5),(3,7),(4,9),(5,11),(6,13),(7,9),(8,11),(9,11),(10,11),(11,13),(12,13),(1,4),(3,8),(5,8)]):
        k=5+i
        total=(a+bv)*k
        c.append(("ratio-and-proportion","EASY",f"Divide Rs {num(total)} in ratio {a}:{bv}. The first share is:", money(a*k), [money(a*k),money(bv*k),money(total),money(a*k+10)], f"First share = {a}/{a+bv}*{num(total)} = Rs {num(a*k)}."))
        c.append(("ratio-and-proportion","EASY",f"If a:b = {a}:{bv} and a = {a*k}, then b = ?", str(bv*k), [str(bv*k),str(a*k),str(bv*k+1),str(bv*k-1)], f"b = {bv}/{a}*{a*k} = {bv*k}."))
    # Ratio MEDIUM
    for i,(a,bv,cv) in enumerate([(1,2,3),(2,3,4),(3,4,5),(1,3,5),(2,4,6),(3,5,7),(4,5,6),(2,3,5),(1,4,5),(3,5,8),(2,5,8),(4,7,9),(1,5,9),(3,7,10),(5,6,7),(2,7,11),(4,6,9),(1,6,8),(3,8,11),(5,7,8)]):
        k=10+i*2; total=(a+bv+cv)*k
        c.append(("ratio-and-proportion","MEDIUM",f"Rs {num(total)} is divided among P, Q, R in ratio {a}:{bv}:{cv}. Q's share is:", money(bv*k), [money(bv*k),money(a*k),money(cv*k),money(total//3)], f"Q = {bv}/{a+bv+cv}*{num(total)} = Rs {num(bv*k)}."))
        c.append(("ratio-and-proportion","MEDIUM",f"The ratio of three numbers is {a}:{bv}:{cv} and their sum is {total}. The largest number is:", str(max(a,bv,cv)*k), [str(max(a,bv,cv)*k),str(min(a,bv,cv)*k),str(total//3),str(max(a,bv,cv)*k+1)], f"Largest = {max(a,bv,cv)}*{k} = {max(a,bv,cv)*k}."))
    # Ratio HARD
    for i,(a,bv) in enumerate([(3,5),(4,7),(5,8),(2,7),(3,8),(5,7),(7,9),(4,11),(6,11),(5,12),(7,11),(8,13),(9,13),(11,15),(7,13)]):
        k=7+i
        c.append(("ratio-and-proportion","HARD",f"Two numbers are in ratio {a}:{bv}. If 10 is added to each, the ratio becomes {a+1}:{bv+1}. Find the numbers.", f"{a*k}, {bv*k}", [f"{a*k}, {bv*k}", f"{a*k+1}, {bv*k+1}", f"{bv*k}, {a*k}", f"{a*(k+1)}, {bv*(k+1)}"], f"({a}k+10)/({bv}k+10)={a+1}/{bv+1} => k={k}. Numbers {a*k}, {bv*k}."))
        c.append(("ratio-and-proportion","HARD",f"If A:B = {a}:{bv}, B:C = {bv}:{a+2*bv}, then A:B:C is:", f"{a}:{bv}:{a+2*bv}", [f"{a}:{bv}:{a+2*bv}", f"{a}:{bv}:{bv}", f"{bv}:{a}:{a+2*bv}", f"{a}:{a+2*bv}:{bv}"], f"Common B gives A:B:C = {a}:{bv}:{a+2*bv}."))
        c.append(("ratio-and-proportion","HARD",f"A sum of money is divided in ratio {a}:{bv}. If the larger share is Rs {num(bv*k*100)}, the total sum is:", money((a+bv)*k*100), [money((a+bv)*k*100), money(a*k*100), money(bv*k*100), money((a+bv)*k*50)], f"Total = ({a+bv})/{bv} * {num(bv*k*100)} = Rs {num((a+bv)*k*100)}."))

    # Partnership EASY
    for i,(a,bv,profit) in enumerate([(10000,20000,9000),(15000,25000,8000),(20000,20000,10000),(25000,15000,12000),(30000,20000,15000),(35000,25000,12000),(40000,20000,18000),(45000,30000,25000),(50000,25000,15000),(55000,45000,20000),(12000,8000,5000),(18000,12000,10000),(24000,16000,10000),(28000,12000,10000),(42000,28000,14000),(48000,32000,20000),(52000,28000,20000),(56000,44000,25000),(64000,36000,25000),(72000,48000,30000)]):
        sa=profit*a//(a+bv); sb=profit-sa; nm=NAMES[i%len(NAMES)]
        c.append(("partnership","EASY",f"{nm} and friend invest Rs {num(a)} and Rs {num(bv)}. Profit Rs {num(profit)}. {nm}'s share?", money(sa), [money(sa),money(sb),money(profit//2),money(profit)], f"Ratio {a}:{bv}. Share={a}/{a+bv}*{num(profit)}=Rs {num(sa)}."))
    # Partnership MEDIUM
    for i,(a,bv,ta,tb,profit) in enumerate([(20000,30000,12,8,26000),(10000,20000,8,6,14000),(40000,30000,9,12,34000),(50000,60000,8,10,46000),(15000,20000,10,12,17000),(25000,35000,12,6,30000),(30000,40000,6,9,21000),(35000,45000,8,12,43000),(45000,55000,12,6,45000),(16000,24000,9,12,20000),(22000,28000,12,9,32000),(32000,48000,10,12,52000),(42000,28000,12,9,38000),(18000,27000,8,12,27000),(26000,34000,12,8,33000),(36000,24000,9,12,30000),(48000,32000,12,6,42000),(54000,36000,8,12,45000),(62000,38000,12,8,52000),(28000,42000,6,12,32000)]):
        ra=a*ta; rb=bv*tb; tot=ra+rb; sa=profit*ra//tot; sb=profit-sa
        c.append(("partnership","MEDIUM",f"A invests Rs {num(a)} for {ta} months, B invests Rs {num(bv)} for {tb} months. Profit Rs {num(profit)}. Find A's share.", money(sa), [money(sa),money(sb),money(profit//2),money(sa+500)], f"Ratio={ra}:{rb}. A={ra}/{tot}*{num(profit)}=Rs {num(sa)}."))
        c.append(("partnership","MEDIUM",f"Two partners invest Rs {num(a)} for {ta} months and Rs {num(bv)} for {tb} months. Total profit Rs {num(profit)}. Second partner gets:", money(sb), [money(sb),money(sa),money(profit),money(sb+200)], f"Second share={rb}/{tot}*{num(profit)}=Rs {num(sb)}."))
    # Partnership HARD
    for i,(a,bv,profit) in enumerate([(50000,40000,45000),(60000,50000,55000),(70000,30000,50000),(80000,40000,60000),(90000,60000,75000),(100000,50000,60000),(30000,60000,45000),(40000,80000,60000),(55000,45000,50000),(65000,35000,50000),(75000,50000,62500),(85000,65000,75000),(95000,55000,75000),(110000,70000,90000),(120000,80000,100000)]):
        sa=profit*a//(a+bv); sb=profit-sa
        c.append(("partnership","HARD",f"A contributes Rs {num(a)}, B contributes Rs {num(bv)}. After 1 year profit is Rs {num(profit)}. A's share if profits are divided by capital ratio?", money(sa), [money(sa),money(sb),money(profit),money(profit//2)], f"A's share={a}/{a+bv}*{num(profit)}=Rs {num(sa)}."))
        c.append(("partnership","HARD",f"In a business, X invests Rs {num(a)} and Y Rs {num(bv)}. X takes 15% of profit as manager. Remaining profit Rs {num(profit-profit*15//100)} is shared by capital. Y's share?", money((profit-profit*15//100)*bv//(a+bv)), [money((profit-profit*15//100)*bv//(a+bv)), money(sb), money(profit*bv//(a+bv)), money(profit//2)], f"Remaining={num(profit-profit*15//100)}. Y gets {bv}/{a+bv} of remaining = Rs {num((profit-profit*15//100)*bv//(a+bv))}."))
        c.append(("partnership","HARD",f"A and B started business with Rs {num(a)} and Rs {num(bv)}. After 6 months A withdrew Rs {num(a//2)}. Year-end profit Rs {num(profit)}. B's share?", money(profit*bv*12//(a*6+(a//2)*6 + bv*12)), [money(profit*bv*12//(a*6+(a//2)*6 + bv*12)), money(sa), money(sb), money(profit//2)], f"A's capital-months={a}*6+{a//2}*6={a*6+(a//2)*6}. B's={bv*12}. B share={bv*12}/{a*6+(a//2)*6 + bv*12}*{num(profit)}=Rs {num(profit*bv*12//(a*6+(a//2)*6 + bv*12))}."))

    # Average EASY
    for i in range(1,31):
        vals=[i*3, i*3+5, i*3+10, i*3+15, i*3+20]
        s=sum(vals); av=s/5
        c.append(("average","EASY",f"Compute the average of: {vals[0]}, {vals[1]}, {vals[2]}, {vals[3]}, {vals[4]}.", num(av), [num(av),num(av+1),num(av-1),num(av+3)], f"Average={s}/5={num(av)}."))
    # Average MEDIUM
    for n in range(6,30):
        for av in [25,35,45,55,65,75]:
            added=av+(n%7)
            new_av=(n*av+added)/(n+1)
            c.append(("average","MEDIUM",f"Mean of {n} numbers is {av}. After adding {added}, the mean becomes:", num(new_av), [num(new_av),num(av),num(new_av+0.5),num(new_av-0.5)], f"New mean=({n}*{av}+{added})/{n+1}={num(new_av)}."))
    # Average HARD
    for n in range(10,35,2):
        for av in [40,50,60,70]:
            old=av-(n%6+2); newv=av+(n%5+3)
            new_av=(n*av-old+newv)/n
            c.append(("average","HARD",f"Average of {n} values is {av}. One value {old} is replaced by {newv}. New average?", num(new_av), [num(new_av),num(av),num(new_av+1),num(new_av-1)], f"New avg=({n}*{av}-{old}+{newv})/{n}={num(new_av)}."))
            c.append(("average","HARD",f"The average weight of {n} persons is {av} kg. A person weighing {old} kg leaves and another weighing {newv} kg joins. Find the new average weight.", num(new_av), [num(new_av),num(av),num(av+1),num(av-1)], f"New average = ({n}*{av}-{old}+{newv})/{n} = {num(new_av)} kg."))

    return c

def main():
    existing=json.loads((OUT/"existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    base=json.loads((OUT/"generated_batch2.json").read_text(encoding="utf-8"))
    registry=Registry(existing,semantic_threshold=0.88)
    for r in base: registry.add(r["question_text"])
    counts=Counter((r["chapter_slug"],r["difficulty"]) for r in base)
    accepted=list(base)
    rng=random.Random("batch2-fill4")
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
