import sys
from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import Session

sys.path.insert(0, "C:/Users/shikh/Desktop/ssc-prep-platform/backend")

from app.models.subject import Subject
from app.models.chapter import Chapter
from app.models.question import Question

engine = create_engine("postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")

TARGETS = ["simple-interest", "compound-interest", "ratio-and-proportion", "partnership", "average"]

with Session(engine) as session:
    subjects = session.execute(select(Subject).where(Subject.slug == "maths")).scalars().all()
    subject_id = subjects[0].id
    chapters = session.execute(
        select(Chapter).where(
            Chapter.subject_id == subject_id,
            Chapter.slug.in_(TARGETS),
        )
    ).scalars().all()
    for ch in chapters:
        rows = session.execute(
            select(Question.difficulty, func.count(Question.id)).where(
                Question.chapter_id == ch.id,
                Question.is_active == True,
                Question.is_pyq == False,
            ).group_by(Question.difficulty)
        ).all()
        total = sum(r[1] for r in rows)
        print(f"{ch.slug}: total_active_non_pyq={total}")
        for d, c in sorted(rows, key=lambda r: r[0]):
            print(f"   {d}: {c}")
    # PYQ counts for these chapters
    for ch in chapters:
        n = session.execute(
            select(func.count(Question.id)).where(
                Question.chapter_id == ch.id,
                Question.is_active == True,
                Question.is_pyq == True,
            )
        ).scalar()
        if n:
            print(f"   {ch.slug}: PYQ={n}")
