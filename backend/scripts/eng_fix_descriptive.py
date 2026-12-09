"""Fix the five ambiguous Descriptive letter-format questions identified in ENGLISH_CRITICAL_AUDIT.md.

Preserves question IDs, options and correct answers. Only stem + explanation are
rewritten to state the explicit traditional-format rule that makes exactly one
option correct (unnamed 'Sir/Madam' salutation -> 'Yours faithfully';
named recipient -> 'Yours sincerely'; plain designation salutation -> 'Sir/Madam').

Dry-run by default. --apply patches DB (by exact ID, in one transaction) and
generated_eng.json (by old question_text). Idempotent: already-fixed rows are
reported and skipped.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")
sys.path.insert(0, str(BACKEND))
from sqlalchemy import create_engine, text  # noqa: E402

FIXES = {
    "406422e5-199a-4b2d-9725-c36d1241c33e": {
        "old": "Pooja drafts a application to a principal whose name is unknown in the district office. Which salutation is most suitable?",
        "new_text": "Pooja drafts an application to a principal whose name is unknown in the district office. Under the textbook format in which an unnamed recipient is saluted only by the plain designation Sir/Madam, with no added honorific word, which salutation is most suitable?",
        "new_expl": "Under the stated textbook format, an unnamed recipient is addressed by the plain designation Sir/Madam, without an added honorific; Dear Brother and Dearest friend are personal salutations. Answer: Sir/Madam.",
        "answer": "Sir/Madam",
    },
    "11bcbec2-ebe9-40d0-b5b7-61a0965db319": {
        "old": "Jaya drafts a complaint letter to an unknown manager in the school office. Which subscription is most suitable?",
        "new_text": "Jaya drafts a complaint letter to an unknown manager in the school office. In the traditional British letter format, a letter saluted Sir/Madam because the recipient's name is unknown closes with which subscription?",
        "new_expl": "In the traditional British format, an unnamed recipient saluted Sir/Madam is closed with Yours faithfully; Yours sincerely is used when the recipient is addressed by name. Answer: Yours faithfully.",
        "answer": "Yours faithfully",
    },
    "b6e6f2ef-5e36-4807-a2d1-06fe4514476b": {
        "old": "Advanced letter practice: Ritu drafts a formal letter to a known recipient addressed by name in the school office. Which subscription is most suitable?",
        "new_text": "Advanced letter practice: Ritu drafts a formal letter to a known recipient addressed by name in the school office. In the traditional British letter format, a recipient addressed by name closes with which subscription?",
        "new_expl": "In the traditional British format, a recipient addressed by name is closed with Yours sincerely; Yours faithfully is reserved for an unnamed recipient saluted Sir/Madam. Answer: Yours sincerely.",
        "answer": "Yours sincerely",
    },
    "2f33c137-0fdc-4a53-bb65-67efaf7dce01": {
        "old": "Advanced letter practice: Sneha drafts a formal letter to a named officer in the district office. Which subscription is most suitable?",
        "new_text": "Advanced letter practice: Sneha drafts a formal letter to a named officer in the district office. In the traditional British letter format, a named recipient closes with which subscription?",
        "new_expl": "In the traditional British format, a named recipient is closed with Yours sincerely; Yours faithfully is reserved for an unnamed recipient saluted Sir/Madam. Answer: Yours sincerely.",
        "answer": "Yours sincerely",
    },
    "96e54643-ba18-4dfc-8bca-216c87527187": {
        "old": "Advanced letter practice: Vikas drafts a formal letter to an unknown officer in the college office. Which subscription is most suitable?",
        "new_text": "Advanced letter practice: Vikas drafts a formal letter to an unknown officer in the college office. In the traditional British letter format, a letter saluted Sir/Madam because the officer's name is unknown closes with which subscription?",
        "new_expl": "In the traditional British format, an unnamed officer saluted Sir/Madam is closed with Yours faithfully; Yours sincerely is used when the recipient is addressed by name. Answer: Yours faithfully.",
        "answer": "Yours faithfully",
    },
}


def main() -> int:
    apply_now = "--apply" in sys.argv
    engine = create_engine("postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")
    planned = done = already = 0
    with engine.begin() as c:
        for qid, fx in FIXES.items():
            row = c.execute(text("select question_text, explanation from questions where id=:i"), {"i": qid}).fetchone()
            assert row is not None, qid
            if row.question_text == fx["new_text"]:
                already += 1
                print(f"ALREADY_FIXED {qid}")
                continue
            assert row.question_text == fx["old"], (qid, row.question_text[:80])
            planned += 1
            print(f"{'APPLY' if apply_now else 'DRY'} UPDATE {qid} answer={fx['answer']}")
            print("  OLD:", fx["old"])
            print("  NEW:", fx["new_text"])
            if apply_now:
                r = c.execute(text("update questions set question_text=:t, explanation=:e where id=:i"),
                              {"t": fx["new_text"], "e": fx["new_expl"], "i": qid})
                assert r.rowcount == 1
                done += 1
    if apply_now and done:
        # Patch generated artifact by old text (keeps 1:1 reproducibility for audit matching)
        path = BACKEND / "data" / "english_completion" / "generated_eng.json"
        rows = json.loads(path.read_text(encoding="utf-8"))
        by_old = {fx["old"]: fx for fx in FIXES.values()}
        patched = 0
        for g in rows:
            fx = by_old.get(g["question_text"])
            if fx:
                g["question_text"] = fx["new_text"]
                g["explanation"] = fx["new_expl"]
                g["_params"]["explicit_rule"] = "british_traditional_named_vs_unnamed"
                # correct_option/options untouched: answer text unchanged
                assert g["options"][g["correct_option"]] == fx["answer"]
                patched += 1
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"patched generated_eng.json entries: {patched}")
    print(f"planned={planned} applied={done} already_fixed={already} dry_run={not apply_now}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
