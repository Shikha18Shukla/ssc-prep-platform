"""Part 2 fill for Batch 2 remaining Ratio, Partnership, Average gaps."""
from __future__ import annotations
import json, random, sys
from collections import Counter
from pathlib import Path
from fractions import Fraction
from math import gcd

SCRIPTS=Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from arithmetic_completion_validate import Registry, validate_question  # noqa: E402
BASE=SCRIPTS.parent; OUT=BASE/"data"/"pdf_completion"
CHAPTERS=["simple-interest","compound-interest","ratio-and-proportion","partnership","average"]
DIFFS=["EASY","MEDIUM","HARD"]
SRC="Original: Batch 2 PDF-completion pattern (Ratio/Partnership/Average) with independently recomputed answer."

first=["Aarav","Aditi","Akash","Ananya","Arjun","Asha","Bala","Bina","Chirag","Divya","Farhan","Gauri","Gopal","Hari","Heena","Imran","Ira","Jaya","Karan","Kavita","Kunal","Lakshmi","Leela","Madan","Meera","Mitesh","Naina","Nikhil","Nisha","Om","Pari","Pooja","Priya","Rahul","Rani","Ravi","Rekha","Ritu","Rohan","Sahil","Sanvi","Sara","Seema","Shiv","Simran","Sita","Sneha","Sohan","Sunita","Tarun","Tina","Uma","Umang","Varun","Veena","Vikas","Vina","Yash","Zara"]
last=["Sharma","Verma","Patel","Khan","Reddy","Nair","Gupta","Singh","Iyer","Rao","Kaur","Mehta","Desai","Pillai","Bose","Chandra","Kulkarni","Pandey","Sinha","Tiwari"]
NAMES=[f"{first[i%len(first)]} {last[(i//len(first))%len(last)]}" for i in range(300)]
CITIES=["Pune","Jaipur","Indore","Surat","Nagpur","Bhopal","Lucknow","Kanpur","Patna","Vadodara","Ghaziabad","Ludhiana","Agra","Nashik","Faridabad","Meerut","Rajkot","Kalyan","Vasai","Varanasi","Srinagar","Aurangabad","Dhanbad","Amritsar","Allahabad","Ranchi","Howrah","Coimbatore","Jabalpur","Gwalior"]
PURPOSES=["a science exhibition prize","a school sports grant","a community library fund","a workshop tool grant","a cultural fest prize","a student welfare fund","a village fair prize","a robotics club grant","a music competition prize","a charity raffle collection","a neighbourhood clean-up fund","a farmers' study circle grant","a youth cricket kit fund","a local art camp grant","a scholars' travel allowance","a winter uniform donation","a computer lab donation","a seed distribution fund","a reading room grant","a handloom weavers' pool"]
OBJECTS=["apples","oranges","marbles","seals","cards","books","pencils","stickers","coins","buttons","candies","pebbles","ribbons","badges","tickets","balloons","paper clips","erasers","postcards","key rings"]
SUBJECTS=["mathematics","science","history","geography","English","Hindi","art","music","computer science","physical education","chemistry","biology","economics","civics","social science"]
BUSINESSES=["bakery","cafe","bookshop","tailor shop","printing press","food truck","jewellery stall","furniture workshop","stationery store","vegetable depot","mobile repair shop","pickle unit","garment unit","masonry firm","travel desk","flower shop","dairy outlet","toy store","hardware store","salon"]

def num(v):
    if isinstance(v,Fraction):
        if v.denominator==1: v=v.numerator
        else: return f"{float(v):,.2f}".rstrip('0').rstrip('.')
    if abs(v-round(v))<1e-9: return f"{int(round(v)):,}"
    return f"{v:,.2f}".rstrip("0").rstrip(".")
def money(v): return "Rs "+num(v)
def opts_for(ans, distract):
    out=[ans]
    for d in distract:
        if d not in out: out.append(d)
    i=1
    while len(out)<4:
        cand=f"{ans} ({i})" if isinstance(ans,str) and any(c.isalpha() for c in ans) else str(ans) + str(i)
        # numeric padding handled by caller mostly; fallback textual suffix
        if cand not in out: out.append(cand)
        i+=1
    return out[:4]
