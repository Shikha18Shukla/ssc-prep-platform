"""Coverage for the SSC Maths category and virtual section architecture."""

from datetime import datetime, timedelta, timezone
import uuid

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.security import create_access_token
from app.models import (
    Chapter,
    Difficulty,
    Exam,
    Question,
    QuestionOption,
    Subject,
    Subcategory,
    TestQuestion as QuestionAttemptLink,
    User,
)
from app.schemas.tests import TestCreate
from app.services import ssc_maths_practice
from app.services.ssc_maths_practice import (
    CATEGORY_BY_KEY,
    CHAPTER_BY_KEY,
    SSC_MATHS_CATEGORIES,
    SSC_MATHS_CHAPTERS,
    ordered_pool,
)
from app.services.test_service import create_test, get_test_availability

BASE_TIME = datetime(2026, 5, 1, tzinfo=timezone.utc)


def _stable_uuid(label: str) -> uuid.UUID:
    return uuid.uuid5(uuid.NAMESPACE_URL, f"ssc-maths-sections:{label}")


def _options(question_id: uuid.UUID, label: str) -> list[QuestionOption]:
    return [
        QuestionOption(
            id=_stable_uuid(f"option:{question_id}:{key}"),
            question_id=question_id,
            option_key=key,
            option_text=f"Option {key} for {label}",
            display_order=position,
            is_correct=key == "A",
        )
        for position, key in enumerate("ABCD", start=1)
    ]


@pytest.fixture
def ssc_setup(db_session: Session):
    user = User(email="ssc-maths@example.com", password_hash="unused", is_active=True)
    exam = Exam(name="SSC", slug="ssc", is_active=True)
    db_session.add_all([user, exam])
    db_session.flush()
    subject = Subject(exam_id=exam.id, name="Maths", slug="maths", is_active=True)
    db_session.add(subject)
    db_session.flush()
    arithmetic = Subcategory(
        subject_id=subject.id,
        name="Arithmetic Maths",
        slug="arithmetic-maths",
        is_active=True,
        display_order=1,
    )
    advanced = Subcategory(
        subject_id=subject.id,
        name="Advanced Maths",
        slug="advanced-maths",
        is_active=True,
        display_order=2,
    )
    db_session.add_all([arithmetic, advanced])
    db_session.flush()
    return {
        "user": user,
        "exam": exam,
        "subject": subject,
        "category": arithmetic,
        "advanced_category": advanced,
        "headers": {"Authorization": f"Bearer {create_access_token(user.id)}"},
    }


def _chapter(
    db: Session,
    subject: Subject,
    name: str,
    slug: str,
    order: int,
    category: Subcategory | None = None,
) -> Chapter:
    if category is None:
        category = db.scalar(
            select(Subcategory).where(
                Subcategory.subject_id == subject.id,
                Subcategory.slug == "arithmetic-maths",
            )
        )
    chapter = Chapter(
        subject_id=subject.id,
        subcategory_id=category.id if category else None,
        name=name,
        slug=slug,
        display_order=order,
        is_active=True,
    )
    db.add(chapter)
    db.flush()
    return chapter


def _seed(
    db: Session,
    chapter: Chapter,
    difficulty: Difficulty,
    count: int,
    label: str,
    *,
    is_pyq: bool = False,
    start: int = 0,
) -> tuple[list[uuid.UUID], int]:
    questions: list[Question] = []
    options: list[QuestionOption] = []
    ids: list[uuid.UUID] = []
    for index in range(count):
        question_id = _stable_uuid(f"question:{label}:{difficulty.value}:{index}")
        question_label = f"{label}:{difficulty.value}:{index}"
        questions.append(Question(
            id=question_id,
            chapter_id=chapter.id,
            question_text=f"Question {question_label}",
            difficulty=difficulty,
            is_pyq=is_pyq,
            is_active=True,
            created_at=BASE_TIME + timedelta(seconds=start + index),
        ))
        options.extend(_options(question_id, question_label))
        ids.append(question_id)
    db.bulk_save_objects(questions)
    db.bulk_save_objects(options)
    db.commit()
    return ids, start + count


