"""Coverage for SSC English fixed 20/30/40 stored sections at 36s/question."""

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
from app.services.catalog_service import list_active_chapters_for_selection
from app.services.test_service import create_test, get_test_availability

BASE_TIME = datetime(2026, 5, 1, tzinfo=timezone.utc)


def _stable_uuid(label: str) -> uuid.UUID:
    return uuid.uuid5(uuid.NAMESPACE_URL, f"ssc-english-sections:{label}")


def _options(question_id: uuid.UUID) -> list[QuestionOption]:
    return [
        QuestionOption(
            id=_stable_uuid(f"option:{question_id}:{key}"),
            question_id=question_id,
            option_key=key,
            option_text=f"Option {key}",
            display_order=position,
            is_correct=key == "A",
        )
        for position, key in enumerate("ABCD", start=1)
    ]


@pytest.fixture
def english_setup(db_session: Session):
    user = User(email="ssc-english@example.com", password_hash="unused", is_active=True)
    exam = Exam(name="SSC", slug="ssc", is_active=True)
    db_session.add_all([user, exam])
    db_session.flush()
    subject = Subject(exam_id=exam.id, name="English", slug="english", is_active=True)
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


def _seed_section(db: Session, chapter: Chapter, part: int, count: int, start: int) -> int:
    difficulty = {1: Difficulty.EASY, 2: Difficulty.MEDIUM, 3: Difficulty.HARD}[part]
    section = f"ssc_english_{chapter.slug.replace('-', '_')}_part_{part}"
    questions: list[Question] = []
    options: list[QuestionOption] = []
    for index in range(count):
        question_id = _stable_uuid(f"question:{chapter.slug}:part{part}:{index}")
        questions.append(Question(
            id=question_id,
            chapter_id=chapter.id,
            question_text=f"English question {chapter.slug} part {part} number {index}",
            difficulty=difficulty,
            is_pyq=False,
            is_active=True,
            section=section,
            created_at=BASE_TIME + timedelta(seconds=start + index),
        ))
        # Distinct option texts per question so validity checks are realistic.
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


def test_ssc_english_sections_fixed_counts_and_timing(db_session: Session, english_setup):
    subject = english_setup["subject"]
    noun = _chapter(db_session, subject, "Noun", "noun", 5)
    start = 0
    start = _seed_section(db_session, noun, 1, 20, start)
    start = _seed_section(db_session, noun, 2, 30, start)
    start = _seed_section(db_session, noun, 3, 40, start)

    for part, count, seconds in ((1, 20, 720), (2, 30, 1080), (3, 40, 1440)):
        section = f"ssc_english_noun_part_{part}"
        availability = get_test_availability(
            db_session, english_setup["exam"].id, subject.id, "CHAPTER_WISE",
            noun.id, None, None, count, None, section,
        )
        assert availability == {
            "available_question_count": count,
            "allowed_question_counts": [count],
            "can_satisfy_request": True,
        }
        attempt = create_test(db_session, english_setup["user"].id, TestCreate(
            exam_id=english_setup["exam"].id,
            subject_id=subject.id,
            test_type="CHAPTER_WISE",
            chapter_id=noun.id,
            difficulty=None,
            question_count=count,
            section_filter=section,
        ))
        assert attempt.duration_seconds == seconds
        ids = _attempt_question_ids(db_session, attempt.id)
        assert len(ids) == count
        questions = db_session.execute(
            select(Question).where(Question.id.in_(ids))
        ).scalars().all()
        assert all(q.section == section for q in questions)
        assert all(q.is_pyq is False for q in questions)

    # No extra question rows were created by section tests.
    assert db_session.execute(select(func.count(Question.id))).scalar_one() == 90


def test_ssc_english_section_rejects_wrong_chapter_and_shortfall(
    db_session: Session, english_setup
):
    subject = english_setup["subject"]
    noun = _chapter(db_session, subject, "Noun", "noun", 5)
    pronoun = _chapter(db_session, subject, "Pronoun", "pronoun", 6)
    _seed_section(db_session, noun, 1, 20, 0)
    _seed_section(db_session, noun, 2, 10, 100)  # Section 2 short of 30

    with pytest.raises(HTTPException) as wrong_chapter:
        create_test(db_session, english_setup["user"].id, TestCreate(
            exam_id=english_setup["exam"].id,
            subject_id=subject.id,
            test_type="CHAPTER_WISE",
            chapter_id=pronoun.id,
            difficulty=None,
            question_count=20,
            section_filter="ssc_english_noun_part_1",
        ))
    assert wrong_chapter.value.status_code == 422

    with pytest.raises(HTTPException) as shortfall:
        create_test(db_session, english_setup["user"].id, TestCreate(
            exam_id=english_setup["exam"].id,
            subject_id=subject.id,
            test_type="CHAPTER_WISE",
            chapter_id=noun.id,
            difficulty=None,
            question_count=30,
            section_filter="ssc_english_noun_part_2",
        ))
    assert shortfall.value.status_code == 409


def test_hidden_english_chapter_is_excluded_from_catalogue(db_session: Session, english_setup):
    subject = english_setup["subject"]
    intro = _chapter(db_session, subject, "Introduction", "introduction", 1)
    intro.is_active = False
    noun = _chapter(db_session, subject, "Noun", "noun", 2)
    db_session.commit()

    chapters = list_active_chapters_for_selection(db_session, subject.id)
    assert chapters is not None
    assert [c.slug for c in chapters] == ["noun"]
