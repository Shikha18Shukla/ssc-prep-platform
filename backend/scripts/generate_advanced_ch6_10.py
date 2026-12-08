"""Select 70/chapter/difficulty for Ch6-10 passing validation+dedup vs ALL existing (33,314)."""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
SCRIPTS=Path(__file__).resolve().parent; BASE=SCRIPTS.parent
sys.path.insert(0,str(SCRIPTS))
from arithmetic_completion_validate import Registry, validate_question
from adv_gen_number_system import number_system_candidates
from adv_gen_simplification import simple_candidates
from adv_gen_hcf_lcm import hcf_lcm_candidates
from adv_gen_algebra import algebra_candidates
from adv_gen_quadratic import quadratic_candidates
from adv_gen_fill610 import fill610_candidates
OUT=BASE/"data"/"advanced_completion"; OUT.mkdir(parents=True,exist_ok=True)
CHAPTERS=["number-system","simplification","hcf-and-lcm","algebra","quadratic-equations"]
DIFFS=["EASY","MEDIUM","HARD"]; QUOTA=70
def main():
    existing=json.loads((OUT/"existing_all_texts_ch6_10.json").read_text(encoding="utf-8"))
    print(f"existing texts: {len(existing)}",flush=True)
    registry=Registry(existing,semantic_threshold=0.93)
    print("registry built",flush=True)
    all_cands=[]
    for fn,name in [(number_system_candidates,"ns"),(simple_candidates,"simp"),(hcf_lcm_candidates,"hcf"),(algebra_candidates,"alg"),(quadratic_candidates,"quad"),(fill610_candidates,"fill610")]:
        got=fn(); print(f"{name}: {len(got)} candidates {dict(Counter(r['difficulty'] for r in got))}",flush=True); all_cands.extend(got)
    groups=defaultdict(lambda: defaultdict(list))
    for r in all_cands: groups[(r["chapter_slug"],r["difficulty"])][r["_family"]].append(r)
    selected=[]; exclusions=[]; deficits=[]
    for ch in CHAPTERS:
        for diff in DIFFS:
            fam_map=groups.get((ch,diff),{}); queues={fam:list(rows) for fam,rows in fam_map.items()}; picked=0
            while picked<QUOTA:
                progress=False
                for fam in list(queues.keys()):
                    if picked>=QUOTA: break
                    q=queues[fam]; checked=0
                    while q and checked<1:
                        row=q.pop(0); checked+=1
                        issues=validate_question(ch,diff,row["question_text"],row["options"][row["correct_option"]],[row["options"][k] for k in "ABCD"],row["explanation"],registry)
                        if issues:
                            exclusions.append({"chapter":ch,"difficulty":diff,"family":fam,"reason":issues[0].code,"detail":[f"{i.code}:{getattr(i,'detail','')}" for i in issues],"text":row["question_text"][:220]}); progress=True; continue
                        selected.append(row); registry.add(row["question_text"]); picked+=1; progress=True
                if not progress or all(not q for q in queues.values()): break
            print(f"{ch}/{diff}: selected {picked}/{QUOTA} (families={len(fam_map)})",flush=True)
            if picked<QUOTA: deficits.append((ch,diff,picked))
    (OUT/"generated_advanced_ch6_10.json").write_text(json.dumps(selected,ensure_ascii=False,indent=1),encoding="utf-8")
    (OUT/"duplicate_audit_ch6_10.json").write_text(json.dumps({"exclusions":exclusions,"summary":dict(Counter(e["reason"] for e in exclusions)),"deficits":deficits,"selected":len(selected)},ensure_ascii=False,indent=1),encoding="utf-8")
    report={"selected_by":{f"{k[0]}/{k[1]}":v for k,v in sorted(Counter((r["chapter_slug"],r["difficulty"]) for r in selected).items())},
            "candidates_by":{f"{k[0]}/{k[1]}":v for k,v in sorted(Counter((r["chapter_slug"],r["difficulty"]) for r in all_cands).items())},
            "exclusions_by_reason":dict(Counter(e["reason"] for e in exclusions)),"deficits":deficits,
            "families_selected":{f"{k[0]}/{k[1]}":dict(Counter(r["_family"] for r in selected if r["chapter_slug"]==k[0] and r["difficulty"]==k[1])) for k in [(c,d) for c in CHAPTERS for d in DIFFS]}}
    (OUT/"generation_report_ch6_10.json").write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding="utf-8")
    print("SELECTED",len(selected)); print("EXCLUSIONS",dict(Counter(e["reason"] for e in exclusions))); print("DEFICITS",deficits)
    return 1 if deficits else 0
if __name__=="__main__": raise SystemExit(main())
