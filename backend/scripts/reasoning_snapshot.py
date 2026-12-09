import json
from pathlib import Path
from sqlalchemy import create_engine, text
e = create_engine("postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")
SID = "5d099211-9ad7-419c-a396-5b5d7a6677ed"
out = {}
with e.connect() as c:
    out["db"] = c.execute(text("select current_database()")).scalar()
    for k, q in {
        "total_questions": "select count(*) from questions",
        "total_options": "select count(*) from question_options",
        "attempts": "select count(*) from test_attempts",
        "answers": "select count(*) from user_answers",
        "users": "select count(*) from users",
        "rotations": "select count(*) from user_chapter_rotations",
        "history": "select count(*) from user_question_history",
        "reasoning_total": "select count(*) from questions q join chapters ch on ch.id=q.chapter_id where ch.subject_id=:s",
        "reasoning_active": "select count(*) from questions q join chapters ch on ch.id=q.chapter_id where ch.subject_id=:s and q.is_active",
        "reasoning_sections": "select count(distinct section) from questions q join chapters ch on ch.id=q.chapter_id where ch.subject_id=:s and section is not null",
        "maths_total": "select count(*) from questions q join chapters ch on ch.id=q.chapter_id join subjects s on s.id=ch.subject_id join exams ex on ex.id=s.exam_id where ex.slug='ssc' and s.slug='maths'",
        "english_total": "select count(*) from questions q join chapters ch on ch.id=q.chapter_id join subjects s on s.id=ch.subject_id join exams ex on ex.id=s.exam_id where ex.slug='ssc' and s.slug='english'",
        "banking_total": "select count(*) from questions q join chapters ch on ch.id=q.chapter_id join subjects s on s.id=ch.subject_id join exams ex on ex.id=s.exam_id where ex.slug like 'banking%'",
    }.items():
        out[k] = c.execute(text(q), {"s": SID}).scalar() if ":s" in q else c.execute(text(q)).scalar()
    out["per_chapter"] = {r[0]: int(r[1]) for r in c.execute(text(
        "select ch.slug, count(q.id) from chapters ch left join questions q on q.chapter_id=ch.id and q.is_active "
        "where ch.subject_id=:s group by ch.slug, ch.display_order order by ch.display_order"), {"s": SID}).fetchall()}
dest = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend\data\reasoning_completion\snapshot_before_import.json")
dest.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
print(json.dumps(out, indent=1)[:1200])
print("wrote", dest)
