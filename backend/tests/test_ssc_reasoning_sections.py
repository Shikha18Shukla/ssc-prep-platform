"""Coverage for SSC Reasoning fixed 10/20/30/40 stored sections at 36s/question."""

from datetime import datetime, timedelta, timezone
import uuid

import pytest
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    Chapter,
    Difficulty,
    Exam,
    Question,
    QuestionOption,
    Subject,
    TestQuestion as QuestionAttemptLink,
    User,
)
from app.schemas.tests import TestCreate
from app.services.test_service import create_test, get_test_availability

BASE_TIME = datetime(2026, 5, 1, tzinfo=timezone.utc)


def _stable_uuid(label: str) -> uuid.UUID:
    return uuid.uuid5(uuid.NAMESPACE_URL, f"ssc-reasoning-sections:{label}")


@pytest.fixture
def reasoning_setup(db_session: Session):
    user = User(email="ssc-reasoning@example.com", password_hash="unused", is_active=True)
    exam = Exam(name="SSC", slug="ssc", is_active=True)
    db_session.add_all([user, exam])
    db_session.flush()
    subject = Subject(exam_id=exam.id, name="Reasoning", slug="reasoning", is_active=True)
    db_session.add(subject)
    db_session.flush()
    return {"user": user, "exam": exam, "subject": subject}


def _chapter(db: Session, subject: Subject, name: str, slug: str, order: int) -> Chapter:
    chapter = Chapter(
        subject_id=subject.id,
        subcategory_id=None,
        name=name,
        slug=slug,
        display_order=order,
        is_active=True,
    )
    db.add(chapter)
    db.flush()
    return chapter


def _seed_section(db: Session, chapter: Chapter, part: int, count: int, start: int, is_pyq: bool = False) -> int:
    section = f"ssc_reasoning_{chapter.slug.replace('-', '_')}_part_{part}"
    questions: list[Question] = []
    options: list[QuestionOption] = []
    for index in range(count):
        question_id = _stable_uuid(f"question:{chapter.slug}:part{part}:{index}:pyq={is_pyq}")
        questions.append(Question(
            id=question_id,
            chapter_id=chapter.id,
            question_text=f"Reasoning question {chapter.slug} part {part} number {index} pyq={is_pyq}",
            difficulty=Difficulty.EASY,
            is_pyq=is_pyq,
            pyq_year=2020 if is_pyq else None,
            pyq_exam_name="SSC CGL" if is_pyq else None,
            is_active=True,
            section=section,
            created_at=BASE_TIME + timedelta(seconds=start + index),
        ))
        for position, key in enumerate("ABCD", start=1):
            options.append(QuestionOption(
                id=_stable_uuid(f"option:{question_id}:{key}"),
                question_id=question_id,
                option_key=key,
                option_text=f"Option {key} for item {index}",
                display_order=position,
                is_correct=key == "A",
            ))
    db.bulk_save_objects(questions)
    db.bulk_save_objects(options)
    db.commit()
    return start + count


def _attempt_question_ids(db: Session, attempt_id: uuid.UUID) -> list[uuid.UUID]:
    return list(
        db.execute(
            select(QuestionAttemptLink.question_id)
            .where(QuestionAttemptLink.test_attempt_id == attempt_id)
            .order_by(QuestionAttemptLink.question_order)
        ).scalars().all()
    )


def test_ssc_reasoning_sections_fixed_counts_and_timing(db_session: Session, reasoning_setup):
    subject = reasoning_setup["subject"]
    dice = _chapter(db_session, subject, "Dice", "dice", 8)
    start = 0
    start = _seed_section(db_session, dice, 1, 10, start)
    start = _seed_section(db_session, dice, 2, 20, start)
    start = _seed_section(db_session, dice, 3, 30, start)
    start = _seed_section(db_session, dice, 4, 40, start)
    # Historical PYQ rows in the same section must not leak into practice sections.
    _seed_section(db_session, dice, 1, 5, start, is_pyq=True)

    for part, count, seconds in ((1, 10, 360), (2, 20, 720), (3, 30, 1080), (4, 40, 1440)):
        section = f"ssc_reasoning_dice_part_{part}"
        availability = get_test_availability(
            db_session, reasoning_setup["exam"].id, subject.id, "CHAPTER_WISE",
            dice.id, None, None, count, None, section,
        )
        assert availability == {
            "available_question_count": count,
            "allowed_question_counts": [count],
            "can_satisfy_request": True,
        }
        attempt = create_test(db_session, reasoning_setup["user"].id, TestCreate(
            exam_id=reasoning_setup["exam"].id,
            subject_id=subject.id,
            test_type="CHAPTER_WISE",
            chapter_id=dice.id,
            difficulty=None,
            question_count=count,
            section_filter=section,
        ))
        assert attempt.duration_seconds == seconds
        assert attempt.is_pyq is False
        ids = _attempt_question_ids(db_session, attempt.id)
        assert len(ids) == count
        questions = db_session.execute(
            select(Question).where(Question.id.in_(ids))
        ).scalars().all()
        assert all(q.section == section for q in questions)
        assert all(q.is_pyq is False for q in questions)

    assert db_session.execute(select(func.count(Question.id))).scalar_one() == 105


def test_ssc_reasoning_section_rejects_wrong_chapter_pyq_mode_and_shortfall(
    db_session: Session, reasoning_setup
):
    subject = reasoning_setup["subject"]
    dice = _chapter(db_session, subject, "Dice", "dice", 8)
    series = _chapter(db_session, subject, "Series", "series", 6)
    _seed_section(db_session, dice, 1, 10, 0)
    _seed_section(db_session, dice, 4, 5, 100)

    with pytest.raises(HTTPException) as wrong_chapter:
        create_test(db_session, reasoning_setup["user"].id, TestCreate(
            exam_id=reasoning_setup["exam"].id,
            subject_id=subject.id,
            test_type="CHAPTER_WISE",
            chapter_id=series.id,
            difficulty=None,
            question_count=10,
            section_filter="ssc_reasoning_dice_part_1",
        ))
    assert wrong_chapter.value.status_code == 422

    with pytest.raises(HTTPException) as pyq_mode:
        create_test(db_session, reasoning_setup["user"].id, TestCreate(
            exam_id=reasoning_setup["exam"].id,
            subject_id=subject.id,
            test_type="CHAPTER_WISE",
            chapter_id=dice.id,
            difficulty="PYQ",
            question_count=10,
            section_filter="ssc_reasoning_dice_part_1",
        ))
    assert pyq_mode.value.status_code == 422

    with pytest.raises(HTTPException) as shortfall:
        create_test(db_session, reasoning_setup["user"].id, TestCreate(
            exam_id=reasoning_setup["exam"].id,
            subject_id=subject.id,
            test_type="CHAPTER_WISE",
            chapter_id=dice.id,
            difficulty=None,
            question_count=40,
            section_filter="ssc_reasoning_dice_part_4",
        ))
    assert shortfall.value.status_code == 409
