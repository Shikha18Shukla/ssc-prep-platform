"""Dump existing Arithmetic Maths question texts for offline duplicate checks."""
import json
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.models import Chapter, Exam, Question, Subcategory, Subject

OUT = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend\data\pdf_completion")
OUT.mkdir(parents=True, exist_ok=True)

engine = create_engine("postgresql+psycopg://postgres@127.0.0.1:5432/ssc_prep")
with Session(engine) as db:
    subject = db.execute(
        select(Subject)
        .join(Exam, Exam.id == Subject.exam_id)
        .where(Exam.slug == "ssc", Subject.slug == "maths")
    ).scalar_one()
    category = db.execute(
        select(Subcategory).where(
            Subcategory.subject_id == subject.id,
            Subcategory.slug == "arithmetic-maths",
        )
    ).scalar_one()
    rows = db.execute(
        select(Chapter.slug, Question.id, Question.question_text, Question.difficulty)
        .join(Question, Question.chapter_id == Chapter.id)
        .where(
            Chapter.subject_id == subject.id,
            Chapter.subcategory_id == category.id,
            Question.is_active.is_(True),
        )
    ).all()

payload = [
    {
        "chapter_slug": row.slug,
        "id": str(row.id),
        "difficulty": row.difficulty.value,
        "question_text": row.question_text,
    }
    for row in rows
]
(OUT / "existing_arithmetic_texts.json").write_text(
    json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
)
print(f"WROTE {len(payload)} existing questions to {OUT / 'existing_arithmetic_texts.json'}")