def _attempt_question_ids(db: Session, attempt_id: uuid.UUID) -> list[uuid.UUID]:
    return list(
        db.execute(
            select(QuestionAttemptLink.question_id)
            .where(QuestionAttemptLink.test_attempt_id == attempt_id)
            .order_by(QuestionAttemptLink.question_order)
        ).scalars().all()
    )


def test_catalog_exposes_both_categories_with_honest_section_counts(
    client: TestClient, db_session: Session, ssc_setup
):
    subject = ssc_setup["subject"]
    percentage = _chapter(db_session, subject, "Percentage", "percentage", 1)
    mixture = _chapter(db_session, subject, "Mixture", "mixture", 10)
    alligation = _chapter(db_session, subject, "Alligation", "alligation", 11)
    geometry = _chapter(
        db_session, subject, "Geometry", "geometry", 1,
        category=ssc_setup["advanced_category"],
    )

    start = 0
    for difficulty in (Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD):
        _, start = _seed(db_session, percentage, difficulty, 30, "percentage", start=start)
    # PYQs stay in the bank but are not part of regular SSC Maths sections.
    _, start = _seed(
        db_session, percentage, Difficulty.HARD, 3, "percentage-pyq",
        is_pyq=True, start=start,
    )
    for chapter in (mixture, alligation):
        for difficulty in (Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD):
            _, start = _seed(
                db_session, chapter, difficulty, 5, chapter.slug, start=start
            )
    for difficulty in (Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD):
        _, start = _seed(
            db_session, geometry, difficulty, 30, "geometry", start=start
        )

    response = client.get(
        f"/api/exams/subjects/{subject.id}/ssc-maths-practice",
        headers=ssc_setup["headers"],
    )
    assert response.status_code == 200, response.text
    body = response.json()

    assert [category["name"] for category in body["categories"]] == [
        "Arithmetic Maths", "Advanced Maths",
    ]
    arithmetic, advanced = body["categories"]
    assert arithmetic["chapter_count"] == 17
    assert len(arithmetic["chapters"]) == 17
    assert advanced["chapter_count"] == 13
    assert len(advanced["chapters"]) == 13
    advanced_config = next(
        category for category in SSC_MATHS_CATEGORIES
        if category.key == "advanced_maths"
    )
    assert [entry["name"] for entry in arithmetic["chapters"]] == [
        chapter.name for chapter in SSC_MATHS_CHAPTERS
    ]
    assert [entry["name"] for entry in advanced["chapters"]] == [
        chapter.name for chapter in advanced_config.chapters
    ]
    assert body["seconds_per_question"] == 36
    assert body["section_sizes"] == [10, 20, 30, 40]
    assert body["mixed_test_count"] == 10

    section_names: list[str] = []
    for category in body["categories"]:
        for entry in category["chapters"]:
            assert [level["level"] for level in entry["difficulties"]] == [
                "EASY", "MEDIUM", "HARD",
            ]
            for level in entry["difficulties"]:
                assert [section["target_count"] for section in level["sections"]] == [
                    10, 20, 30, 40,
                ]
                assert [section["duration_seconds"] for section in level["sections"]] == [
                    360, 720, 1080, 1440,
                ]
                section_names.extend(
                    section["section_filter"] for section in level["sections"]
                )
            assert [test["number"] for test in entry["mixed_tests"]] == list(range(1, 11))
            assert all(
                test["target_count"] == 30 and test["duration_seconds"] == 1080
                for test in entry["mixed_tests"]
            )
            section_names.extend(test["section_filter"] for test in entry["mixed_tests"])
    assert len(section_names) == (17 + 13) * (3 * 4 + 10)
    assert len(set(section_names)) == len(section_names)

    percentage_entry = arithmetic["chapters"][0]
    assert percentage_entry["chapter_id"] == str(percentage.id)
    # 90 normal questions; the three PYQs are excluded from regular sections.
    assert percentage_entry["total_question_count"] == 90
    easy = percentage_entry["difficulties"][0]
    assert easy["label"] == "Easy"
    assert [section["available_count"] for section in easy["sections"]] == [10, 20, 0, 0]
    assert [section["can_start"] for section in easy["sections"]] == [
        True, True, False, False,
    ]
    assert [section["target_count"] for section in easy["sections"]] == [10, 20, 30, 40]
    assert [section["duration_seconds"] for section in easy["sections"]] == [
        360, 720, 1080, 1440,
    ]
    assert all(section["section_filter"].startswith("ssc_maths_percentage_")
               for section in easy["sections"])

    mixed = percentage_entry["mixed_tests"]
    assert len(mixed) == 10
    assert [test["can_start"] for test in mixed] == [True, True, True] + [False] * 7
    assert [test["available_count"] for test in mixed[:4]] == [30, 30, 30, 0]
    assert all(test["target_count"] == 30 and test["duration_seconds"] == 1080
               for test in mixed)

    mixture_entry = arithmetic["chapters"][9]
    assert mixture_entry["name"] == "Mixture & Alligation"
    assert mixture_entry["chapter_id"] == str(mixture.id)
    assert mixture_entry["chapter_slugs"] == ["mixture", "alligation"]
    assert mixture_entry["total_question_count"] == 30
    assert mixture_entry["mixed_tests"][0]["available_count"] == 30
    assert mixture_entry["mixed_tests"][0]["can_start"] is True
    assert mixture_entry["mixed_tests"][1]["available_count"] == 0

    percentage_difficulties = percentage_entry["difficulties"]
    assert [entry["available_question_count"] for entry in percentage_difficulties] == [
        30, 30, 30,
    ]
    assert percentage_entry["difficulties"][2]["label"] == "Hard"

    geometry_entry = advanced["chapters"][0]
    assert geometry_entry["name"] == "Geometry"
    assert geometry_entry["chapter_id"] == str(geometry.id)
    assert geometry_entry["total_question_count"] == 90
    assert [
        section["available_count"]
        for section in geometry_entry["difficulties"][0]["sections"]
    ] == [10, 20, 0, 0]
    assert [
        test["available_count"] for test in geometry_entry["mixed_tests"][:4]
    ] == [30, 30, 30, 0]
    assert all(
        section["section_filter"].startswith("ssc_maths_advanced_maths_geometry_")
        for section in geometry_entry["difficulties"][0]["sections"]
    )
    # Arithmetic and Advanced names never collide.
    assert not any(
        name.startswith("ssc_maths_advanced_maths_")
        for name in (
            section["section_filter"]
            for entry in arithmetic["chapters"]
            for level in entry["difficulties"]
            for section in level["sections"]
        )
    )


