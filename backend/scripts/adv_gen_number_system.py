"""Number System candidates (Chapters 6-10). Audit recomputes from _params independently."""
from __future__ import annotations
import math, random
from fractions import Fraction
from adv_completion_common import NAMES, fmt, frac_str, add

CH="number-system"

def opts(v, step=1):
    v=Fraction(v); out=[]
    for o in (step,-step,2*step):
        s=fmt(v+o)
        if s not in out: out.append(s)
    return out[:3]

def is_prime(n):
    if n<2: return False
    i=2
    while i*i<=n:
        if n%i==0: return False
        i+=1 if i==2 else 2
    return True

def factor_count(n):
    c=0; d=1
    while d*d<=n:
        if n%d==0: c+= 1 if d*d==n else 2
        d+=1
    return c

def factor_sum(n):
    s=0; d=1
    while d*d<=n:
        if n%d==0:
            s+=d
            if d*d!=n: s+=n//d
        d+=1
    return s

def trailing_zeros(n):
    c=0; p=5
    while p<=n:
        c+=n//p; p*=5
    return c

E_CTX=["class register","tally sheet","quiz score list","warehouse stock note","library register","exam hall attendance note","sports scorebook","railway reservation list","bank ledger note","school fee receipt book"]
def ctx(rng,i):
    return f"{NAMES[(i*7+3)%len(NAMES)]}'s {E_CTX[i%len(E_CTX)]}"

