"""Contextualize isolated-recall Part-1 items flagged by the difficulty audit.

Stem-only rewrites (options/correct answers unchanged, IDs preserved):
- noun_kind (20): word now appears in a sentence; identify its kind in that sentence.
- verb_form past (10): blank in a past-time sentence.
- degree comparative (10): blank in a than-sentence.
Dry-run by default; --apply updates DB (matched by old text within chapter) and generated_eng.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")
sys.path.insert(0, str(BACKEND))
from sqlalchemy import create_engine, text  # noqa: E402

NOUN_SENT = {
    "Delhi": "Our train reached Delhi late at night.",
    "India": "The award made India proud at the ceremony.",
    "Ganga": "Pilgrims bathed in the Ganga at dawn.",
    "Shakespeare": "Students read Shakespeare in the library period.",
    "teacher": "The teacher explained the sum patiently to the class.",
    "river": "The river flooded the fields in July.",
    "village": "Every village in the district got a new library.",
    "doctor": "The doctor examined the patient carefully.",
    "army": "The army guarded the border throughout the winter.",
    "team": "The team celebrated its victory in the final match.",
    "committee": "The committee approved the new timetable today.",
    "flock": "A flock of sheep crossed the narrow lane.",
    "iron": "The school gate is made of iron.",
    "gold": "She wore a ring made of gold.",
    "wood": "This chair is made of polished wood.",
    "cotton": "This shirt is made of pure cotton.",
    "honesty": "His honesty won him the trust of everyone.",
    "courage": "Her courage inspired the whole class.",
    "kindness": "The kindness of strangers helped the tired travellers.",
    "freedom": "The people demanded freedom of speech.",
}
VERB_PAST_SENT = {
    "go": "Yesterday, Meera ___ to school by bus.", "write": "Last night, he ___ a letter to his friend.",
    "read": "She ___ the story quietly in the evening.", "eat": "The children ___ their lunch in the park.",
    "drink": "He ___ a glass of water after the match.", "speak": "The teacher ___ to the class for ten minutes.",
    "teach": "My father ___ mathematics at the local school.", "buy": "They ___ new notebooks yesterday.",
    "bring": "Please ___ your umbrella; it is raining.", "think": "I ___ that the plan would succeed.",
}
# 'bring'/'teach' templates above use present cues; fix with past-specific sentences below
VERB_PAST_SENT.update({
    "teach": "Last year, my father ___ mathematics at the local school.",
    "bring": "She ___ her umbrella because it was raining.",
})
DEGREE_SENT = {
    "tall": "Rani is ___ than her elder sister.", "heavy": "This bag is ___ than that one.",
    "happy": "He felt ___ after hearing the good news.", "big": "An elephant is ___ than a horse.",
    "cold": "Today is ___ than yesterday.", "bright": "The sun is ___ at noon than in the morning.",
    "easy": "This sum is ___ than the previous one.", "busy": "The market is ___ on Sunday than on weekdays.",
    "strong": "This rope is ___ than that rope.", "young": "The puppy is ___ than the adult dog.",
}


def build_replacements(rows):
    reps = {}  # old_text -> (new_text, new_expl or None)
    for r in rows:
        p = r["_params"]; kind = p.get("kind"); part = r["_part"]
        if part != 1:
            continue
        if kind == "noun_kind" and p["word"] in NOUN_SENT:
            sent = NOUN_SENT[p["word"]]
            # extract setter name from old stem start if present
            new = f'In the sentence "{sent}" the word "{p["word"]}" is used. Which kind of noun is it in this sentence?'
            reps[r["question_text"]] = (new, None, r["chapter_slug"])
        elif kind == "verb_form" and p.get("form") == "past" and p["word"] in VERB_PAST_SENT:
            new = f'Choose the correct past tense form to fill in the blank: "{VERB_PAST_SENT[p["word"]]}"?'
            reps[r["question_text"]] = (new, None, r["chapter_slug"])
        elif kind == "degree" and p.get("degree") == "comparative" and p["word"] in DEGREE_SENT:
            new = f'Choose the correct comparative form to fill in the blank: "{DEGREE_SENT[p["word"]]}"?'
            reps[r["question_text"]] = (new, None, r["chapter_slug"])
    return reps


def main() -> int:
    apply_now = "--apply" in sys.argv
    path = BACKEND / "data" / "english_completion" / "generated_eng.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    reps = build_replacements(rows)
    print(f"planned replacements: {len(reps)} (dry_run={not apply_now})")
    for old, (new, _e, slug) in list(reps.items())[:5]:
        print(" ", slug, "|", old[:80], "->", new[:100])
    if not apply_now:
        return 0
    engine = create_engine("postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")
    updated = 0
    with engine.begin() as c:
        for row in rows:
            hit = reps.get(row["question_text"])
            if not hit:
                # already-applied check: new text present
                continue
            new, _e, slug = hit
            r = c.execute(text(
                "update questions set question_text=:t where question_text=:o and chapter_id in "
                "(select id from chapters where subject_id='ec77c1b9-6470-4b18-bcfe-8f1bb0d34631' and slug=:s)"),
                {"t": new, "o": row["question_text"], "s": slug})
            assert r.rowcount == 1, (slug, row["question_text"][:60], r.rowcount)
            updated += 1
            row["question_text"] = new
            row["_params"]["contextualized"] = "difficulty_audit_fix"
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"db updates: {updated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