def test_virtual_sections_create_fixed_size_tests_with_ssc_timing(
    db_session: Session, ssc_setup
):
    subject = ssc_setup["subject"]
    percentage = _chapter(db_session, subject, "Percentage", "percentage", 1)
    start = 0
    for difficulty in (Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD):
        _, start = _seed(db_session, percentage, difficulty, 30, "percentage", start=start)

    section_one = "ssc_maths_percentage_easy_section_1"
    availability = get_test_availability(
        db_session, ssc_setup["exam"].id, subject.id, "CHAPTER_WISE",
        percentage.id, None, "EASY", 10, None, section_one,
    )
    assert availability == {
        "available_question_count": 10,
        "allowed_question_counts": [10],
        "can_satisfy_request": True,
    }

    section_attempt = create_test(db_session, ssc_setup["user"].id, TestCreate(
        exam_id=ssc_setup["exam"].id,
        subject_id=subject.id,
        test_type="CHAPTER_WISE",
        chapter_id=percentage.id,
        difficulty="EASY",
        question_count=10,
        section_filter=section_one,
    ))
    assert section_attempt.duration_seconds == 360
    assert section_attempt.difficulty == Difficulty.EASY
    section_ids = _attempt_question_ids(db_session, section_attempt.id)
    assert len(section_ids) == 10
    section_questions = db_session.execute(
        select(Question).where(Question.id.in_(section_ids))
    ).scalars().all()
    assert all(question.difficulty == Difficulty.EASY for question in section_questions)
    assert all(question.is_pyq is False for question in section_questions)

    mixed_name = "ssc_maths_percentage_mixed_test_1"
    mixed_attempt = create_test(db_session, ssc_setup["user"].id, TestCreate(
        exam_id=ssc_setup["exam"].id,
        subject_id=subject.id,
        test_type="CHAPTER_WISE",
        chapter_id=percentage.id,
        difficulty=None,
        question_count=30,
        section_filter=mixed_name,
    ))
    assert mixed_attempt.duration_seconds == 1080
    assert mixed_attempt.difficulty is None
    mixed_ids = _attempt_question_ids(db_session, mixed_attempt.id)
    assert len(mixed_ids) == 30
    levels = db_session.execute(
        select(Question.difficulty, func.count(Question.id))
        .where(Question.id.in_(mixed_ids))
        .group_by(Question.difficulty)
    ).all()
    assert {level: count for level, count in levels} == {
        Difficulty.EASY: 10,
        Difficulty.MEDIUM: 10,
        Difficulty.HARD: 10,
    }

    # A virtual section never creates question rows.
    assert db_session.execute(select(func.count(Question.id))).scalar_one() == 90


