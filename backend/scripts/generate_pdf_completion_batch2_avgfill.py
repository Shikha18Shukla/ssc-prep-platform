"""Average-only final fill."""
from __future__ import annotations
import json, random, sys
from collections import Counter
from pathlib import Path
from fractions import Fraction
SCRIPTS=Path(__file__).resolve().parent; sys.path.insert(0,str(SCRIPTS))
from arithmetic_completion_validate import Registry, validate_question  # noqa: E402
BASE=SCRIPTS.parent; OUT=BASE/"data"/"pdf_completion"
CHAPTERS=["simple-interest","compound-interest","ratio-and-proportion","partnership","average"]; DIFFS=["EASY","MEDIUM","HARD"]
SRC="Original: Batch 2 PDF-completion pattern (Average) with independently recomputed answer."
CITIES=["Pune","Jaipur","Indore","Surat","Nagpur","Bhopal","Lucknow","Kanpur","Patna","Vadodara","Ghaziabad","Ludhiana","Agra","Nashik","Faridabad","Meerut","Rajkot","Kalyan","Vasai","Varanasi","Srinagar","Aurangabad","Dhanbad","Amritsar","Ranchi","Coimbatore","Jabalpur","Gwalior","Kolhapur","Saharanpur","Gorakhpur","Bareilly","Aligarh","Moradabad","Firozabad"]
MONTHS=["January","February","March","April","May","June","July","August","September","October","November","December"]
ITEMS=["rice","wheat","sugar","tea leaves","coffee beans","lentils","flour","milk powder","spices","oil tins","notebooks","pens","umbrellas","electric bulbs","ceramic plates","steel bowls","cotton cloth","wool yarn","toy cars","picture books"]
def num(v):
    if isinstance(v,Fraction):
        return num(v.numerator//v.denominator) if v.denominator==1 else f"{float(v):,.2f}".rstrip("0").rstrip(".")
    if abs(v-round(v))<1e-9: return f"{int(round(v)):,}"
    return f"{v:,.2f}".rstrip("0").rstrip(".")
def mr(diff,text,ans,distr,expl,rng):
    opts=[]
    for o in [ans]+list(distr):
        if o not in opts: opts.append(o)
    j=1
    while len(opts)<4:
        try:
            cand=num(float(str(ans).replace(",","").split()[0])+j)
            if "Rs " in str(ans): cand="Rs "+cand
            if "km/h" in str(ans): cand=cand+" km/h"
        except Exception:
            cand=str(ans)+f" v{j}"
        if cand not in opts: opts.append(cand)
        j+=1
    opts=opts[:4]; rng.shuffle(opts)
    return {"subject_slug":"maths","subcategory_slug":"arithmetic-maths","chapter_slug":"average","question_text":text,"options":{k:v for k,v in zip("ABCD",opts)},"correct_option":"ABCD"[opts.index(ans)],"explanation":expl,"difficulty":diff,"is_pyq":False,"source":SRC}

def candidates():
    out=[]; idx=0
    # MEDIUM
    for n in range(4,25):
        for base in range(12,60,4):
            for kind in range(6):
                idx+=1; city=CITIES[idx%len(CITIES)]; mon=MONTHS[idx%len(MONTHS)]; item=ITEMS[idx%len(ITEMS)]
                if kind==0:
                    vals=[base+2*i for i in range(n)]; s=sum(vals); av=Fraction(s,n)
                    out.append(("MEDIUM",f"Daily high temperatures in {city} during the first {n} days of {mon} were "+", ".join(map(str,vals))+f" degrees Celsius. The mean temperature is:", num(av), [num(av+1),num(av-1),num(vals[n//2])], f"Sum={s}; mean={s}/{n}={num(av)} degrees."))
                elif kind==1:
                    q1=idx%9+3; q2=idx%7+4; p1=base*2; p2=base*3+1; tot=q1*p1+q2*p2; qty=q1+q2; av=Fraction(tot,qty)
                    out.append(("MEDIUM",f"A {city} grocer buys {q1} units of {item} at Rs {p1} each and {q2} units at Rs {p2} each. Average cost per unit is:", "Rs "+num(av), ["Rs "+num(av+1),"Rs "+num(av-1),"Rs "+num(p1)], f"Total cost=Rs {tot}; quantity={qty}; average=Rs {num(av)}."))
                elif kind==2:
                    if n%2==0:
                        av=Fraction(n*(n+1)//2, n)  # avg 1..n actually (n+1)/2 correct below
                        av=Fraction(n+1,2)
                        out.append(("MEDIUM",f"During {mon} in {city}, a counting drill lists the integers 1 through {n}. Their mean value is:", num(av), [num(av+1),num(av-1),num(n)], f"Mean of 1 to {n} = ({n}+1)/2 = {num(av)}."))
                elif kind==3:
                    av=Fraction((n*(n+1)//2), n); av=Fraction(n+1,2)
                    # squares
                    s=sum(i*i for i in range(1,n+1)); av=Fraction(s,n)
                    out.append(("MEDIUM",f"A {city} puzzle uses squares 1,4,9,16 and so on up to {n*n}. The average of these {n} squares is:", num(av), [num(av+1),num(av-1),num(n)], f"Sum of squares={s}; average={s}/{n}={num(av)}."))
                elif kind==4:
                    # sections totals framed libraries/books
                    n2=idx%10+5; av1=base; av2=base+8; tot=n*av1+n2*av2; comb=Fraction(tot,n+n2)
                    out.append(("MEDIUM",f"In {city}, the north library shelf has {n} rows averaging {av1} books per row and the south shelf has {n2} rows averaging {av2} books per row. Overall books per row average:", num(comb), [num(av1),num(av2),num(comb+1)], f"Combined = ({n*av1}+{n2*av2})/{n+n2} = {num(comb)}."))
                else:
                    # remove smallest from AP list
                    vals=[base+3*i for i in range(n+1)]; rem=vals[1:]; av=Fraction(sum(rem),n)
                    out.append(("MEDIUM",f"Scores recorded in {city} for {mon} are "+", ".join(map(str,vals))+". Excluding the smallest score, the mean of the rest is:", num(av), [num(Fraction(sum(vals),n+1)),num(av+1),num(av-1)], f"Remaining sum={sum(rem)}; count={n}; mean={num(av)}."))
    # HARD
    for s1 in range(20,91,10):
        for s2 in range(20,91,10):
            if s1==s2 or s1==0 or s2==0: continue
            for kind in range(6):
                idx+=1; city=CITIES[idx%len(CITIES)]; mon=MONTHS[idx%len(MONTHS)]; item=ITEMS[idx%len(ITEMS)]
                if kind==0:
                    # harmonic mean equal distance speeds s1,s2
                    av=Fraction(2*s1*s2,s1+s2)
                    out.append(("HARD",f"A courier travels equal distances between {city} depots at {s1} km/h outbound and {s2} km/h returning. Average speed for the round trip is:", num(av)+" km/h", [num(Fraction(s1+s2,2))+" km/h",num(av+1)+" km/h",num(av-1)+" km/h"], f"Equal distances: harmonic mean = 2*{s1}*{s2}/({s1}+{s2}) = {num(av)} km/h."))
                elif kind==1:
                    q1=idx%12+5; q2=idx%9+6; p1=s1; p2=s2; tot=q1*p1+q2*p2; av=Fraction(tot,q1+q2)
                    out.append(("HARD",f"A {city} trader mixes {q1} kg of {item} costing Rs {p1} per kg with {q2} kg costing Rs {p2} per kg. Mean cost per kg of mixture is:", "Rs "+num(av), ["Rs "+num(av+1),"Rs "+num(av-1),"Rs "+num(Fraction(p1+p2,2))], f"Total=Rs {tot}; quantity={q1+q2}; mean=Rs {num(av)}."))
                elif kind==2:
                    # unknown second group size: choose n1,n2,av1,av2, combined integer construct by choosing totals divisible
                    n1=s1//10+3; n2=s2//10+4; a1=idx%30+40; a2=a1+6; tot=n1*a1+n2*a2
                    if tot%(n1+n2)!=0: continue
                    comb=tot//(n1+n2)
                    out.append(("HARD",f"A {city} academy has a first batch of {n1} trainees averaging {a1} marks and a second batch averaging {a2} marks. All trainees together average {comb} marks. How many trainees are in the second batch?", str(n2), [str(n2+1),str(n2-1),str(n1)], f"Let second batch be x. ({n1}*{a1}+{a2}x)/({n1}+x)={comb} => x={n2}."))
                elif kind==3:
                    # consecutive integers: middle term m, n odd, average=m
                    m=s1+idx%20; n=idx%11+5
                    if n%2==0: n+=1
                    vals=list(range(m-(n//2), m+(n//2)+1)); av=Fraction(sum(vals),n)
                    out.append(("HARD",f"A sequence of {n} consecutive integers in a {city} register is centred on {m}. The mean of the sequence is:", num(av), [num(vals[0]),num(vals[-1]),num(av+1)], f"For consecutive integers centred on {m}, the mean is the middle term {m}."))
                elif kind==4:
                    # RMS-ish mean of squares first n with context, n=s1//10+...
                    n=s1//10+4; ss=sum(i*i for i in range(1,n+1)); av=Fraction(ss,n)
                    out.append(("HARD",f"In {city}, engineers record squared deviations 1,4,9,... up to {n*n} for a {mon} trial. Mean of these squared deviations is:", num(av), [num(av+1),num(av-1),num(n)], f"Sum={ss}; mean={ss}/{n}={num(av)}."))
                else:
                    # two wrong entries correction
                    n=s1//10+10; av=(idx%25)+45; tot=n*av; w1=av-9; w2=av+11; c1=w1+17; c2=w2-14; newv=Fraction(tot-w1-w2+c1+c2,n)
                    out.append(("HARD",f"A {city} spreadsheet shows mean {av} for {n} {item} prices, but {w1} and {w2} should be {c1} and {c2}. Corrected mean price is:", num(newv), [num(av),num(newv+1),num(newv-1)], f"Corrected total={tot}-{w1}-{w2}+{c1}+{c2}; mean={num(newv)}."))
    return out

def main():
    existing=json.loads((OUT/"existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    base=json.loads((OUT/"generated_batch2.json").read_text(encoding="utf-8"))
    part2=json.loads((OUT/"generated_batch2_part2.json").read_text(encoding="utf-8"))
    registry=Registry(existing,semantic_threshold=0.93)
    for r in base+part2: registry.add(r["question_text"])
    counts=Counter((r["chapter_slug"],r["difficulty"]) for r in base+part2)
    accepted=list(part2); rng=random.Random("avg-final")
    cands=candidates(); rng.shuffle(cands); rej=Counter()
    for diff,text,ans,distr,expl in cands:
        if counts[("average",diff)]>=70: continue
        r=mr(diff,text,ans,distr,expl,rng)
        issues=validate_question("average",diff,r["question_text"],r["options"][r["correct_option"]],[r["options"][k] for k in "ABCD"],r["explanation"],registry)
        if issues:
            for iss in issues: rej[iss.code]+=1
            continue
        registry.add(r["question_text"]); accepted.append(r); counts[("average",diff)]+=1
    accepted.sort(key=lambda r:(CHAPTERS.index(r["chapter_slug"]),DIFFS.index(r["difficulty"]),r["question_text"]))
    (OUT/"generated_batch2_part2.json").write_text(json.dumps(accepted,ensure_ascii=False,indent=2),encoding="utf-8")
    print("part2 total",len(accepted))
    for ch in CHAPTERS:
        for d in DIFFS: print(ch,d,counts[(ch,d)])
    print("rejections",dict(rej.most_common()))

if __name__=='__main__': main()
