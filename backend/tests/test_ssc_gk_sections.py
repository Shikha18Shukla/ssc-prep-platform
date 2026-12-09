"""Coverage for SSC GK/GS fixed 20/30/40 stored sections at 36s/question."""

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
    Subcategory,
    Subject,
    TestQuestion as QuestionAttemptLink,
    User,
)
from app.schemas.tests import TestCreate
from app.services.test_service import create_test, get_test_availability

BASE_TIME = datetime(2026, 5, 1, tzinfo=timezone.utc)


def _stable_uuid(label: str) -> uuid.UUID:
    return uuid.uuid5(uuid.NAMESPACE_URL, f"ssc-gk-sections:{label}")


@pytest.fixture
def gk_setup(db_session: Session):
    user = User(email="ssc-gk-sections@example.com", password_hash="unused", is_active=True)
    exam = Exam(name="SSC", slug="ssc", is_active=True)
    db_session.add_all([user, exam])
    db_session.flush()
    subject = Subject(exam_id=exam.id, name="GK / GS", slug="gk-gs", is_active=True)
    db_session.add(subject)
    db_session.flush()
    subcategory = Subcategory(subject_id=subject.id, name="Science", slug="science", is_active=True)
    db_session.add(subcategory)
    db_session.flush()
    return {"user": user, "exam": exam, "subject": subject, "subcategory": subcategory}


def _chapter(db: Session, setup, name: str, slug: str, order: int) -> Chapter:
    chapter = Chapter(
        subject_id=setup["subject"].id,
        subcategory_id=setup["subcategory"].id,
        name=name,
        slug=slug,
        display_order=order,
        is_active=True,
    )
    db.add(chapter)
    db.flush()
    return chapter


def _seed_section(db: Session, setup, chapter: Chapter, part: int, count: int, start: int, is_pyq: bool = False) -> int:
    section = f"ssc_gk_{setup['subcategory'].slug}_{chapter.slug.replace('-', '_')}_part_{part}"
    questions, options = [], []
    for index in range(count):
        qid = _stable_uuid(f"question:{chapter.slug}:part{part}:{index}:pyq={is_pyq}")
        questions.append(Question(
            id=qid,
            chapter_id=chapter.id,
            question_text=f"GK question {chapter.slug} part {part} number {index} pyq={is_pyq}",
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
                id=_stable_uuid(f"option:{qid}:{key}"),
                question_id=qid,
                option_key=key,
                option_text=f"Option {key} for item {index}",
                display_order=position,
                is_correct=key == "A",
            ))
    db.bulk_save_objects(questions)
    db.bulk_save_objects(options)
    db.commit()
    return start + count


def _attempt_question_ids(db: Session, attempt_id: uuid.UUID):
    return list(db.execute(
        select(QuestionAttemptLink.question_id)
        .where(QuestionAttemptLink.test_attempt_id == attempt_id)
        .order_by(QuestionAttemptLink.question_order)
    ).scalars().all())


def test_ssc_gk_sections_fixed_counts_timing_and_pyq_mix(db_session: Session, gk_setup):
    cell = _chapter(db_session, gk_setup, "Cell", "cell", 1)
    start = 0
    start = _seed_section(db_session, gk_setup, cell, 1, 20, start)
    start = _seed_section(db_session, gk_setup, cell, 2, 30, start)
    start = _seed_section(db_session, gk_setup, cell, 3, 40, start)
    # Verified PYQs may live inside the normal sections (no separate PYQ mode).
    _seed_section(db_session, gk_setup, cell, 1, 5, start, is_pyq=True)

    for part, count, seconds in ((1, 20, 720), (2, 30, 1080), (3, 40, 1440)):
        section = f"ssc_gk_science_cell_part_{part}"
        availability = get_test_availability(
            db_session, gk_setup["exam"].id, gk_setup["subject"].id, "CHAPTER_WISE",
            cell.id, gk_setup["subcategory"].id, None, count, None, section,
        )
        assert availability == {
            "available_question_count": 25 if part == 1 else count,
            "allowed_question_counts": [count],
            "can_satisfy_request": True,
        }
        attempt = create_test(db_session, gk_setup["user"].id, TestCreate(
            exam_id=gk_setup["exam"].id,
            subject_id=gk_setup["subject"].id,
            test_type="CHAPTER_WISE",
            subcategory_id=gk_setup["subcategory"].id,
            chapter_id=cell.id,
            difficulty=None,
            question_count=count,
            section_filter=section,
        ))
        assert attempt.duration_seconds == seconds
        assert attempt.is_pyq is False
        ids = _attempt_question_ids(db_session, attempt.id)
        assert len(ids) == count and len(set(ids)) == count
        questions = db_session.execute(select(Question).where(Question.id.in_(ids))).scalars().all()
        assert all(q.section == section for q in questions)

    assert db_session.execute(select(func.count(Question.id))).scalar_one() == 95


def test_ssc_gk_section_rejects_pyq_mode_wrong_chapter_and_shortfall(db_session: Session, gk_setup):
    cell = _chapter(db_session, gk_setup, "Cell", "cell", 1)
    tissue = _chapter(db_session, gk_setup, "Tissues", "tissues", 14)
    _seed_section(db_session, gk_setup, cell, 1, 20, 0)
    _seed_section(db_session, gk_setup, cell, 3, 5, 100)

    with pytest.raises(HTTPException) as wrong_chapter:
        create_test(db_session, gk_setup["user"].id, TestCreate(
            exam_id=gk_setup["exam"].id, subject_id=gk_setup["subject"].id,
            test_type="CHAPTER_WISE", subcategory_id=gk_setup["subcategory"].id,
            chapter_id=tissue.id, difficulty=None, question_count=20,
            section_filter="ssc_gk_science_cell_part_1",
        ))
    assert wrong_chapter.value.status_code == 422

    with pytest.raises(HTTPException) as pyq_mode:
        create_test(db_session, gk_setup["user"].id, TestCreate(
            exam_id=gk_setup["exam"].id, subject_id=gk_setup["subject"].id,
            test_type="CHAPTER_WISE", subcategory_id=gk_setup["subcategory"].id,
            chapter_id=cell.id, difficulty="PYQ", question_count=20,
            section_filter="ssc_gk_science_cell_part_1",
        ))
    assert pyq_mode.value.status_code == 422

    with pytest.raises(HTTPException) as shortfall:
        create_test(db_session, gk_setup["user"].id, TestCreate(
            exam_id=gk_setup["exam"].id, subject_id=gk_setup["subject"].id,
            test_type="CHAPTER_WISE", subcategory_id=gk_setup["subcategory"].id,
            chapter_id=cell.id, difficulty=None, question_count=40,
            section_filter="ssc_gk_science_cell_part_3",
        ))
    assert shortfall.value.status_code == 409

    availability = get_test_availability(
        db_session, gk_setup["exam"].id, gk_setup["subject"].id, "CHAPTER_WISE",
        cell.id, gk_setup["subcategory"].id, None, 40, None, "ssc_gk_science_cell_part_3",
    )
    assert availability["available_question_count"] == 5
    assert availability["allowed_question_counts"] == []
    assert availability["can_satisfy_request"] is False