def number_system_candidates():
    cands=[]; rng=random.Random(6101)
    # ---------- EASY ----------
    # remainder direct
    for i,(n,d) in enumerate([(47,6),(83,9),(129,7),(256,11),(73,5),(194,8),(311,13),(68,4),(157,6),(425,9),(92,7),(238,12)]):
        nm=ctx(rng,i)
        add(cands,CH,"EASY",f"In {nm}, the number {n} is divided by {d}. What is the remainder?",str(n%d),opts(n%d),f"Remainder is {n} mod {d} = {n%d}, i.e. {n%d}.","ns_rem_direct",{"kind":"rem_direct","n":n,"d":d},audit_kind="ch610",rng=rng)
    # unit digit a^b small
    for i,(a,b) in enumerate([(7,2),(3,3),(9,2),(4,3),(8,2),(7,3),(9,3),(6,2),(3,4),(8,3),(2,7),(7,4)]):
        nm=ctx(rng,i+20)
        ans=(a**b)%10
        add(cands,CH,"EASY",f"{nm} asks for the unit digit of {a} raised to the power {b}. What is the unit digit of {a}^{b}?",str(ans),opts(ans),f"{a}^{b}={a**b}; its unit digit is {ans}, i.e. {ans}.","ns_unit_digit1",{"kind":"unit_digit","terms":[[a,b]]},audit_kind="ch610",rng=rng)
    # prime among options
    prime_sets=[([21,29,33,39],29),([15,22,31,49],31),([27,35,43,51],43),([38,44,53,65],53),([14,21,33,47],47),([51,57,61,69],61),([25,39,44,59],59),([16,26,37,45],37)]
    for i,(options,p) in enumerate(prime_sets):
        nm=ctx(rng,i+40)
        others=[str(x) for x in options if x!=p]
        add(cands,CH,"EASY",f"In {nm}, four numbers are listed. Which one is a prime number?",str(p),others,f"{p} has no divisor other than 1 and itself, so it is prime; answer {p}.","ns_prime_pick",{"kind":"prime_pick","options":options},audit_kind="ch610",rng=rng)
    # number of factors
    for i,n in enumerate([12,18,20,24,30,36,28,48,45,60]):
        nm=ctx(rng,i+60)
        fc=factor_count(n)
        add(cands,CH,"EASY",f"{nm} lists the positive integer {n}. How many positive factors does {n} have?",str(fc),opts(fc),f"Counting the divisors of {n} gives {fc} factors, i.e. {fc}.","ns_factor_count",{"kind":"factor_count","n":n},audit_kind="ch610",rng=rng)
    # sum of first naturals / evens
    for i,(n,kind) in enumerate([(12,"nat"),(15,"nat"),(10,"even"),(14,"even"),(9,"odd"),(16,"nat"),(11,"even"),(13,"odd")]):
        nm=ctx(rng,i+80)
        if kind=="nat": ans=n*(n+1)//2; desc=f"first {n} natural numbers"
        elif kind=="even": ans=n*(n+1); desc=f"first {n} even numbers"
        else: ans=n*n; desc=f"first {n} odd numbers"
        add(cands,CH,"EASY",f"{nm} adds up the {desc}. What is the sum?",str(ans),opts(ans,3),f"The required sum is {ans}, i.e. {ans}.","ns_sum_series",{"kind":"sum_series","n":n,"series":kind},audit_kind="ch610",rng=rng)
    # trailing zeros factorial
    for i,n in enumerate([10,15,20,12,18,25,14,22]):
        nm=ctx(rng,i+100)
        ans=trailing_zeros(n)
        add(cands,CH,"EASY",f"In {nm}, {n}! is written out in full. How many trailing zeroes does {n}! have?",str(ans),opts(ans),f"Counting factors of 5 in {n}! gives {ans} trailing zeroes, i.e. {ans}.","ns_trailing_zeros",{"kind":"trailing_zeros","n":n},audit_kind="ch610",rng=rng)
    # perfect squares count between
    for i,(lo,hi) in enumerate([(1,50),(10,100),(20,120),(5,80),(30,150),(1,100),(40,200),(15,90)]):
        nm=ctx(rng,i+120)
        cnt=math.isqrt(hi)-math.ceil(math.sqrt(lo))+1 if math.ceil(math.sqrt(lo))<=math.isqrt(hi) else 0
        # count directly
        cnt=sum(1 for x in range(lo,hi+1) if math.isqrt(x)**2==x)
        add(cands,CH,"EASY",f"{nm} counts perfect squares from {lo} to {hi} inclusive. How many perfect squares lie in this range?",str(cnt),opts(cnt),f"The perfect squares in the range are counted as {cnt}, i.e. {cnt}.","ns_squares_count",{"kind":"squares_count","lo":lo,"hi":hi},audit_kind="ch610",rng=rng)
    # divisibility remainder by 9/3 using digit sum direct remainder
    for i,n in enumerate([12345,9876,55555,24680,13579,86420,7777,31415]):
        nm=ctx(rng,i+140); d=[9,3,9,4,3,5,11,7][i]
        ans=n%d
        add(cands,CH,"EASY",f"{nm} tests the divisibility rule question: what remainder does {n} leave when divided by {d}?",str(ans),opts(ans),f"Dividing {n} by {d} leaves remainder {ans}, i.e. {ans}.","ns_rem_direct2",{"kind":"rem_direct","n":n,"d":d},audit_kind="ch610",rng=rng)
    # digit sum
    for i,n in enumerate([4862,7391,2058,9614,3527,8193,6045,1278]):
        nm=ctx(rng,i+160); ans=sum(map(int,str(n)))
        add(cands,CH,"EASY",f"In {nm}, the digit sum of the number {n} is required. What is the sum of the digits of {n}?",str(ans),opts(ans),f"Adding the digits of {n} gives {ans}, i.e. {ans}.","ns_digit_sum",{"kind":"digit_sum","n":n},audit_kind="ch610",rng=rng)
    # smallest multiple greater than
    for i,(n,d) in enumerate([(50,7),(80,9),(120,11),(65,8),(99,13),(140,6),(75,12),(210,17)]):
        nm=ctx(rng,i+180); ans=(n//d+1)*d
        add(cands,CH,"EASY",f"{nm} looks for the first multiple of {d} that is strictly greater than {n}. Which number is it?",str(ans),opts(ans,2),f"The next multiple of {d} after {n} is {ans}, i.e. {ans}.","ns_next_multiple",{"kind":"next_multiple","n":n,"d":d},audit_kind="ch610",rng=rng)

    # ---------- MEDIUM ----------
    # mod pow
    for i,(a,b,m) in enumerate([(7,20,9),(3,50,11),(5,31,8),(9,27,7),(4,40,13),(6,33,11),(8,25,9),(2,64,7),(7,45,13),(3,80,9),(5,44,11),(9,60,8)]):
        nm=ctx(rng,i+200); ans=pow(a,b,m)
        add(cands,CH,"MEDIUM",f"In {nm}, the remainder when {a}^{b} is divided by {m} is needed, using the cyclic pattern of remainders. What is the remainder?",str(ans),opts(ans),f"The remainder cycle gives {a}^{b} ≡ {ans} (mod {m}), i.e. {ans}.","ns_mod_pow",{"kind":"mod_pow","a":a,"b":b,"m":m},audit_kind="ch610",rng=rng)
    # unit digit product/sum
    for i,(terms,op) in enumerate([([[7,3],[3,2]],"prod"),([[9,4],[8,2]],"prod"),([[3,5],[7,2]],"prod"),([[4,6],[9,3]],"prod"),([[7,5],[3,3]],"sum"),([[8,4],[9,2]],"sum"),([[2,9],[7,4]],"prod"),([[3,7],[8,3]],"sum")]):
        nm=ctx(rng,i+220)
        if op=="prod":
            ans=1
            for a,b in terms: ans=ans*pow(a,b,10)%10
            expr=f"{terms[0][0]}^{terms[0][1]} × {terms[1][0]}^{terms[1][1]}"
        else:
            ans=(pow(terms[0][0],terms[0][1],10)+pow(terms[1][0],terms[1][1],10))%10
            expr=f"{terms[0][0]}^{terms[0][1]} + {terms[1][0]}^{terms[1][1]}"
        add(cands,CH,"MEDIUM",f"{nm} needs the unit digit of the expression {expr}. What is its unit digit?",str(ans),opts(ans),f"Multiplying/adding the unit digits cyclically gives unit digit {ans}, i.e. {ans}.","ns_unit_digit2",{"kind":"unit_digit2","terms":terms,"op":op},audit_kind="ch610",rng=rng)
    # missing digit divisible
    cases=[]
    for div in (3,9,11,4):
        for base in range(120,400,37):
            s=str(base)
            for pos in range(len(s)):
                sols=[]
                for dig in range(10):
                    if pos==0 and dig==0: continue
                    t=s[:pos]+str(dig)+s[pos+1:]
                    if int(t)%div==0: sols.append(dig)
                if len(sols)==1:
                    cases.append((base,pos,div,sols[0])); break
            if len(cases)>=12: break
        if len(cases)>=12: break
    for i,(base,pos,div,dig) in enumerate(cases[:10]):
        nm=ctx(rng,i+240); s=str(base); shown=s[:pos]+"?"+s[pos+1:]
        add(cands,CH,"MEDIUM",f"In {nm}, the digit ? in the number {shown} must be chosen so that the number is exactly divisible by {div}. What digit should replace ??",str(dig),opts(dig),f"Only digit {dig} makes the number divisible by {div}, i.e. {dig}.","ns_missing_digit",{"kind":"missing_digit","shown":shown,"div":div,"pos":pos},audit_kind="ch610",rng=rng)
    # factor count/sum via exponents medium (36=2^2*3^2 etc)
    for i,(n,ask) in enumerate([(72,"count"),(96,"count"),(108,"count"),(144,"count"),(180,"sum"),(120,"sum"),(84,"sum"),(90,"count"),(210,"sum"),(126,"count")]):
        nm=ctx(rng,i+260)
        if ask=="count":
            ans=factor_count(n); add(cands,CH,"MEDIUM",f"{nm} factorises {n} completely before counting. How many positive factors does {n} have in all?",str(ans),opts(ans,2),f"From the prime factorisation the factor count is {ans}, i.e. {ans}.","ns_factor_count_med",{"kind":"factor_count","n":n},audit_kind="ch610",rng=rng)
        else:
            ans=factor_sum(n); add(cands,CH,"MEDIUM",f"{nm} adds every positive divisor of {n} (including {n} itself). What is this sum of factors?",str(ans),opts(ans,6),f"Summing all positive divisors of {n} gives {ans}, i.e. {ans}.","ns_factor_sum_med",{"kind":"factor_sum","n":n},audit_kind="ch610",rng=rng)
    # consecutive numbers sum medium
    for i,(first,k) in enumerate([(14,3),(21,4),(9,5),(17,3),(25,4),(12,6),(30,3),(8,4)]):
        nums=list(range(first,first+k)); tot=sum(nums); largest=nums[-1]
        nm=ctx(rng,i+280)
        add(cands,CH,"MEDIUM",f"{nm} writes {k} consecutive positive integers whose sum is {tot}. What is the largest of these integers?",str(largest),opts(largest),f"The integers are {', '.join(map(str,nums))}; the largest is {largest}, i.e. {largest}.","ns_consecutive",{"kind":"consecutive","k":k,"total":tot,"ask":"largest"},audit_kind="ch610",rng=rng)
    # two digit number digits sum/diff medium
    for i,(num) in enumerate([74,86,92,65,71,53,63,82]):
        a,bn=num//10,num%10; s=a+bn; diff=abs(a-bn)
        nm=ctx(rng,i+300)
        add(cands,CH,"MEDIUM",f"{nm} has a two-digit number whose digits add to {s} and whose tens digit exceeds the units digit by {diff}. What is the number?",str(num),opts(num,4),f"Solving the digit equations gives the number {num}, i.e. {num}.","ns_two_digit",{"kind":"two_digit","digit_sum":s,"digit_diff":diff},audit_kind="ch610",rng=rng)
    # prime count between
    for i,(lo,hi) in enumerate([(10,50),(50,100),(20,80),(100,150),(1,30),(70,120),(30,90),(110,160)]):
        nm=ctx(rng,i+320); cnt=sum(1 for x in range(lo,hi+1) if is_prime(x))
        add(cands,CH,"MEDIUM",f"{nm} counts prime numbers between {lo} and {hi} inclusive. How many primes are there in this interval?",str(cnt),opts(cnt),f"Counting primes from {lo} to {hi} gives {cnt}, i.e. {cnt}.","ns_prime_count",{"kind":"prime_count","lo":lo,"hi":hi},audit_kind="ch610",rng=rng)
    # remainder sum powers
    for i,(a,b,c,d,m) in enumerate([(3,10,2,7,9),(5,12,3,8,11),(7,9,2,11,13),(4,15,3,9,7),(9,8,5,6,11),(2,20,3,14,9)]):
        nm=ctx(rng,i+340); ans=(pow(a,b,m)+pow(c,d,m))%m
        add(cands,CH,"MEDIUM",f"In {nm}, find the remainder when {a}^{b} + {c}^{d} is divided by {m}, reducing each power modulo {m} first. What remainder results?",str(ans),opts(ans),f"Modulo {m} the sum reduces to {ans}, i.e. {ans}.","ns_mod_pow_sum",{"kind":"mod_pow_sum","a":a,"b":b,"c":c,"d":d,"m":m},audit_kind="ch610",rng=rng)
    # cubes count / squares sum?
    for i,(lo,hi) in enumerate([(1,200),(50,500),(10,300),(100,1000),(1,125),(200,800)]):
        nm=ctx(rng,i+360); cnt=sum(1 for x in range(lo,hi+1) if round(x**(1/3))**3==x)
        # exact count via cube roots
        cnt=math.floor(hi**(1/3)) - math.ceil(lo**(1/3)) + 1
        # correct with integer check adjust
        while (round(hi**(1/3))+1)**3<=hi: hi+=0; break
        cnt=sum(1 for k in range(1,20) if lo<=k**3<=hi)
        add(cands,CH,"MEDIUM",f"{nm} counts perfect cubes between {lo} and {hi} inclusive. How many perfect cubes lie in this range?",str(cnt),opts(cnt),f"The cubes in the range run through cube roots counted as {cnt}, i.e. {cnt}.","ns_cubes_count",{"kind":"cubes_count","lo":lo,"hi":hi},audit_kind="ch610",rng=rng)
    # recurring decimal medium fraction
    for i,(whole,nonrep,rep) in enumerate([(0,"1","6"),(0,"2","7"),(1,"3","9"),(0,"4","2"),(2,"1","3"),(0,"7","5")]):
        # value = whole + (nonrep+rep... ) compute fraction via Decimals: let x
        # digits: integer part whole, one nonrep digit a, repeating digit b: value = whole + (10a+b - a)/90? careful: 0.a bbb = (10a+b-a)/90=(9a+b)/90
        a=int(nonrep); b=int(rep); frac=Fraction(9*a+b,90); val=Fraction(whole)+frac
        nm=ctx(rng,i+380)
        txt=f"{whole}.{nonrep}{chr(0x305)}" if False else f"{whole}.{nonrep} repeating"
        add(cands,CH,"MEDIUM",f"{nm} converts the recurring decimal 0.{nonrep} (with digit {rep} repeating) into a fraction. Which fraction equals this recurring decimal, apart from the whole part {whole}?",frac_str(val),[frac_str(val+Fraction(1,90)),frac_str(val-Fraction(1,90)),frac_str(val+Fraction(1,45))],f"The recurring decimal equals {frac_str(val)}, i.e. {frac_str(val)}.","ns_recurring",{"kind":"recurring","whole":whole,"nonrep":a,"rep":b},audit_kind="ch610",rng=rng)

    # ---------- HARD ----------
    # CRT-ish smallest number with remainders (construct)
    for i,(mods,rems) in enumerate([((3,5,7),(1,2,3)),((4,6,9),(2,4,5)),((5,7,8),(3,5,2)),((3,7,11),(2,5,7)),((4,9,11),(1,7,5)),((6,10,15),(4,8,12))]):
        L=1
        for m in mods: L=L*m//math.gcd(L,m)
        sol=None
        for x in range(1,L+1):
            if all(x%m==r for m,r in zip(mods,rems)): sol=x; break
        if sol is None: continue
        nm=ctx(rng,i+400)
        txtmod=", ".join(f"remainder {r} on division by {m}" for m,r in zip(mods,rems))
        add(cands,CH,"HARD",f"{nm} seeks the smallest positive integer that leaves {txtmod}. What is this smallest number?",str(sol),opts(sol,3),f"Checking the combined congruences, the smallest positive solution is {sol}, i.e. {sol}.","ns_crt",{"kind":"crt","moduli":list(mods),"remainders":list(rems)},audit_kind="ch610",rng=rng)
    # count divisible by at least one
    for i,(N,divs) in enumerate([(100,[3,5]),(200,[4,6]),(150,[7,11]),(300,[3,7]),(120,[8,12]),(250,[6,10]),(180,[9,15])]):
        nm=ctx(rng,i+420); cnt=sum(1 for x in range(1,N+1) if any(x%d==0 for d in divs))
        add(cands,CH,"HARD",f"In {nm}, numbers from 1 to {N} are tested. How many of them are divisible by {divs[0]} or by {divs[1]} (or both)?",str(cnt),opts(cnt,4),f"Using inclusion-exclusion for divisibility by {divs[0]} and {divs[1]} up to {N} gives {cnt}, i.e. {cnt}.","ns_count_div",{"kind":"count_divisible","N":N,"divisors":divs},audit_kind="ch610",rng=rng)
    # mod pow large exponent hard
    for i,(a,b,m) in enumerate([(7,123,11),(3,97,13),(9,85,11),(5,111,9),(8,77,13),(4,99,7),(6,101,11),(2,150,9)]):
        nm=ctx(rng,i+440); ans=pow(a,b,m)
        add(cands,CH,"HARD",f"{nm} must find the remainder of {a}^{b} on division by {m} without expanding the huge power, using cycle length. What is the remainder?",str(ans),opts(ans),f"Reducing the exponent modulo the cycle length gives remainder {ans}, i.e. {ans}.","ns_mod_pow_hard",{"kind":"mod_pow","a":a,"b":b,"m":m},audit_kind="ch610",rng=rng)
    # digit reversal equations hard: number + reverse = S and digit sum... construct num
    for i,num in enumerate([38,47,56,65,74,29,83,92]):
        rev=int(str(num)[::-1]); tot=num+rev; ds=sum(map(int,str(num)))
        nm=ctx(rng,i+460)
        add(cands,CH,"HARD",f"{nm} chooses a two-digit number whose digit sum is {ds} and which exceeds the number formed by reversing its digits by {num-rev}. What is the original number?",str(num),opts(num,9),f"Solving simultaneously with its reversal gives {num}, i.e. {num}.","ns_reverse_hard",{"kind":"reverse_hard","digit_sum":ds,"diff":num-rev},audit_kind="ch610",rng=rng)
    # count numbers with property digit sum = k in range brute construct
    for i,(lo,hi,k) in enumerate([(10,99,9),(100,200,10),(20,120,12),(50,150,11),(10,200,14)]):
        nm=ctx(rng,i+480); cnt=sum(1 for x in range(lo,hi+1) if sum(map(int,str(x)))==k)
        add(cands,CH,"HARD",f"In {nm}, integers from {lo} to {hi} are listed. How many of them have digit sum exactly {k}?",str(cnt),opts(cnt,2),f"Enumerating the digit sums in the range gives {cnt} such numbers, i.e. {cnt}.","ns_digit_sum_count",{"kind":"digit_sum_count","lo":lo,"hi":hi,"k":k},audit_kind="ch610",rng=rng)
    # trailing zeros product/factorial hard larger
    for i,n in enumerate([50,75,100,60,85,125,40,90]):
        nm=ctx(rng,i+500); ans=trailing_zeros(n)
        add(cands,CH,"HARD",f"{nm} computes {n}! and counts its final zeroes using powers of 5. How many trailing zeroes does {n}! end with?",str(ans),opts(ans,2),f"Summing quotients by powers of 5 gives {ans} trailing zeroes, i.e. {ans}.","ns_tz_hard",{"kind":"trailing_zeros","n":n},audit_kind="ch610",rng=rng)
    # consecutive squares difference / nth pattern hard: sum first n squares
    for i,n in enumerate([10,12,15,8,11,14,9,13]):
        nm=ctx(rng,i+520); ans=sum(k*k for k in range(1,n+1))
        add(cands,CH,"HARD",f"In {nm}, the squares 1², 2², …, {n}² are added together. What is the total of these square numbers?",str(ans),opts(ans,10),f"The sum of squares to {n} is {ans}, i.e. {ans}.","ns_sum_squares",{"kind":"sum_squares","n":n},audit_kind="ch610",rng=rng)
    # missing digit hard divisible by 11 with two conditions? single missing construct unique for 8/11
    for div in (8,11,6,12):
        found=[]
        for base in range(3100,5200,53):
            s=str(base)
            for pos in range(len(s)):
                sols=[d for d in range(10) if not(pos==0 and d==0) and int(s[:pos]+str(d)+s[pos+1:])%div==0]
                if len(sols)==1:
                    found.append((base,pos,sols[0])); break
            if len(found)>=2: break
        for j,(base,pos,dig) in enumerate(found):
            nm=ctx(rng,540+div+j); s=str(base); shown=s[:pos]+"?"+s[pos+1:]
            add(cands,CH,"HARD",f"{nm} replaces ? in {shown} by a single digit so that the resulting four-digit number is divisible by {div}, and the choice is forced. Which digit must replace ??",str(dig),opts(dig),f"The divisibility condition for {div} forces the digit {dig}, i.e. {dig}.","ns_missing_digit_hard",{"kind":"missing_digit","shown":shown,"div":div,"pos":pos},audit_kind="ch610",rng=rng)
    # number of factors inverse: given n prime exponents ask sum/count combined hard ask number of divisors that are... use factor_sum for composite with many factors constructed as product of primes powers numbers list larger
    for i,n in enumerate([360,720,1080,504,840,630,1260,480]):
        nm=ctx(rng,i+560); ans=factor_count(n)
        add(cands,CH,"HARD",f"{nm} factorises the larger integer {n} into primes and multiplies (exponent+1) terms. How many positive divisors does {n} possess?",str(ans),opts(ans,3),f"The prime factorisation of {n} gives {ans} positive divisors, i.e. {ans}.","ns_factor_count_hard",{"kind":"factor_count","n":n},audit_kind="ch610",rng=rng)
    # unit digit hard triple
    for i,terms in enumerate([[[7,13],[3,11],[9,7]],[[8,17],[7,9],[4,11]],[[9,15],[3,13],[7,8]],[[6,21],[9,12],[3,17]]]):
        nm=ctx(rng,i+580); ans=1
        for a,b in terms: ans=ans*pow(a,b,10)%10
        expr=" × ".join(f"{a}^{b}" for a,b in terms)
        add(cands,CH,"HARD",f"{nm} needs the unit digit of the triple product {expr}, applying the four-step cycle to each factor. What is the unit digit?",str(ans),opts(ans),f"Combining the unit-digit cycles gives unit digit {ans}, i.e. {ans}.","ns_unit_digit3",{"kind":"unit_digit3","terms":terms},audit_kind="ch610",rng=rng)
    return cands