def test_all_300_questions_are_used_exactly_once_across_ten_mixed_tests(
    db_session: Session, ssc_setup
):
    subject = ssc_setup["subject"]
    percentage = _chapter(db_session, subject, "Percentage", "percentage", 1)
    seeded: set[uuid.UUID] = set()
    start = 0
    for difficulty in (Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD):
        ids, start = _seed(
            db_session, percentage, difficulty, 100, "percentage", start=start
        )
        seeded.update(ids)
    assert len(seeded) == 300

    used: set[uuid.UUID] = set()
    for number in range(1, 11):
        section_filter = f"ssc_maths_percentage_mixed_test_{number}"
        availability = get_test_availability(
            db_session, ssc_setup["exam"].id, subject.id, "CHAPTER_WISE",
            percentage.id, None, None, 30, None, section_filter,
        )
        assert availability["available_question_count"] == 30
        assert availability["allowed_question_counts"] == [30]
        assert availability["can_satisfy_request"] is True

        attempt = create_test(db_session, ssc_setup["user"].id, TestCreate(
            exam_id=ssc_setup["exam"].id,
            subject_id=subject.id,
            test_type="CHAPTER_WISE",
            chapter_id=percentage.id,
            difficulty=None,
            question_count=30,
            section_filter=section_filter,
        ))
        ids = set(_attempt_question_ids(db_session, attempt.id))
        assert len(ids) == 30
        assert used.isdisjoint(ids)
        used.update(ids)

    assert used == seeded
    assert len(used) == 300
    assert db_session.execute(select(func.count(Question.id))).scalar_one() == 300


def test_section_four_uses_the_last_forty_questions(
    db_session: Session, ssc_setup
):
    subject = ssc_setup["subject"]
    percentage = _chapter(db_session, subject, "Percentage", "percentage", 1)
    seeded_easy: set[uuid.UUID] = set()
    start = 0
    for difficulty in (Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD):
        ids, start = _seed(
            db_session, percentage, difficulty, 100, "percentage", start=start
        )
        if difficulty == Difficulty.EASY:
            seeded_easy.update(ids)

    section_four = "ssc_maths_percentage_easy_section_4"
    availability = get_test_availability(
        db_session, ssc_setup["exam"].id, subject.id, "CHAPTER_WISE",
        percentage.id, None, "EASY", 40, None, section_four,
    )
    assert availability["available_question_count"] == 40
    assert availability["can_satisfy_request"] is True

    attempt = create_test(db_session, ssc_setup["user"].id, TestCreate(
        exam_id=ssc_setup["exam"].id,
        subject_id=subject.id,
        test_type="CHAPTER_WISE",
        chapter_id=percentage.id,
        difficulty="EASY",
        question_count=40,
        section_filter=section_four,
    ))
    ids = set(_attempt_question_ids(db_session, attempt.id))
    assert len(ids) == 40
    assert ids.issubset(seeded_easy)
    assert attempt.duration_seconds == 1440


