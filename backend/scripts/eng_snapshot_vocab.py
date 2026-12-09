"""Snapshot local DB counts before Vocabulary import + Descriptive fixes (read-only)."""
import json, sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")
from sqlalchemy import create_engine, text
e = create_engine("postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")
SID = "ec77c1b9-6470-4b18-bcfe-8f1bb0d34631"
out = {}
with e.connect() as c:
    out["db"] = c.execute(text("select current_database()")).scalar()
    out["total_questions"] = c.execute(text("select count(*) from questions")).scalar()
    out["total_options"] = c.execute(text("select count(*) from question_options")).scalar()
    out["attempts"] = c.execute(text("select count(*) from test_attempts")).scalar()
    out["answers"] = c.execute(text("select count(*) from user_answers")).scalar()
    out["users"] = c.execute(text("select count(*) from users")).scalar()
    out["rotations"] = c.execute(text("select count(*) from user_chapter_rotations")).scalar()
    out["history"] = c.execute(text("select count(*) from user_question_history")).scalar()
    out["english_total"] = c.execute(text("select count(*) from questions q join chapters ch on ch.id=q.chapter_id where ch.subject_id=:s"), {"s": SID}).scalar()
    out["english_sections"] = c.execute(text("select count(distinct section) from questions q join chapters ch on ch.id=q.chapter_id where ch.subject_id=:s and section is not null"), {"s": SID}).scalar()
    out["maths_total"] = c.execute(text("select count(*) from questions q join chapters ch on ch.id=q.chapter_id join subjects s on s.id=ch.subject_id join exams ex on ex.id=s.exam_id where ex.slug='ssc' and s.slug='maths'")).scalar()
    out["banking_total"] = c.execute(text("select count(*) from questions q join chapters ch on ch.id=q.chapter_id join subjects s on s.id=ch.subject_id join exams ex on ex.id=s.exam_id where ex.slug like 'banking%'")).scalar()
    for i in ["406422e5-199a-4b2d-9725-c36d1241c33e","11bcbec2-ebe9-40d0-b5b7-61a0965db319","b6e6f2ef-5e36-4807-a2d1-06fe4514476b","2f33c137-0fdc-4a53-bb65-67efaf7dce01","96e54643-ba18-4dfc-8bca-216c87527187"]:
        out[i] = c.execute(text("select question_text, explanation from questions where id=:i"), {"i": i}).fetchone()
dest = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend\data\english_completion\snapshot_before_vocab_fix.json")
dest.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
print(json.dumps(out, indent=1, default=str)[:2000])
print("wrote", dest)
