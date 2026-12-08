"""Height & Distance candidates (Ch11-13). Auditor recomputes with math.tan / proportions."""
from __future__ import annotations
import math, random
from fractions import Fraction
from adv_completion_common import NAMES, fmt, frac_str, add, surd as surd_fn
CH="height-and-distance"
WORDS=["field survey note","school observation diary","exam drill worksheet","ground measurement file","revision practice sheet","site inspection record"]
def ctx(i,base=0): return f"{NAMES[(i*11+base)%len(NAMES)]}'s {WORDS[(i+base)%len(WORDS)]}"
def opts(v,step=1):
    v=Fraction(v); out=[]
    for o in (step,-step,2*step):
        s=fmt(v+o)
        if s not in out: out.append(s)
    return out[:3]
def surd_str(coeff,rad): return surd_fn(coeff,rad)

def height_distance_candidates():
    cands=[]; rng=random.Random(1114)
    # EASY height from distance & angle (clean surd/int)
    for i in range(28):
        deg=rng.choice([30,45,60]); k=rng.randint(4,40); nm=ctx(i,1)
        if deg==45: dist=k; ans=str(k); expl_h=f"tan 45°=1"
        elif deg==60: dist=k; ans=f"{k}√3"; expl_h="tan 60°=√3"
        else: dist_str=f"{k}√3"; ans=str(k); expl_h="tan 30°=1/√3"
        if deg==30:
            add(cands,CH,"EASY",f"In {nm}, a tower is observed from a point {dist_str} m away on level ground. The angle of elevation of the top is 30°. What is the height of the tower in metres?",ans,opts(int(ans),5),f"Height = {dist_str}×tan30° = {ans} m, i.e. {ans}.","hd_height_easy",{"kind":"tan_height","dist_sqrt":[k,3],"deg":30},audit_kind="ch1113",rng=rng)
        else:
            add(cands,CH,"EASY",f"In {nm}, a tower is observed from a point {dist} m away on level ground. The angle of elevation of the top is {deg}°. What is the height of the tower in metres?",ans if deg==45 else ans,[str(k+4),str(k-2) if k>2 else str(k+9),f"{k+2}√3" if deg==60 and k!=k+2 else str(k*2)],f"Height = {dist}×tan{deg}° = {ans} m, i.e. {ans}.","hd_height_easy",{"kind":"tan_height","dist":dist,"deg":deg},audit_kind="ch1113",rng=rng)
    # EASY distance from height & angle
    for i in range(20):
        deg=rng.choice([30,45,60]); k=rng.randint(5,35); nm=ctx(i,2)
        if deg==45: ans=str(k); dist=k
        elif deg==30: ans=f"{k}√3"; dist=k
        else: ans=f"{k}√3"; dist=k  # height k√3, dist = h/tan60 = k
        if deg==30:
            # height k, dist k√3
            add(cands,CH,"EASY",f"{nm} sees the top of a {k} m vertical pole from a point on level ground at an angle of elevation of 30°. How far from the foot of the pole is that point in metres?",f"{k}√3",[str(k),f"{k+3}√3",f"{2*k}√3"],f"Distance = height/tan30° = {k}√3 m, i.e. {k}√3.","hd_dist_easy",{"kind":"tan_dist","h":k,"deg":30},audit_kind="ch1113",rng=rng)
        elif deg==45:
            add(cands,CH,"EASY",f"{nm} observes a {k} m tower from level ground at an elevation angle of 45°. How far from the tower foot is the observer in metres?",str(k),opts(k,4),f"Distance = {k}/tan45° = {k} m, i.e. {k}.","hd_dist_easy",{"kind":"tan_dist","h":k,"deg":45},audit_kind="ch1113",rng=rng)
        else:
            add(cands,CH,"EASY",f"{nm} observes a tower of height {k}√3 m from level ground at an elevation angle of 60°. How far from the tower foot is the observer in metres?",str(k),opts(k,3),f"Distance = {k}√3/tan60° = {k} m, i.e. {k}.","hd_dist_easy_surd_h",{"kind":"tan_dist_surd","h_coeff":k,"h_rad":3,"deg":60},audit_kind="ch1113",rng=rng)
    # EASY shadow similar triangles
    for i in range(24):
        h1=rng.choice([3,4,5,6,8,10]); s1=rng.choice([2,4,5,8,10]); factor=rng.choice([2,3,Fraction(3,2),Fraction(5,2)])
        s2=Fraction(s1)*factor
        if s2.denominator!=1 and (s2*2).denominator!=1: continue
        h2=Fraction(h1)*factor; nm=ctx(i,3)
        add(cands,CH,"EASY",f"{nm} notes that at the same instant a {h1} m pole casts a {s1} m shadow while a taller pole casts a {fmt(s2)} m shadow. What is the height of the taller pole in metres?",fmt(h2),opts(h2,Fraction(1,2)),f"Similar triangles give height = {h1}×{fmt(s2)}/{s1} = {fmt(h2)} m, i.e. {fmt(h2)}.","hd_shadow",{"kind":"shadow_ratio","h1":h1,"s1":s1,"s2":str(s2)},audit_kind="ch1113",rng=rng)
    # EASY ladder pyth
    for i,(foot,top) in enumerate([(3,4),(6,8),(5,12),(9,12),(7,24),(20,21)]):
        L=math.isqrt(foot*foot+top*top); nm=ctx(i,4)
        add(cands,CH,"EASY",f"In {nm}, a ladder leans against a wall with its foot {foot} m from the wall and its top {top} m above the ground. What is the length of the ladder in metres?",str(L),opts(L,2),f"By Pythagoras the ladder length is √({foot}²+{top}²)={L} m, i.e. {L}.","hd_ladder_pyth",{"kind":"ladder_pyth","foot":foot,"top":top},audit_kind="ch1113",rng=rng)
    # MEDIUM two points same side (cot difference)
    for i in range(24):
        gap=rng.choice([10,20,24,30,40,48,60]); pair=rng.choice([(30,60),(30,45)])
        far,near=pair; nm=ctx(i,5)
        if pair==(30,60):
            # h = gap/(cot30-cot60)=gap/(√3-1/√3)=gap*√3/2
            if gap%2==0: ans=f"{gap//2}√3"
            else: ans=f"{gap}√3/2"
            expl=f"h = {gap}/(cot30°−cot60°) = {ans} m"
        else:
            # gap/(√3-1) -> gap(√3+1)/2 ; choose gap even for int coeff form a√3+a
            if gap%2: continue
            ans=f"{gap//2}√3 + {gap//2}"; expl=f"h = {gap}/(cot30°−cot45°) = {ans} m"
        add(cands,CH,"MEDIUM",f"In {nm}, the top of a pole is seen from two points on the same side on a straight line towards the pole. The nearer point is closer by {gap} m; angles of elevation are {near}° (nearer) and {far}° (farther). What is the height of the pole in metres?",ans,[ans.replace("√3","√2"),str(gap*2),str(gap)],f"{expl}, i.e. {ans}.","hd_two_points",{"kind":"two_points","gap":gap,"far":far,"near":near},audit_kind="ch1113",rng=rng)
    # MEDIUM opposite sides depression distance
    for i in range(20):
        h=rng.choice([12,18,24,30,36,48,60]); pair=rng.choice([(30,60),(45,45),(30,45)]); nm=ctx(i,6)
        if pair==(30,60): ans=f"{h}√3" if False else None
        # distance = h(cot a+cot b)
        if pair==(30,60): ans_txt=f"{int(h*4//3)}√3" if False else None
        # compute exact string cases:
        if pair==(30,60):
            # h(√3+1/√3)=h*4/√3 = (4h/3)√3 ; choose h multiple of 3
            if h%3: continue
            ans=f"{4*h//3}√3"
        elif pair==(45,45): ans=str(2*h)
        else:
            # h(√3+1) string
            ans=f"{h}√3 + {h}"
        add(cands,CH,"MEDIUM",f"{nm} looks from the top of a {h} m lighthouse at two ships on opposite sides, angles of depression {pair[0]}° and {pair[1]}°. What is the distance between the ships in metres?",ans,[str(2*h),f"{h}√3",str(h)],f"Distance = {h}(cot{pair[0]}°+cot{pair[1]}°) = {ans} m, i.e. {ans}.","hd_opposite",{"kind":"opposite_dep","h":h,"a1":pair[0],"a2":pair[1]},audit_kind="ch1113",rng=rng)
    # MEDIUM eye offset
    for i in range(20):
        eye=rng.choice([Fraction(3,2),Fraction(9,5),2,1]); deg=rng.choice([30,45,60]); k=rng.randint(10,50); nm=ctx(i,7)
        if deg==30:
            # dist k√3, add eye
            total=Fraction(eye)+k; ans=f"{k} + {fmt(total-eye)}" if False else None
            total_val=Fraction(eye)+k
            if total_val.denominator==1: ans_txt=str(int(total_val))
            else: ans_txt=fmt(total_val)
            add(cands,CH,"MEDIUM",f"{nm} (eye level {fmt(eye)} m above ground) stands {k}√3 m from a tower. The angle of elevation from eye to the top is 30°. What is the tower height in metres?",ans_txt,opts(total_val,Fraction(1,2)),f"Tower height = eye level + distance×tan30° = {ans_txt} m, i.e. {ans_txt}.","hd_eye",{"kind":"eye_offset_sqrt","eye":str(eye),"k":k,"deg":30},audit_kind="ch1113",rng=rng)
        elif deg==45:
            total=Fraction(eye)+k
            add(cands,CH,"MEDIUM",f"{nm} (eye level {fmt(eye)} m) stands {k} m from a tower and sees its top at 45° elevation from eye level. What is the tower height in metres?",fmt(total),opts(total,Fraction(1,2)),f"Tower height = {fmt(eye)}+{k}×1 = {fmt(total)} m, i.e. {fmt(total)}.","hd_eye45",{"kind":"eye_offset","eye":str(eye),"dist":k,"deg":45},audit_kind="ch1113",rng=rng)
        else:
            ans_txt=f"{k}√3 + {fmt(eye)}"
            add(cands,CH,"MEDIUM",f"{nm} (eye level {fmt(eye)} m) stands {k} m from a tower and sees its top at 60° elevation from eye level. What is the tower height in metres?",ans_txt,[f"{k}√3",str(k+int(eye)),f"{k+2}√3"],f"Tower height = {fmt(eye)}+{k}√3 = {ans_txt} m, i.e. {ans_txt}.","hd_eye60",{"kind":"eye_offset_surd","eye":str(eye),"dist":k,"deg":60},audit_kind="ch1113",rng=rng)
    # MEDIUM complementary distances sqrt(ab)
    sq_pairs=[(2,8),(3,12),(4,9),(5,20),(6,24),(8,18),(9,16),(7,28),(12,27),(10,40),(15,15),(4,25)]
    for i,(d1,d2) in enumerate(sq_pairs):
        h=math.isqrt(d1*d2); nm=ctx(i,8)
        add(cands,CH,"MEDIUM",f"In {nm}, two observation points on the same straight line are {d1} m and {d2} m from the foot of a building, and their angles of elevation to the top are complementary. What is the height of the building in metres?",str(h),opts(h,3),f"Complementary angles give h²={d1}×{d2}, so h={h} m, i.e. {h}.","hd_complementary",{"kind":"complementary_dist","d1":d1,"d2":d2},audit_kind="ch1113",rng=rng)
    # MEDIUM building & pole top elevation/depression
    for i in range(18):
        small=rng.choice([10,12,15,18,20,24,30]); nm=ctx(i,9)
        # elev 60 dep30: dist=small/tan30=small√3; tower=small+dist*tan60=small+3small=4small
        ans=str(4*small)
        add(cands,CH,"MEDIUM",f"In {nm}, from the top of a {small} m pole the angle of elevation to the top of a tower is 60° and the angle of depression to the tower foot is 30°, the pole and tower being on level ground. What is the tower height in metres?",ans,opts(int(ans),small),f"Horizontal distance is {small}√3 m; the part above the pole is 3×{small} m, total {ans} m, i.e. {ans}.","hd_pole_tower",{"kind":"pole_tower","small":small,"elev":60,"dep":30},audit_kind="ch1113",rng=rng)
    # HARD broken tree
    for i in range(16):
        deg=rng.choice([30,60]); d=rng.randint(6,40); nm=ctx(i,10)
        if deg==30: ans=f"{d}√3"
        else: ans=f"2 × {d} + {d}√3" if False else f"{d}√3 + {2*d}"
        add(cands,CH,"HARD",f"{nm} finds a tree broken by wind: the top touches level ground {d} m from the root, the broken part making {deg}° with the ground while the standing part remains vertical. What was the total height of the tree in metres?",ans,[f"{d}√3 + {d}",str(2*d),f"{2*d}√3"],f"Standing part plus broken part gives total height {ans} m, i.e. {ans}.","hd_broken",{"kind":"broken_tree","d":d,"deg":deg},audit_kind="ch1113",rng=rng)
    # HARD pole on tower
    for i,(L,elev,dep) in enumerate([(7,60,45),(10,60,30),(12,45,30),(9,60,45),(8,60,30),(14,45,30)]):
        nm=ctx(i,11)
        if (elev,dep)==(60,45) or (elev,dep)==(45,30):
            ans=f"{L}√3 + {L}" if L%2==0 else f"{L}√3/2 + {L}/2"
            # value L(√3+1)/2 ; for even L: (L/2)√3+L/2 string below fix:
            if L%2==0: ans=f"{L//2}√3 + {L//2}"
            else: ans=f"{L}√3/2 + {L}/2"
        else:
            if L%2: continue
            ans=str(L//2)
        add(cands,CH,"HARD",f"{nm} fixes a {L} m pole vertically on top of a tower. From a ground point the angle of elevation to the top of the pole is {elev}° and the angle of depression of the same point from the top of the tower is {dep}°. What is the height of the tower in metres?", crushing:=ans,[str(L*2),ans.replace("√3","√2"),str(L)],f"Solving the two tangent equations gives tower height {ans} m, i.e. {ans}.","hd_pole_on_tower",{"kind":"pole_on_tower","L":L,"elev":elev,"dep":dep},audit_kind="ch1113",rng=rng)
    # HARD unfinished tower raise
    for i in range(14):
        dist=rng.choice([24,39,54,78,90,120,105,66]); nm=ctx(i,12)
        # 30->60 raise = dist(√3-1/√3)=dist*2/√3 = (2dist/3)√3 ; dist multiple 3 gives coeff int
        coeff=2*dist//3; ans=f"{coeff}√3"
        add(cands,CH,"HARD",f"{nm} measures an unfinished tower from {dist} m away: elevation is 30°. How much higher (in metres) must it be raised so the elevation from the same point becomes 60°?",ans,[f"{dist}√3",str(dist),f"{coeff}√2"],f"Additional height = {dist}(tan60°−tan30°) = {ans} m, i.e. {ans}.","hd_unfinished",{"kind":"unfinished","dist":dist,"a1":30,"a2":60},audit_kind="ch1113",rng=rng)
    # HARD collinear eye-tree-building similar
    for i in range(14):
        eye=rng.choice([1,2]); tree=eye+rng.randint(2,6); d1=rng.choice([5,10,15]); ratio=rng.choice([3,4,5]); d2=d1*ratio
        bld=eye+(tree-eye)*(d1+d2)//d1 if ((tree-eye)*(d1+d2))%d1==0 else None
        if bld is None: continue
        nm=ctx(i,13)
        add(cands,CH,"HARD",f"{nm} stands with eyes {eye} m above ground; a {tree} m tree stands {d1} m ahead on the same line and a building stands {d1+d2} m ahead, all feet collinear and the tree between observer and building. The eye, tree top and building top are in one line. The building is {d2} m beyond the tree. What is the building height in metres?",str(bld),opts(bld,2),f"By similar triangles along the line of sight the building height is {bld} m, i.e. {bld}.","hd_collinear",{"kind":"collinear_eye","eye":eye,"tree":tree,"d1":d1,"d2":d2},audit_kind="ch1113",rng=rng)
    # HARD ladder slip triplet
    slip_cases=[(25,7,4),(13,5,1),(10,6,2),(17,8,3),(65,25,7),(25,15,4)]
    for i,(L,foot,slip) in enumerate(slip_cases):
        h=int(math.isqrt(L*L-foot*foot)); newh=h-slip
        if newh<=0: continue
        newfoot2=L*L-newh*newh; nf=math.isqrt(newfoot2)
        if nf*nf!=newfoot2: continue
        slide=nf-foot; nm=ctx(i,14)
        add(cands,CH,"HARD",f"{nm} leans a {L} m ladder against a wall with foot {foot} m from the wall. The top slips down by {slip} m. By how many metres does the foot slide outward?",str(slide),opts(slide),f"New top height is {newh} m, new foot distance is {nf} m, so the slide is {slide} m, i.e. {slide}.","hd_ladder_slip",{"kind":"ladder_slip","L":L,"foot":foot,"slip":slip},audit_kind="ch1113",rng=rng)
    # HARD shadow increase
    for i,delta in enumerate([10,20,30,40,12,24]):
        coeff=delta//2; ans=f"{coeff}√3 + {coeff}"; nm=ctx(i,15)
        add(cands,CH,"HARD",f"{nm} notices a tower's shadow lengthen by {delta} m when the sun's altitude drops from 45° to 30°. What is the tower height in metres?",ans,[f"{delta}√3",str(delta),f"{coeff}√3 + {delta}"],f"Height = {delta}/(cot30°−cot45°) = {ans} m, i.e. {ans}.","hd_shadow_increase",{"kind":"shadow_increase","delta":delta},audit_kind="ch1113",rng=rng)
    # HARD moving ship/drone distance travelled cot diff (context variant)
    for i in range(14):
        h=rng.choice([30,42,60,84,120]); nm=ctx(i,16)
        # angles 30 ->45 travelled = h(cot30-cot45)=h(√3-1)
        ans=f"{h}√3 − {h}"
        add(cands,CH,"HARD",f"{nm} watches from a {h} m lighthouse a ship sailing directly towards it: the angle of depression changes from 30° to 45°. What distance does the ship travel during the observation in metres?",ans,[f"{h}√3 + {h}",str(h),f"{h}√3 − {h//2}"],f"Distance travelled = {h}(cot30°−cot45°) = {ans} m, i.e. {ans}.","hd_moving",{"kind":"moving_towards","h":h,"far":30,"near":45},audit_kind="ch1113",rng=rng)
    # HARD two pillars tan fractions
    for i,(width,t1n,t1d,t2n,t2d) in enumerate([(150,2,5,3,5),(100,1,2,3,4),(120,2,3,4,5),(90,3,5,4,5)]):
        t1=Fraction(t1n,t1d); t2=Fraction(t2n,t2d); h=Fraction(width)/(1/t1+1/t2); nm=ctx(i,17)
        if h.denominator!=1: continue
        add(cands,CH,"HARD",f"{nm} stands between two equal pillars across a {width} m roadway. The tangents of the elevation angles to the pillar tops are {t1n}/{t1d} and {t2n}/{t2d}. What is the height of each pillar in metres?",str(int(h)),opts(h,6),f"Distances to the pillars add to {width} m, giving height {int(h)} m, i.e. {int(h)}.","hd_two_pillars_tan",{"kind":"two_pillars_tan","width":width,"t1":str(t1),"t2":str(t2)},audit_kind="ch1113",rng=rng)
    return cands