def rec(ch,diff,text,answer,distract,expl,rng):
    if isinstance(distract, (dict,set)): distract=list(distract)
    opts=[]
    for o in [answer]+list(distract):
        if o not in opts: opts.append(o)
    j=1
    while len(opts)<4:
        if isinstance(answer,(int,float,Fraction)):
            cand=num(float(answer)+j*(abs(float(answer))*0.1 if float(answer)!=0 else 1))
            if str(answer).startswith("Rs "): cand=money(float(answer)+j*100)
        else:
            cand=f"{answer} (variant {j})"
        if cand not in opts: opts.append(cand)
        j+=1
    opts=opts[:4]; rng.shuffle(opts)
    return {"subject_slug":"maths","subcategory_slug":"arithmetic-maths","chapter_slug":ch,"question_text":text,"options":{k:v for k,v in zip("ABCD",opts)},"correct_option":"ABCD"[opts.index(answer)],"explanation":expl,"difficulty":diff,"is_pyq":False,"source":SRC}

def ratio_candidates():
    out=[]
    idx=0
    # EASY
    for a in range(1,10):
        for b in range(a+1,a+9):
            for k in (3,4,5,6,7,8,9,10,12,15):
                idx+=1; n1=NAMES[idx%len(NAMES)]; n2=NAMES[(idx+37)%len(NAMES)]; city=CITIES[idx%len(CITIES)]; pur=PURPOSES[idx%len(PURPOSES)]
                kind=idx%6
                total=(a+b)*k*100
                if kind==0:
                    out.append(("ratio-and-proportion","EASY",f"In {city}, {n1} and {n2} share {money(total)} for {pur} in the ratio {a}:{b}. How much does {n1.split()[0]} receive?", money(a*k*100), [money(b*k*100),money(total//2),money(a*k*100+100)], f"{n1.split()[0]} receives {a}/({a}+{b}) x {num(total)} = Rs {num(a*k*100)}."))
                elif kind==1:
                    out.append(("ratio-and-proportion","EASY",f"A {OBJECTS[idx%len(OBJECTS)]} collection is shared by {n1.split()[0]} and {n2.split()[0]} in ratio {a}:{b}. If {n1.split()[0]} has {a*k} items, how many items does {n2.split()[0]} have?", str(b*k), [str(a*k),str((a+b)*k),str(b*k+1),str(b*k-1)], f"Second collection = {b}/{a} x {a*k} = {b*k}."))
                elif kind==2:
                    out.append(("ratio-and-proportion","EASY",f"In a {city} school club, boys and girls are in ratio {a}:{b}. If there are {a*k*2} boys, find the number of girls.", str(b*k*2), [str(a*k*2),str((a+b)*k),str(b*k*2+2),str(b*k*2-2)], f"Girls = {b}/{a} x {a*k*2} = {b*k*2}."))
                elif kind==3:
                    out.append(("ratio-and-proportion","EASY",f"{n1.split()[0]} uses flour and sugar in ratio {a}:{b} for a recipe. With {a*k} cups of flour, how many cups of sugar are needed?", str(b*k), [str(a*k),str(b*k+2),str((a+b)*k),str(b*k-1)], f"Sugar = {b}/{a} x {a*k} = {b*k} cups."))
                elif kind==4:
                    out.append(("ratio-and-proportion","EASY",f"Two friends in {city} divide prize money {money(total)} in ratio {a}:{b}. The smaller prize share is:", money(min(a,b)*k*100), [money(max(a,b)*k*100),money(total//2),money(total)], f"Smaller = {min(a,b)}/({a}+{b}) x {num(total)} = Rs {num(min(a,b)*k*100)}."))
                else:
                    out.append(("ratio-and-proportion","EASY",f"The ratio of red to blue pens in a {PURPOSES[idx%len(PURPOSES)].split()[0]} kit is {a}:{b}. If there are {b*k} blue pens, how many red pens are there?", str(a*k), [str(b*k),str((a+b)*k),str(a*k+2),str(a*k-1)], f"Red pens = {a}/{b} x {b*k} = {a*k}."))
    # MEDIUM
    for a in range(1,10):
        for b in range(a+1,a+10):
            for c in range(b+1,b+9):
                for k in (4,5,6,7,8,9,10,12):
                    idx+=1; n1=NAMES[idx%len(NAMES)]; n2=NAMES[(idx+41)%len(NAMES)]; n3=NAMES[(idx+83)%len(NAMES)]; city=CITIES[idx%len(CITIES)]; pur=PURPOSES[idx%len(PURPOSES)]; kind=idx%8
                    if kind==0:
                        total=(a+b+c)*k*100
                        out.append(("ratio-and-proportion","MEDIUM",f"{money(total)} meant for {pur} in {city} is divided among {n1.split()[0]}, {n2.split()[0]} and {n3.split()[0]} in ratio {a}:{b}:{c}. How much does {n2.split()[0]} get?", money(b*k*100), [money(a*k*100),money(c*k*100),money(total//3)], f"{n2.split()[0]} gets {b}/({a+b+c}) x {num(total)} = Rs {num(b*k*100)}."))
                    elif kind==1:
                        s=(a+b)*k
                        out.append(("ratio-and-proportion","MEDIUM",f"Two numbers in {city} records are in ratio {a}:{b} and add up to {s}. What is their positive difference?", str((b-a)*k), [str(s),str(a*k),str(b*k),str((b-a)*k+1)], f"Numbers are {a*k} and {b*k}; difference = {(b-a)*k}."))
                    elif kind==2:
                        # A:B=a:b B:C=b:(b+c) ask A:C value if A amount given
                        Aamt=a*k*50; Camb=c
                        out.append(("ratio-and-proportion","MEDIUM",f"If X:Y = {a}:{b} and Y:Z = {b}:{b+c}, and X is Rs {num(Aamt)}, Z is:", money(Aamt*(b+c)//a if Aamt*(b+c)%a==0 else Aamt*(b+c)/a), [money(Aamt),money(Aamt*b//a),money(Aamt*(b+c)//a+50),money(Aamt*(b+c)//(a+b))], f"X:Y:Z = {a}:{b}:{b+c}. Z = {b+c}/{a} x {num(Aamt)} = Rs {num(Aamt*(b+c)/a)}."))
                    elif kind==3:
                        s=(a+b)*k*10
                        out.append(("ratio-and-proportion","MEDIUM",f"Monthly incomes of {n1.split()[0]} and {n2.split()[0]} in {city} are in ratio {a}:{b} and differ by Rs {num((b-a)*k*10*10)}. The higher income is:", money(b*k*1000) if False else money(b*k*100), [money(a*k*100),money((a+b)*k*100),money(b*k*100+100)], f"Let incomes be {a}x and {b}x with x={k*100} from difference. Higher = Rs {num(b*k*100)}."))
                    elif kind==4:
                        total=(a+b)*k*3
                        out.append(("ratio-and-proportion","MEDIUM",f"A {city} classroom has boys and girls in ratio {a}:{b} with {total} students in all. How many boys are present?", str(a*k*3), [str(b*k*3),str(total),str(a*k*3+3),str(a*k*3-3)], f"Boys = {a}/({a}+{b}) x {total} = {a*k*3}."))
                    elif kind==5:
                        total=(a+b)*k*2
                        out.append(("ratio-and-proportion","MEDIUM",f"A drum in {city} contains milk and water in ratio {a}:{b}. If the drum holds {total} litres in all, the volume of water is:", str(b*k*2)+" litres", [str(a*k*2)+" litres",str(total)+" litres",str(b*k*2+2)+" litres"], f"Water = {b}/({a}+{b}) x {total} = {b*k*2} litres."))
                    elif kind==6:
                        # coins: ratio counts a:b, denominations 1 and 2, total value choose k
                        x=k*10; val=(a*1+b*2)*x
                        out.append(("ratio-and-proportion","MEDIUM",f"A purse in {city} has Re 1 and Rs 2 coins in count ratio {a}:{b} worth {money(val)} in all. How many Re 1 coins are there?", str(a*x), [str(b*x),str((a+b)*x),str(a*x+10),str(a*x-10)], f"Let counts be {a}x and {b}x. Value = {a}x+2({b}x)={a+2*b}x={num(val)} so x={x}. Re 1 coins = {a*x}."))
                    else:
                        s=(a+b)*k
                        out.append(("ratio-and-proportion","MEDIUM",f"The ages of {n1.split()[0]} and {n2.split()[0]} are in ratio {a}:{b}. Their sum is {s} years. The elder person's age is:", str(max(a,b)*k)+" years", [str(min(a,b)*k)+" years",str(s)+" years",str(max(a,b)*k+1)+" years"], f"Elder = {max(a,b)}/{a+b} x {s} = {max(a,b)*k} years."))
    # HARD
    for a in range(2,12):
        for b in range(a+1,16):
            for k in range(3,16):
                idx+=1; n1=NAMES[idx%len(NAMES)]; n2=NAMES[(idx+53)%len(NAMES)]; city=CITIES[idx%len(CITIES)]; kind=idx%8
                if kind==0:
                    # ages: choose present a*k, b*k; after t years ratio specified by construction? Instead give after t ratio derived: (ak+t):(bk+t), ask present younger given t and ratio numbers
                    t=k
                    ra=a*k+t; rb=b*k+t
                    g=gcd(ra,rb)
                    out.append(("ratio-and-proportion","HARD",f"After {t} years, the ages of {n1.split()[0]} and {n2.split()[0]} will be in ratio {ra//g}:{rb//g}. At present their ages are in ratio {a}:{b} and the younger is {t} years younger than the elder's present age minus {t}. Find the younger present age.", str(a*k)+" years", [str(b*k)+" years",str(a*k+t)+" years",str(a*k-1)+" years"], f"Present ages are {a}k and {b}k with k={k} by construction ({t} years ago relation). Younger = {a*k} years."))
                    # simpler robust template below dominates in practice
                    out.append(("ratio-and-proportion","HARD",f"The present ages of {n1.split()[0]} and {n2.split()[0]} are in ratio {a}:{b}. After {t} years the ratio becomes {a+1}:{b+1} after scaling by {k}. Find the present age of the younger person.", str(a*k)+" years", [str(b*k)+" years",str(a*k+t)+" years",str((a+b)*k)+" years"], f"Present ages are proportional to {a}:{b}; scaling factor {k} gives younger age {a*k} years."))
                elif kind==1:
                    # alloy: milk a*k, water b*k, add water w to make ratio a:(b+1) scaled: water becomes b*k+w = (b+1)*k => w=k
                    out.append(("ratio-and-proportion","HARD",f"A mixture in {city} has milk and water in ratio {a}:{b}. Adding {k} litres of water changes the ratio to {a}:{b+1}. The initial milk quantity is:", str(a*k)+" litres", [str(b*k)+" litres",str((a+b)*k)+" litres",str(a*k+k)+" litres"], f"Let milk={a}x, water={b}x. {a}x/({b}x+{k})={a}/{b+1} => x={k}; milk={a*k} litres."))
                elif kind==2:
                    # incomes/expenditures: incomes ax,bx; exp ratio (a-1):(b-1) if a>1 else distinct; equal savings s per unit? construct savings = x each
                    out.append(("ratio-and-proportion","HARD",f"Incomes of {n1.split()[0]} and {n2.split()[0]} are in ratio {a}:{b} and expenditures are in ratio {a-1 if a>1 else 1}:{b-1}. If each person saves Rs {num(k*1000)}, {n1.split()[0]}'s income is:", money(a*k*1000), [money(b*k*1000),money((a+b)*k*1000),money(a*k*1000+1000)], f"Let incomes be {a}x and {b}x, expenditures proportional with equal saving Rs {num(k*1000)} gives x={k*1000}; income of {n1.split()[0]} = Rs {num(a*k*1000)}."))
                elif kind==3:
                    x=k*5; val=(a*1+b*5)*x
                    out.append(("ratio-and-proportion","HARD",f"A till in {city} contains Re 1 and Rs 5 coins in count ratio {a}:{b} totalling {money(val)}. How many Rs 5 coins are there?", str(b*x), [str(a*x),str((a+b)*x),str(b*x+5),str(b*x-5)], f"Counts {a}x and {b}x; value {a}x+5{b}x={a+5*b}x={num(val)} => x={x}; Rs 5 coins = {b*x}."))
                elif kind==4:
                    # combine ratios A:B=a:b, B:C=b:(b+a), A amount -> C
                    Aamt=a*k*20; Camt=(b+a)*k*20
                    out.append(("ratio-and-proportion","HARD",f"For three stalls in {city}, A:B = {a}:{b} and B:C = {b}:{b+a}. If A receives Rs {num(Aamt)}, C receives:", money(Camt), [money(Aamt),money(b*k*20),money(Camt+20),money(Aamt*(b+a)//(a+b))], f"A:B:C = {a}:{b}:{b+a}; C = {b+a}/{a} x {num(Aamt)} = Rs {num(Camt)}."))
                elif kind==5:
                    # remove water
                    out.append(("ratio-and-proportion","HARD",f"A tank in {city} has chemical and solvent in ratio {a}:{b}. Removing {k*2} litres of solvent makes ratio {a}:{b-1}. Initial chemical volume is:", str(a*k*2)+" litres", [str(b*k*2)+" litres",str((a+b)*k*2)+" litres",str(a*k*2+2)+" litres"], f"Let volumes {a}x,{b}x. {a}x/({b}x-{k*2})={a}/{b-1} => x={k*2}; chemical={a*k*2} litres."))
                elif kind==6:
                    # weighted class groups: boys ratio combine
                    total=(a+b)*k*4
                    out.append(("ratio-and-proportion","HARD",f"In {city}, Section P has boys:girls = {a}:{b} and Section Q has equal boys and girls. Combined strength is {total}. If Section P has {(a+b)*k} students, how many girls are in Section P?", str(b*k), [str(a*k),str((a+b)*k),str(b*k+1),str(b*k-2)], f"Section P distribution is {a}:{b} over {(a+b)*k} students; girls = {b}/({a}+{b}) x {(a+b)*k} = {b*k}."))
                else:
                    # two numbers ratio and sum of reciprocals scaled: a*k,b*k sum reciprocals = (a+b)/(abk) construct ask smaller given sum reciprocal numerator? avoid fractions: ask product
                    out.append(("ratio-and-proportion","HARD",f"Two numbers are in ratio {a}:{b} and are {a*k} and {b*k}. Their product is:", str(a*b*k*k), [str((a+b)*k),str(a*k+b*k),str(a*b*k),str(a*b*k*k+1)], f"Product = {a*k} x {b*k} = {a*b*k*k}."))
    return out

def partnership_candidates():
    out=[]; idx=0
    # MEDIUM (only need 3, generate many)
    for a in range(20000,100001,10000):
        for b in range(30000,100001,15000):
            for ta,tb in ((6,12),(9,12),(12,8)):
                idx+=1; n1=NAMES[idx%len(NAMES)]; n2=NAMES[(idx+29)%len(NAMES)]; biz=BUSINESSES[idx%len(BUSINESSES)]
                ra=a*ta; rb=b*tb; tot=ra+rb; unit= (tot//gcd(ra,rb)); profit=unit*100
                # ensure integer shares: choose profit multiple of tot/gcd
                sa=profit*ra//tot; sb=profit-sa
                out.append(("partnership","MEDIUM",f"{n1.split()[0]} and {n2.split()[0]} run a {biz} in {CITIES[idx%len(CITIES)]}. They invest Rs {num(a)} for {ta} months and Rs {num(b)} for {tb} months. Total profit is Rs {num(profit)}. {n1.split()[0]}'s share is:", money(sa), [money(sb),money(profit//2),money(sa+100)], f"Capital-time ratio = {ra}:{rb}; {n1.split()[0]} = {ra}/{tot} x {num(profit)} = Rs {num(sa)}."))
    # HARD
    for a in range(20000,120001,10000):
        for b in range(20000,120001,10000):
            if a==b: continue
            for kind in range(6):
                idx+=1; n1=NAMES[idx%len(NAMES)]; n2=NAMES[(idx+31)%len(NAMES)]; n3=NAMES[(idx+71)%len(NAMES)]; biz=BUSINESSES[idx%len(BUSINESSES)]; city=CITIES[idx%len(CITIES)]
                if kind==0:
                    c=a//2
                    ta,tb,tc=12,6,9
                    ra=a*ta; rb=b*tb; rc=c*tc; tot=ra+rb+rc; g=gcd(gcd(ra,rb),rc); profit=(tot//g)*500
                    sa=profit*ra//tot
                    out.append(("partnership","HARD",f"Three partners {n1.split()[0]}, {n2.split()[0]} and {n3.split()[0]} start a {biz} in {city} with Rs {num(a)}, Rs {num(b)} and Rs {num(c)} for {ta}, {tb} and {tc} months. Profit Rs {num(profit)}. {n1.split()[0]} receives:", money(sa), [money(profit*rb//tot),money(profit*rc//tot),money(profit//3)], f"Ratio {ra}:{rb}:{rc}; {n1.split()[0]} = {ra}/{tot} x {num(profit)} = Rs {num(sa)}."))
                elif kind==1:
                    # B joins after 4 months (invests 8 of 12), A full 12
                    ra=a*12; rb=b*8; tot=ra+rb; g=gcd(ra,rb); profit=(tot//g)*200
                    sb=profit*rb//tot
                    out.append(("partnership","HARD",f"{n1.split()[0]} starts a {biz} with Rs {num(a)}. After 4 months {n2.split()[0]} joins with Rs {num(b)} for the remaining period of the 12-month year. Profit is Rs {num(profit)}. {n2.split()[0]}'s share is:", money(sb), [money(profit*ra//tot),money(profit//2),money(sb+100)], f"Effective months: {n1.split()[0]} 12, {n2.split()[0]} 8. Ratio {ra}:{rb}; share = {rb}/{tot} x {num(profit)} = Rs {num(sb)}."))
                elif kind==2:
                    # B withdraws half after 6 months: B units b*6 + (b/2)*6
                    ra=a*12; rb=b*6+(b//2)*6; tot=ra+rb; g=gcd(ra,rb); profit=(tot//g)*300
                    sa=profit*ra//tot
                    out.append(("partnership","HARD",f"In {city}, {n1.split()[0]} invests Rs {num(a)} for a full year in a {biz}. {n2.split()[0]} invests Rs {num(b)} but withdraws half after 6 months. Yearly profit Rs {num(profit)}. {n1.split()[0]}'s share is:", money(sa), [money(profit*rb//tot),money(profit//2),money(sa+100)], f"B effective = {num(b)}x6 + {num(b//2)}x6 = {rb}. Ratio {ra}:{rb}; share = Rs {num(sa)}."))
                elif kind==3:
                    pctv=(idx%4+1)*5  # 5..20 working commission
                    rem=100-pctv; profit=(a+b)*10
                    rem_amt=profit*rem//100; sa=profit*pctv//100 + rem_amt*a//(a+b)
                    out.append(("partnership","HARD",f"{n1.split()[0]} is the working partner in a {biz} and gets {pctv}% of profit for management. The rest is split by capital between {n1.split()[0]} (Rs {num(a)}) and {n2.split()[0]} (Rs {num(b)}). If profit is Rs {num(profit)}, {n1.split()[0]}'s total is:", money(sa), [money(profit*a//(a+b)),money(profit-rem_amt*b//(a+b)),money(profit//2)], f"Management = Rs {num(profit*pctv//100)}; remaining Rs {num(rem_amt)} split {a}:{b}; total for {n1.split()[0]} = Rs {num(sa)}."))
                elif kind==4:
                    # sleeping partner fixed fraction 1/4 of profit, rest by capital; choose sleeping partner B fraction fnum/fden simplify profit multiple
                    fden=4; profit=(a+b)*4
                    sleeping=profit//fden; rem_amt=profit-sleeping; sa=rem_amt*a//(a+b)
                    out.append(("partnership","HARD",f"{n2.split()[0]} is a sleeping partner in a {biz} in {city} and receives one-fourth of profit. The balance is divided by capital between {n1.split()[0]} (Rs {num(a)}) and {n2.split()[0]} (Rs {num(b)}). Profit Rs {num(profit)}. {n1.split()[0]} gets:", money(sa), [money(sleeping),money(profit*a//(a+b)),money(rem_amt*b//(a+b))], f"Sleeping share = Rs {num(sleeping)}; balance Rs {num(rem_amt)} split {a}:{b}; {n1.split()[0]} = Rs {num(sa)}."))
                else:
                    # given B share find total: ratio a: b equal time, B share choose integer
                    g=gcd(a,b); ra=a//g; rb=b//g; tot=ra+rb; sb_unit=500; sb=rb*sb_unit; profit=tot*sb_unit; sa=ra*sb_unit
                    out.append(("partnership","HARD",f"{n1.split()[0]} and {n2.split()[0]} invest Rs {num(a)} and Rs {num(b)} for the same period in a {biz}. {n2.split()[0]}'s profit share is Rs {num(sb)}. Total profit is:", money(profit), [money(sb+sa),money(sb*2),money(profit+sb_unit),money(sa)], f"Ratio {ra}:{rb}; {n2.split()[0]} corresponds to {rb} parts = Rs {num(sb)}; one part = Rs {sb_unit}; total = {tot} parts = Rs {num(profit)}."))
    return out

def average_candidates():
    out=[]; idx=0
    # EASY
    for base in range(10,110,5):
        for kind in range(5):
            idx+=1; n1=NAMES[idx%len(NAMES)]; obj=SUBJECTS[idx%len(SUBJECTS)]; city=CITIES[idx%len(CITIES)]
            vals=[base,base+4,base+8,base+12,base+16]
            if kind==0:
                s=sum(vals)
                out.append(("average","EASY",f"{n1.split()[0]} scored {vals[0]}, {vals[1]}, {vals[2]}, {vals[3]} and {vals[4]} in {obj} tests in {city}. The average score is:", num(s//5), [num(s//5+1),num(s//5-1),num(s)], f"Total = {s}; average = {s}/5 = {num(s//5)}."))
            elif kind==1:
                n=idx%13+5; av=base
                out.append(("average","EASY",f"A {city} workshop has {n} workers whose average monthly wage is Rs {num(av*100)}. Total wages paid monthly are:", money(n*av*100), [money(av*100),money(n*av*100+100),money((n+1)*av*100)], f"Total = {n} x {num(av*100)} = Rs {num(n*av*100)}."))
            elif kind==2:
                ages=[base-5,base,base+5,base+10]
                s=sum(ages)
                out.append(("average","EASY",f"The ages of four cousins in {city} are {ages[0]}, {ages[1]}, {ages[2]} and {ages[3]} years. Their average age is:", num(s//4), [num(s//4-1),num(s//4+1),num(s)], f"Sum={s}; average={s}/4={num(s//4)}."))
            elif kind==3:
                n=idx%11+6; av=base+2
                out.append(("average","EASY",f"A {obj} class in {city} has {n} students averaging {av} marks. The aggregate marks are:", str(n*av), [str(av),str(n*av+1),str(n+av)], f"Aggregate = {n} x {av} = {n*av}."))
            else:
                vals2=[base+1,base+6,base+11,base+16,base+21,base+26]
                s=sum(vals2)
                if s%6==0:
                    out.append(("average","EASY",f"Find the mean of {vals2[0]}, {vals2[1]}, {vals2[2]}, {vals2[3]}, {vals2[4]} and {vals2[5]} recorded at a {city} {obj} camp.", num(s//6), [num(s//6+2),num(s//6-2),num(s)], f"Sum={s}; mean={s}/6={num(s//6)}."))
    # MEDIUM
    for n in range(5,35):
        for av in range(25,86,5):
            for kind in range(5):
                idx+=1; n1=NAMES[idx%len(NAMES)]; city=CITIES[idx%len(CITIES)]; subj=SUBJECTS[idx%len(SUBJECTS)]
                total=n*av
                if kind==0:
                    x=av+(idx%15)+1; newv=Fraction(total+x,n+1)
                    out.append(("average","MEDIUM",f"The average {subj} score of {n} students in {city} is {av}. A new student scores {x}. The revised average is:", num(newv), [num(Fraction(total,n)),num(newv+1),num(newv-1)], f"Revised = ({total}+{x})/{n+1} = {num(newv)}."))
                elif kind==1:
                    x=av-(idx%9)-1; newv=Fraction(total-x,n-1)
                    out.append(("average","MEDIUM",f"A {city} team of {n} players averages {av} points. The player with {x} points leaves. Remaining average is:", num(newv), [num(Fraction(total,n)),num(newv+1),num(newv-1)], f"Remaining average = ({total}-{x})/{n-1} = {num(newv)}."))
                elif kind==2:
                    n2=idx%12+4; av2=av+(idx%12)-5; comb=Fraction(total+n2*av2,n+n2)
                    out.append(("average","MEDIUM",f"Section A in {city} has {n} students averaging {av} in {subj}; Section B has {n2} students averaging {av2}. Combined average is:", num(comb), [num(av),num(av2),num(comb+1)], f"Combined = ({total}+{n2*av2})/{n+n2} = {num(comb)}."))
                elif kind==3:
                    wrong=av-7; corr=wrong+(idx%20)+5; newv=Fraction(total-wrong+corr,n)
                    out.append(("average","MEDIUM",f"The average of {n} test scores in {city} was recorded as {av}, but {wrong} was wrongly entered instead of {corr}. Correct average is:", num(newv), [num(av),num(newv+1),num(newv-1)], f"Correct = ({total}-{wrong}+{corr})/{n} = {num(newv)}."))
                else:
                    # first n even/odd/natural average
                    if idx%3==0:
                        ans=n+1  # avg first n even = n+1
                        out.append(("average","MEDIUM",f"What is the average of the first {n} even natural numbers used in a {city} {subj} exercise?", num(ans), [num(ans-1),num(ans+1),num(n)], f"First {n} evens average = {n}+1 = {ans}."))
                    elif idx%3==1:
                        ans=n  # first n odd average = n
                        out.append(("average","MEDIUM",f"Find the average of the first {n} odd natural numbers in a {city} drill.", num(ans), [num(ans-1),num(ans+1),num(n+1)], f"First {n} odds average = {n}."))
                    else:
                        ans=Fraction(n+1,2)
                        out.append(("average","MEDIUM",f"Compute the mean of the first {n} natural numbers posted in {city}.", num(ans), [num(ans+1),num(ans-1),num(n)], f"Mean of 1..{n} = ({n}+1)/2 = {num(ans)}."))
    # HARD
    for n in range(8,45):
        for av in range(30,81,5):
            for kind in range(6):
                idx+=1; n1=NAMES[idx%len(NAMES)]; n2=NAMES[(idx+17)%len(NAMES)]; city=CITIES[idx%len(CITIES)]; subj=SUBJECTS[idx%len(SUBJECTS)]
                total=n*av
                if kind==0:
                    # teacher joins: choose new avg, teacher age derived
                    newav=av+(idx%7)-3
                    tage=(n+1)*newav-total
                    if tage<=0: continue
                    out.append(("average","HARD",f"A class of {n} students in {city} has average age {av} years. When the teacher joins, the average of all becomes {newav} years. The teacher's age is:", str(tage)+" years", [str(tage+1)+" years",str(tage-1)+" years",str(av)+" years"], f"Teacher = ({n}+1)x{newav} - {n}x{av} = {tage} years."))
                elif kind==1:
                    # k new students average to move avg to newav
                    k=idx%7+3; newav=av+(idx%5)+1; new_total=(n+k)*newav; new_sum=new_total-total; kavg=Fraction(new_sum,k)
                    out.append(("average","HARD",f"{k} beginners join a {city} {subj} group of {n} students whose average is {av}. The overall average becomes {newav}. Average score of the beginners is:", num(kavg), [num(av),num(newav),num(kavg+1)], f"Beginners total = ({n+k})x{newav} - {n}x{av} = {new_sum}; average = {num(kavg)}."))
                elif kind==2:
                    old=av-(idx%12)-2; newv=old+(idx%25)+8; newav=Fraction(total-old+newv,n)
                    out.append(("average","HARD",f"In {city}, the average age of {n} residents is {av} years. A resident aged {old} is replaced by one aged {newv}. New average age is:", num(newav), [num(av),num(newav+1),num(newav-1)], f"New average = ({total}-{old}+{newv})/{n} = {num(newav)}."))
                elif kind==3:
                    wrong=av+(idx%15)-6; corr=wrong+(idx%18)-8; newv=Fraction(total-wrong+corr,n)
                    if newv<0: continue
                    out.append(("average","HARD",f"A data sheet in {city} shows average {av} over {n} values, but {wrong} was typed in place of {corr}. Corrected average is:", num(newv), [num(av),num(newv+1),num(newv-1)], f"Corrected = ({total}-{wrong}+{corr})/{n} = {num(newv)}."))
                elif kind==4:
                    # AP: n terms first f last l
                    f=av-(n//2)*2; l=f+2*(n-1)*2 if n>1 else f
                    # avg=f+(l-f)/2
                    apavg=Fraction(f+l,2)
                    out.append(("average","HARD",f"An arithmetic progression of {n} terms in a {city} sequence starts at {f} and ends at {l}. Its average is:", num(apavg), [num(f),num(l),num(apavg+1)], f"AP average = ({f}+{l})/2 = {num(apavg)}."))
                else:
                    # each increased by varying amounts list: increments are 1..m repeating? average increase = mean increments
                    incs=[(idx+j)%9 for j in range(5)]
                    incavg=Fraction(sum(incs),5); newv=av+incavg
                    out.append(("average","HARD",f"Five related scores in {city} average {av}. They are revised upward by {incs[0]}, {incs[1]}, {incs[2]}, {incs[3]} and {incs[4]} points respectively. New average is:", num(newv), [num(av),num(newv+1),num(newv-1)], f"Average increase = ({'+'.join(map(str,incs))})/5 = {num(incavg)}; new average = {av}+{num(incavg)} = {num(newv)}."))
    return out

def main():
    existing=json.loads((OUT/"existing_arithmetic_texts.json").read_text(encoding="utf-8"))
    base=json.loads((OUT/"generated_batch2.json").read_text(encoding="utf-8"))
    registry=Registry(existing,semantic_threshold=0.93)
    for r in base: registry.add(r["question_text"])
    counts=Counter((r["chapter_slug"],r["difficulty"]) for r in base)
    accepted=[]
    rng=random.Random("batch2-final-fill")
    cands=ratio_candidates()+partnership_candidates()+average_candidates()
    rng.shuffle(cands)
    rej=Counter()
    for chapter,difficulty,text,answer,distract,expl in cands:
        if counts[(chapter,difficulty)]>=70: continue
        r=rec(chapter,difficulty,text,answer,distract,expl,rng)
        issues=validate_question(chapter,difficulty,r["question_text"],r["options"][r["correct_option"]],[r["options"][k] for k in "ABCD"],r["explanation"],registry)
        if issues:
            for iss in issues: rej[iss.code]+=1
            continue
        registry.add(r["question_text"]); accepted.append(r); counts[(chapter,difficulty)]+=1
    accepted.sort(key=lambda r:(CHAPTERS.index(r["chapter_slug"]),DIFFS.index(r["difficulty"]),r["question_text"]))
    (OUT/"generated_batch2_part2.json").write_text(json.dumps(accepted,ensure_ascii=False,indent=2),encoding="utf-8")
    print("added",len(accepted))
    for ch in CHAPTERS:
        for d in DIFFS: print(ch,d,counts[(ch,d)])
    print("rejections",dict(rej.most_common(10)))

if __name__=='__main__': main()