def test_mixture_and_alligation_mixed_test_spans_both_database_chapters(
    db_session: Session, ssc_setup
):
    subject = ssc_setup["subject"]
    mixture = _chapter(db_session, subject, "Mixture", "mixture", 10)
    alligation = _chapter(db_session, subject, "Alligation", "alligation", 11)
    start = 0
    for chapter in (mixture, alligation):
        for difficulty in (Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD):
            _, start = _seed(
                db_session, chapter, difficulty, 5, chapter.slug, start=start
            )

    section_filter = "ssc_maths_mixture_and_alligation_mixed_test_1"
    availability = get_test_availability(
        db_session, ssc_setup["exam"].id, subject.id, "CHAPTER_WISE",
        mixture.id, None, None, 30, None, section_filter,
    )
    assert availability["available_question_count"] == 30
    assert availability["can_satisfy_request"] is True

    attempt = create_test(db_session, ssc_setup["user"].id, TestCreate(
        exam_id=ssc_setup["exam"].id,
        subject_id=subject.id,
        test_type="CHAPTER_WISE",
        chapter_id=mixture.id,
        difficulty=None,
        question_count=30,
        section_filter=section_filter,
    ))
    ids = _attempt_question_ids(db_session, attempt.id)
    assert len(ids) == 30
    levels = db_session.execute(
        select(Question.difficulty, func.count(Question.id))
        .where(Question.id.in_(ids))
        .group_by(Question.difficulty)
    ).all()
    assert {level: count for level, count in levels} == {
        Difficulty.EASY: 10,
        Difficulty.MEDIUM: 10,
        Difficulty.HARD: 10,
    }
    chapter_ids = set(
        db_session.execute(
            select(Question.chapter_id).where(Question.id.in_(ids))
        ).scalars().all()
    )
    assert chapter_ids == {mixture.id, alligation.id}


def test_pyq_rows_can_be_folded_into_regular_difficulty_pools_later(
    monkeypatch, db_session: Session, ssc_setup
):
    subject = ssc_setup["subject"]
    percentage = _chapter(db_session, subject, "Percentage", "percentage", 1)
    _seed(db_session, percentage, Difficulty.HARD, 2, "normal-hard")
    _seed(
        db_session, percentage, Difficulty.HARD, 3, "pyq-hard",
        is_pyq=True, start=100,
    )

    config = CHAPTER_BY_KEY["percentage"]
    category = CATEGORY_BY_KEY["arithmetic_maths"]
    assert len(
        ordered_pool(db_session, subject.id, category, config, Difficulty.HARD)
    ) == 2

    monkeypatch.setattr(ssc_maths_practice, "SSC_MATHS_INCLUDE_PYQ", True)
    pool = ordered_pool(
        db_session, subject.id, category, config, Difficulty.HARD
    )
    assert len(pool) == 5
    assert sum(question.is_pyq for question in pool) == 3


def test_advanced_maths_sections_stay_isolated_from_arithmetic(
    db_session: Session, ssc_setup
):
    subject = ssc_setup["subject"]
    advanced_category = ssc_setup["advanced_category"]
    percentage = _chapter(db_session, subject, "Percentage", "percentage", 1)
    geometry = _chapter(
        db_session, subject, "Geometry", "geometry", 1,
        category=advanced_category,
    )
    for chapter, label in ((percentage, "percentage"), (geometry, "geometry")):
        for difficulty in (Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD):
            _seed(db_session, chapter, difficulty, 10, label)

    advanced_easy = "ssc_maths_advanced_maths_geometry_easy_section_1"
    availability = get_test_availability(
        db_session, ssc_setup["exam"].id, subject.id, "CHAPTER_WISE",
        geometry.id, None, "EASY", 10, None, advanced_easy,
    )
    assert availability["available_question_count"] == 10
    assert availability["can_satisfy_request"] is True

    attempt = create_test(db_session, ssc_setup["user"].id, TestCreate(
        exam_id=ssc_setup["exam"].id,
        subject_id=subject.id,
        test_type="CHAPTER_WISE",
        chapter_id=geometry.id,
        difficulty="EASY",
        question_count=10,
        section_filter=advanced_easy,
    ))
    ids = _attempt_question_ids(db_session, attempt.id)
    chapter_ids = set(
        db_session.execute(
            select(Question.chapter_id).where(Question.id.in_(ids))
        ).scalars().all()
    )
    assert chapter_ids == {geometry.id}
    assert db_session.execute(
        select(func.count(Question.id)).where(Question.is_pyq.is_(True))
    ).scalar_one() == 0

    # An Advanced section name cannot be borrowed by an Arithmetic chapter.
    with pytest.raises(HTTPException) as wrong_category:
        create_test(db_session, ssc_setup["user"].id, TestCreate(
            exam_id=ssc_setup["exam"].id,
            subject_id=subject.id,
            test_type="CHAPTER_WISE",
            chapter_id=percentage.id,
            difficulty="EASY",
            question_count=10,
            section_filter=advanced_easy,
        ))
    assert wrong_category.value.status_code == 422

    advanced_mixed = "ssc_maths_advanced_maths_geometry_mixed_test_1"
    mixed = create_test(db_session, ssc_setup["user"].id, TestCreate(
        exam_id=ssc_setup["exam"].id,
        subject_id=subject.id,
        test_type="CHAPTER_WISE",
        chapter_id=geometry.id,
        difficulty=None,
        question_count=30,
        section_filter=advanced_mixed,
    ))
    mixed_ids = _attempt_question_ids(db_session, mixed.id)
    assert len(mixed_ids) == 30
    assert len(set(mixed_ids)) == 30
    levels = db_session.execute(
        select(Question.difficulty, func.count(Question.id))
        .where(Question.id.in_(mixed_ids))
        .group_by(Question.difficulty)
    ).all()
    assert {level: count for level, count in levels} == {
        Difficulty.EASY: 10,
        Difficulty.MEDIUM: 10,
        Difficulty.HARD: 10,
    }


def test_invalid_section_selections_are_rejected(db_session: Session, ssc_setup):
    subject = ssc_setup["subject"]
    percentage = _chapter(db_session, subject, "Percentage", "percentage", 1)
    other = _chapter(db_session, subject, "Average", "average", 2)
    _seed(db_session, percentage, Difficulty.EASY, 10, "percentage")

    payload = {
        "exam_id": ssc_setup["exam"].id,
        "subject_id": subject.id,
        "test_type": "CHAPTER_WISE",
        "chapter_id": percentage.id,
        "question_count": 10,
        "section_filter": "ssc_maths_percentage_easy_section_1",
    }
    with pytest.raises(HTTPException) as wrong_chapter:
        create_test(db_session, ssc_setup["user"].id, TestCreate(
            **{**payload, "chapter_id": other.id}, difficulty="EASY",
        ))
    assert wrong_chapter.value.status_code == 422

    with pytest.raises(HTTPException) as pyq:
        create_test(db_session, ssc_setup["user"].id, TestCreate(
            **payload, difficulty="PYQ",
        ))
    assert pyq.value.status_code == 422

    with pytest.raises(HTTPException) as unknown:
        create_test(db_session, ssc_setup["user"].id, TestCreate(
            **{**payload, "section_filter": "ssc_maths_percentage_easy_section_9"},
            difficulty="EASY",
        ))
    assert unknown.value.status_code == 422

    with pytest.raises(HTTPException) as mixed_level:
        create_test(db_session, ssc_setup["user"].id, TestCreate(
            **{
                **payload,
                "section_filter": "ssc_maths_percentage_mixed_test_1",
                "question_count": 30,
            },
            difficulty="EASY",
        ))
    assert mixed_level.value.status_code == 422

    # Only 10 Easy questions exist, so Section 2 needs 20 and cannot start.
    with pytest.raises(HTTPException) as section_two:
        create_test(db_session, ssc_setup["user"].id, TestCreate(
            **{
                **payload,
                "question_count": 20,
                "section_filter": "ssc_maths_percentage_easy_section_2",
            },
            difficulty="EASY",
        ))
    assert section_two.value.status_code == 409


def test_ssc_maths_endpoint_rejects_other_subjects(client: TestClient, db_session: Session):
    user = User(email="other-subject@example.com", password_hash="unused", is_active=True)
    exam = Exam(name="SSC", slug="ssc", is_active=True)
    db_session.add_all([user, exam])
    db_session.flush()
    reasoning = Subject(exam_id=exam.id, name="Reasoning", slug="reasoning", is_active=True)
    db_session.add(reasoning)
    db_session.commit()

    response = client.get(
        f"/api/exams/subjects/{reasoning.id}/ssc-maths-practice",
        headers={"Authorization": f"Bearer {create_access_token(user.id)}"},
    )
    assert response.status_code == 404
