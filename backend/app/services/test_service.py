"""Transactional test creation, answer persistence and submission."""

import random
from datetime import datetime, timedelta, timezone
import uuid
from sqlalchemy import select, func, case

from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models import (
    Chapter,
    Difficulty,
    Exam,
    Question,
    Subject,
    Subcategory,
    TestAttempt,
    TestAttemptStatus,
    TestQuestion,
    UserAnswer,
    UserChapterRotation,
    UserQuestionHistory,
)
from app.config import settings
from app.services.beta_scope import chapter_is_in_beta, subject_is_in_beta
from app.services.question_validation import valid_questions
from app.services.ssc_maths_practice import (
    DIFFICULTY_ORDER,
    MIXED_QUESTIONS_PER_DIFFICULTY,
    SSC_SECONDS_PER_QUESTION,
    is_ssc_maths_section_name,
    ordered_pool,
    ssc_category_subcategory_id,
    ssc_maths_section_spec,
)

ALLOWED_COUNTS = {10, 15, 20, 25}
SECONDS_PER_QUESTION = 36
DIFFICULTY_SUBJECT_SLUGS = {"maths", "reasoning"}
TEST_TYPES = {"CHAPTER_WISE", "MISCELLANEOUS"}
# Banking Clerk/PO English, General/Banking Awareness and Computer chapters use
# stable 10/15/15 sections. Their section names are globally unique and start
# with these prefixes; Maths and Current Affairs keep their existing behaviour.
THREE_SECTION_PREFIXES = (
    "ssc_english_",
    "banking_clerk_english_",
    "banking_clerk_general_banking_awareness_",
    "banking_clerk_computer_",
    "banking_po_english_",
    "banking_po_general_banking_awareness_",
    "banking_po_computer_",
)


def _aware(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


def deadline(attempt: TestAttempt) -> datetime:
    return _aware(attempt.started_at) + timedelta(seconds=attempt.duration_seconds)


def _is_three_section(section_filter: str | None) -> bool:
    if not section_filter:
        return False
    return (
        section_filter.startswith(THREE_SECTION_PREFIXES)
        and section_filter.rsplit("_part_", 1)[-1] in {"1", "2", "3"}
    )


def _is_ssc_reasoning_section(section_filter: str | None) -> bool:
    """SSC Reasoning chapters use stored 10/20/30/40 four-section banks."""
    return bool(section_filter) and section_filter.startswith("ssc_reasoning_") and section_filter.rsplit("_part_", 1)[-1] in {"1", "2", "3", "4"}


def _is_ssc_gk_section(section_filter: str | None) -> bool:
    """SSC GK/GS chapters use stored 20/30/40 three-section banks."""
    return bool(section_filter) and section_filter.startswith("ssc_gk_") and section_filter.rsplit("_part_", 1)[-1] in {"1", "2", "3"}


def _owned_attempt(db: Session, attempt_id: uuid.UUID, user_id: uuid.UUID, lock=False):
    query = select(TestAttempt).where(
        TestAttempt.id == attempt_id, TestAttempt.user_id == user_id
    )
    if lock:
        query = query.with_for_update()
    attempt = db.execute(query).scalar_one_or_none()
    if attempt is None:
        raise HTTPException(status_code=404, detail="Test session not found")
    return attempt


def _finalize(db: Session, attempt: TestAttempt, now: datetime, timed_out: bool):
    answers = list(
        db.execute(
            select(UserAnswer)
            .where(UserAnswer.test_attempt_id == attempt.id)
            .options(joinedload(UserAnswer.test_question).joinedload(TestQuestion.question).joinedload(Question.options))
        ).scalars().unique()
    )
    attempted = sum(answer.is_answered for answer in answers)
    correct = 0
    for answer in answers:
        correct_option = next(
            (option.option_key for option in answer.test_question.question.options if option.is_correct),
            None,
        )
        answer.is_correct = bool(answer.is_answered and answer.selected_option == correct_option)
        correct += bool(answer.is_correct)
    attempt.correct_count = correct
    attempt.wrong_count = attempted - correct
    attempt.unanswered_count = attempt.question_count - attempted
    attempt.score = (2.0 * attempt.correct_count) - (0.5 * attempt.wrong_count)
    attempt.time_taken_seconds = min(
        attempt.duration_seconds,
        max(0, int((_aware(now) - _aware(attempt.started_at)).total_seconds())),
    )
    attempt.status = TestAttemptStatus.AUTO_SUBMITTED if timed_out else TestAttemptStatus.COMPLETED
    attempt.submitted_at = now
    db.flush()


def _valid_questions(questions):
    return valid_questions(questions)


def _allowed_question_counts(available: int) -> list[int]:
    allowed = [count for count in sorted(ALLOWED_COUNTS) if count <= available]
    if 0 < available <= max(ALLOWED_COUNTS) and available not in allowed:
        allowed.append(available)
    return sorted(allowed)


def _selection_counts(available: int, subject: Subject, exam_slug: str | None = None, section_filter: str | None = None) -> list[int]:
    # SSC Maths sections and mixed tests have a fixed size.  A selection that
    # cannot fill that size stays unavailable rather than being shortened.
    ssc_spec = ssc_maths_section_spec(section_filter)
    if ssc_spec is not None:
        return [ssc_spec.target_count] if available >= ssc_spec.target_count else []
    # SSC English units have fixed 20/30/40 sections at 36 seconds/question.
    if section_filter is not None and section_filter.startswith("ssc_english_"):
        target = {"1": 20, "2": 30, "3": 40}.get(section_filter.rsplit("_part_", 1)[-1])
        return [target] if target is not None and available >= target else []
    if _is_ssc_reasoning_section(section_filter):
        target = {"1": 10, "2": 20, "3": 30, "4": 40}.get(section_filter.rsplit("_part_", 1)[-1])
        return [target] if target is not None and available >= target else []
    if _is_ssc_gk_section(section_filter):
        target = {"1": 20, "2": 30, "3": 40}.get(section_filter.rsplit("_part_", 1)[-1])
        return [target] if target is not None and available >= target else []
    # Section-based tests allow their specific counts. Banking's three-section
    # chapters use 10/15; Current Affairs keeps its existing count options.
    if section_filter is not None:
        section_counts = {10, 15} if _is_three_section(section_filter) else {50, 100, 150, 144}
        allowed = [count for count in sorted(section_counts) if count <= available]
        if 0 < available <= max(section_counts) and available not in allowed:
            allowed.append(available)
        return sorted(allowed)
    if exam_slug in {"banking-po", "banking-clerk"}:
        return _allowed_question_counts(available)
    if subject.slug == "reasoning":
        return [count for count in sorted(ALLOWED_COUNTS) if count <= available]
    return _allowed_question_counts(available)


def _get_questions_by_section(db: Session, subject_id: uuid.UUID, section_filter: str, count: int):
    """Get questions filtered by section instead of chapter_id."""
    query = select(Question).where(
        Question.is_active.is_(True),
        Question.section == section_filter,
    )
    stable = _is_three_section(section_filter) or _is_ssc_reasoning_section(section_filter)
    if stable:
        query = query.order_by(Question.created_at, Question.id)
    questions = db.execute(query).scalars().all()
    if stable:
        # Availability counts these sections with the same validity rules.
        questions = _valid_questions(questions)
    if stable and len(questions) >= count:
        return questions[:count]
    return random.SystemRandom().sample(questions, count)


def _get_questions_by_chapter(db: Session, chapter_id: uuid.UUID, count: int):
    """Get questions filtered by chapter (existing behavior)."""
    questions = db.execute(
        select(Question).where(
            Question.chapter_id == chapter_id,
            Question.is_active.is_(True),
        )
    ).scalars().all()
    valid = _valid_questions(questions)
    if len(valid) < count and len(questions) >= count:
        valid = random.SystemRandom().sample(questions, count)
    return valid


def _balanced_chapter_sample(questions: list[Question], count: int) -> list[Question]:
    """Sample across chapters in rounds so large chapters do not dominate."""
    by_chapter: dict[uuid.UUID, list[Question]] = {}
    for question in questions:
        by_chapter.setdefault(question.chapter_id, []).append(question)
    rng = random.SystemRandom()
    for chapter_questions in by_chapter.values():
        rng.shuffle(chapter_questions)
    chapter_ids = list(by_chapter)
    rng.shuffle(chapter_ids)
    selected: list[Question] = []
    while len(selected) < count:
        rng.shuffle(chapter_ids)
        progressed = False
        for chapter_id in chapter_ids:
            if by_chapter[chapter_id]:
                selected.append(by_chapter[chapter_id].pop())
                progressed = True
                if len(selected) == count:
                    break
        if not progressed:
            break
    return selected


def _rotation_state(db: Session, user_id: uuid.UUID, chapter_id: uuid.UUID,
                    selection_mode: str) -> UserChapterRotation:
    """Create then lock a per-user chapter/mode row, serializing overlapping starts."""
    dialect = db.bind.dialect.name
    if dialect == "postgresql":
        from sqlalchemy.dialects.postgresql import insert
        db.execute(insert(UserChapterRotation).values(user_id=user_id, chapter_id=chapter_id,
                                                       selection_mode=selection_mode, rotation=0)
                   .on_conflict_do_nothing(constraint="uq_user_chapter_rotation_mode"))
    elif dialect == "sqlite":
        from sqlalchemy.dialects.sqlite import insert
        db.execute(insert(UserChapterRotation).values(user_id=user_id, chapter_id=chapter_id,
                                                       selection_mode=selection_mode, rotation=0)
                   .on_conflict_do_nothing(index_elements=["user_id", "chapter_id", "selection_mode"]))
    else:
        state = db.execute(select(UserChapterRotation).where(
            UserChapterRotation.user_id == user_id,
            UserChapterRotation.chapter_id == chapter_id,
            UserChapterRotation.selection_mode == selection_mode,
        )).scalar_one_or_none()
        if state is None:
            state = UserChapterRotation(user_id=user_id, chapter_id=chapter_id,
                                        selection_mode=selection_mode, rotation=0)
            db.add(state)
            db.flush()
    state = db.execute(select(UserChapterRotation).where(
        UserChapterRotation.user_id == user_id,
        UserChapterRotation.chapter_id == chapter_id,
        UserChapterRotation.selection_mode == selection_mode,
    ).with_for_update()).scalar_one()
    return state


def _rotated_sample(db: Session, user_id: uuid.UUID, chapter_id: uuid.UUID,
                    selection_mode: str,
                    questions: list[Question], count: int) -> tuple[list[Question], int]:
    """Choose unseen questions first and update history in the attempt transaction."""
    state = _rotation_state(db, user_id, chapter_id, selection_mode)
    ids = [question.id for question in questions]
    history = db.scalars(select(UserQuestionHistory).where(
        UserQuestionHistory.user_id == user_id,
        UserQuestionHistory.chapter_id == chapter_id,
        UserQuestionHistory.selection_mode == selection_mode,
        UserQuestionHistory.question_id.in_(ids),
    )).all() if ids else []
    by_id = {row.question_id: row for row in history}
    current_rotation = state.rotation
    unseen = [q for q in questions if q.id not in by_id or by_id[q.id].rotation < current_rotation]
    rng = random.SystemRandom()
    rng.shuffle(unseen)
    selected = unseen[:count]
    if len(selected) < count:
        if not unseen:
            # Every eligible item has been served in this cycle. Start another cycle;
            # the least-recently/repeated items are naturally deprioritized below.
            state.rotation += 1
            current_rotation = state.rotation
            unseen = list(questions)
            rng.shuffle(unseen)
            selected = unseen[:count]
        else:
            remaining = [q for q in questions if q not in selected]
            rng.shuffle(remaining)
            remaining.sort(key=lambda q: (by_id[q.id].served_count if q.id in by_id else 0,
                                          by_id[q.id].last_served_at.timestamp() if q.id in by_id else 0))
            selected.extend(remaining[:count - len(selected)])
    now = datetime.now(timezone.utc)
    for question in selected:
        row = by_id.get(question.id)
        if row is None:
            db.add(UserQuestionHistory(user_id=user_id, chapter_id=chapter_id,
                                       selection_mode=selection_mode, question_id=question.id,
                                       rotation=current_rotation, served_count=1, last_served_at=now))
        else:
            row.rotation = current_rotation
            row.served_count += 1
            row.last_served_at = now
    return selected, current_rotation


def _selection(
    db: Session,
    exam_id,
    subject_id,
    test_type,
    chapter_id,
    subcategory_id,
    requested_level,
    chapter_ids=None,
    section_filter=None,
):
    if test_type not in TEST_TYPES:
        raise HTTPException(status_code=422, detail="Test type must be CHAPTER_WISE or MISCELLANEOUS")
    exam = db.get(Exam, exam_id)
    subject = db.get(Subject, subject_id)
    if not exam or not exam.is_active:
        raise HTTPException(status_code=404, detail="Active exam not found")
    if not subject or not subject.is_active or subject.exam_id != exam.id:
        raise HTTPException(status_code=422, detail="Subject does not belong to the selected active exam")
    if not subject_is_in_beta(exam.slug, subject.slug):
        raise HTTPException(status_code=404, detail="This subject is not available in the beta")

    if test_type == "CHAPTER_WISE":
        if chapter_ids:
            raise HTTPException(status_code=422, detail="Chapter-wise tests accept one chapter_id only")
        # Section-based tests (Current Affairs) don't require a chapter
        if chapter_id is None and section_filter is None:
            raise HTTPException(status_code=422, detail="A chapter is required for a chapter-wise test")
        if chapter_id is not None:
            chapter = db.get(Chapter, chapter_id)
            if not chapter or not chapter.is_active or chapter.subject_id != subject.id:
                raise HTTPException(status_code=422, detail="Chapter does not belong to the selected active subject")
            subcategory_slug = db.scalar(select(Subcategory.slug).where(Subcategory.id == chapter.subcategory_id)) if chapter.subcategory_id else None
            if not chapter_is_in_beta(exam.slug, subject.slug, subcategory_slug):
                raise HTTPException(status_code=404, detail="This chapter is not available in the beta")
            if subcategory_id is not None:
                category = db.get(Subcategory, subcategory_id)
                if not category or not category.is_active or category.subject_id != subject.id:
                    raise HTTPException(status_code=422, detail="Category does not belong to the selected subject")
                if chapter.subcategory_id != category.id:
                    raise HTTPException(status_code=422, detail="Category does not match the selected chapter")
        else:
            chapter = None
    else:
        if chapter_id is not None or subcategory_id is not None:
            raise HTTPException(status_code=422, detail="Miscellaneous tests use chapter_ids, not chapter_id or category")
        if chapter_ids is not None:
            chapters = db.scalars(select(Chapter).where(Chapter.id.in_(chapter_ids), Chapter.subject_id == subject.id, Chapter.is_active.is_(True))).all()
            if len(set(chapter_ids)) != len(chapters) or not chapters:
                raise HTTPException(status_code=422, detail="Every selected chapter must belong to the selected subject")
        chapter = None

    is_pyq = requested_level == "PYQ"
    difficulty = None
    if requested_level is not None and not is_pyq:
        try:
            difficulty = Difficulty(requested_level)
        except ValueError:
            raise HTTPException(status_code=422, detail="Difficulty must be EASY, MEDIUM, HARD, or PYQ")
    if is_pyq and requested_level not in {"PYQ"}:
        raise HTTPException(status_code=422, detail="PYQ selection is invalid")
    if not is_pyq:
        if subject.slug not in DIFFICULTY_SUBJECT_SLUGS and difficulty is not None:
            raise HTTPException(status_code=422, detail="Difficulty selection is only supported for Maths and Reasoning")

    # Build question query
    ssc_spec = ssc_maths_section_spec(section_filter)
    if ssc_spec is not None:
        if exam.slug != "ssc" or subject.slug != "maths" or test_type != "CHAPTER_WISE":
            raise HTTPException(
                status_code=422,
                detail="SSC Maths sections are only available for SSC Maths chapter-wise tests",
            )
        if chapter is None or chapter.slug not in ssc_spec.chapter.chapter_slugs:
            raise HTTPException(
                status_code=422,
                detail="The selected section does not belong to this chapter",
            )
        category_id = ssc_category_subcategory_id(
            db, subject.id, ssc_spec.category
        )
        if category_id is None or chapter.subcategory_id != category_id:
            raise HTTPException(
                status_code=422,
                detail="The selected section does not belong to this Maths category",
            )
        if is_pyq:
            raise HTTPException(
                status_code=422,
                detail="PYQ practice is not a separate SSC Maths section",
            )
        if ssc_spec.kind == "mixed":
            if difficulty is not None:
                raise HTTPException(
                    status_code=422,
                    detail="SSC Maths mixed tests do not accept a difficulty",
                )
            eligible: list[Question] = []
            for level in DIFFICULTY_ORDER:
                pool = ordered_pool(
                    db, subject.id, ssc_spec.category, ssc_spec.chapter, level
                )
                eligible.extend(
                    pool[
                        ssc_spec.offset:
                        ssc_spec.offset + MIXED_QUESTIONS_PER_DIFFICULTY
                    ]
                )
        else:
            if difficulty is not None and difficulty != ssc_spec.difficulty:
                raise HTTPException(
                    status_code=422,
                    detail="Difficulty does not match the selected SSC Maths section",
                )
            difficulty = ssc_spec.difficulty
            pool = ordered_pool(
                db, subject.id, ssc_spec.category, ssc_spec.chapter, difficulty
            )
            eligible = pool[ssc_spec.offset:ssc_spec.offset + ssc_spec.target_count]
        return exam, subject, chapter, difficulty, False, eligible
    if is_ssc_maths_section_name(section_filter):
        raise HTTPException(status_code=422, detail="Unknown SSC Maths section")
    if section_filter is not None:
        if section_filter.startswith("ssc_english_"):
            if exam.slug != "ssc" or subject.slug != "english" or test_type != "CHAPTER_WISE":
                raise HTTPException(
                    status_code=422,
                    detail="SSC English sections are only available for SSC English chapter-wise tests",
                )
            expected_prefix = f"ssc_english_{chapter.slug.replace('-', '_')}_part_" if chapter else None
            if chapter is None or not section_filter.startswith(expected_prefix):
                raise HTTPException(
                    status_code=422,
                    detail="The selected section does not belong to this chapter",
                )
        if _is_ssc_reasoning_section(section_filter):
            if exam.slug != "ssc" or subject.slug != "reasoning" or test_type != "CHAPTER_WISE" or is_pyq:
                raise HTTPException(
                    status_code=422,
                    detail="SSC Reasoning sections are only available for SSC Reasoning chapter-wise practice tests",
                )
            expected_prefix = f"ssc_reasoning_{chapter.slug.replace('-', '_')}_part_" if chapter else None
            if chapter is None or not section_filter.startswith(expected_prefix):
                raise HTTPException(
                    status_code=422,
                    detail="The selected section does not belong to this chapter",
                )
        if _is_ssc_gk_section(section_filter):
            if exam.slug != "ssc" or subject.slug != "gk-gs" or test_type != "CHAPTER_WISE" or is_pyq:
                raise HTTPException(
                    status_code=422,
                    detail="SSC GK/GS sections are only available for SSC GK/GS chapter-wise practice tests",
                )
            expected_prefix = (
                f"ssc_gk_{subcategory_slug}_{chapter.slug.replace('-', '_')}_part_"
                if chapter is not None and subcategory_slug else None
            )
            if chapter is None or not section_filter.startswith(expected_prefix):
                raise HTTPException(
                    status_code=422,
                    detail="The selected section does not belong to this chapter",
                )
        reasoning_section = _is_ssc_reasoning_section(section_filter)
        gk_section = _is_ssc_gk_section(section_filter)
        # Section-based filtering: filter by Question.section
        query = select(Question).where(
            Question.is_active.is_(True),
            Question.section == section_filter,
        )
        if reasoning_section:
            # Stored sections are practice banks; historical PYQ rows stay in the
            # database but are not served through Reasoning section practice.
            query = query.where(Question.is_pyq.is_(False))
        eligible = list(db.execute(query.options(joinedload(Question.options))).scalars().unique())
        if _is_three_section(section_filter) or reasoning_section or gk_section:
            eligible = _valid_questions(eligible)
    elif chapter is not None:
        query = select(Question).join(Chapter, Question.chapter_id == Chapter.id).where(
            Chapter.subject_id == subject.id,
            Chapter.is_active.is_(True),
            Question.is_active.is_(True),
        )
        query = query.where(Question.chapter_id == chapter.id)
        include_banking_pyq = exam.slug in {"banking-po", "banking-clerk"} and requested_level is None
        if not include_banking_pyq:
            query = query.where(Question.is_pyq.is_(is_pyq))
        if settings.BETA_CATALOG_SCOPE and subject.slug == "gk-gs":
            query = query.join(Subcategory, Subcategory.id == Chapter.subcategory_id).where(Subcategory.slug == "science")
        if difficulty is not None:
            query = query.where(Question.difficulty == difficulty)
        eligible = _valid_questions(db.execute(query.options(joinedload(Question.options))).scalars().unique())
    elif test_type == "MISCELLANEOUS" and chapter_ids is not None:
        query = select(Question).join(Chapter, Question.chapter_id == Chapter.id).where(
            Chapter.subject_id == subject.id,
            Chapter.is_active.is_(True),
            Question.is_active.is_(True),
        )
        query = query.where(Question.chapter_id.in_(chapter_ids))
        include_banking_pyq = exam.slug in {"banking-po", "banking-clerk"} and requested_level is None
        if not include_banking_pyq:
            query = query.where(Question.is_pyq.is_(is_pyq))
        if settings.BETA_CATALOG_SCOPE and subject.slug == "gk-gs":
            query = query.join(Subcategory, Subcategory.id == Chapter.subcategory_id).where(Subcategory.slug == "science")
        if difficulty is not None:
            query = query.where(Question.difficulty == difficulty)
        eligible = _valid_questions(db.execute(query.options(joinedload(Question.options))).scalars().unique())
    else:
        # Default: no chapter filter, just subject
        query = select(Question).join(Chapter, Question.chapter_id == Chapter.id).where(
            Chapter.subject_id == subject.id,
            Chapter.is_active.is_(True),
            Question.is_active.is_(True),
        )
        include_banking_pyq = exam.slug in {"banking-po", "banking-clerk"} and requested_level is None
        if not include_banking_pyq:
            query = query.where(Question.is_pyq.is_(is_pyq))
        if settings.BETA_CATALOG_SCOPE and subject.slug == "gk-gs":
            query = query.join(Subcategory, Subcategory.id == Chapter.subcategory_id).where(Subcategory.slug == "science")
        if difficulty is not None:
            query = query.where(Question.difficulty == difficulty)
        eligible = _valid_questions(db.execute(query.options(joinedload(Question.options))).scalars().unique())

    return exam, subject, chapter, difficulty, is_pyq, eligible


def get_test_availability(db: Session, exam_id, subject_id, test_type, chapter_id, subcategory_id, requested_level, question_count=None, chapter_ids=None, section_filter=None):
    if question_count is not None and not 1 <= question_count <= max(ALLOWED_COUNTS | {50, 100, 150, 144}):
        raise HTTPException(status_code=422, detail="Question count must be between 1 and 150")
    exam, subject, _, _, _, eligible = _selection(
        db, exam_id, subject_id, test_type, chapter_id, subcategory_id, requested_level,
        chapter_ids=chapter_ids, section_filter=section_filter,
    )
    available = len(eligible)
    allowed = _selection_counts(available, subject, exam.slug, section_filter)
    return {
        "available_question_count": available,
        "allowed_question_counts": allowed,
        "can_satisfy_request": question_count is None or question_count in allowed,
    }


def create_test(db: Session, user_id: uuid.UUID, payload) -> TestAttempt:
    if not 1 <= payload.question_count <= max(ALLOWED_COUNTS | {50, 100, 150, 144}):
        raise HTTPException(status_code=422, detail="Question count must be between 1 and 150")
    exam, subject, chapter, difficulty, is_pyq, eligible = _selection(
        db, payload.exam_id, payload.subject_id, payload.test_type, payload.chapter_id,
        payload.subcategory_id, payload.difficulty, payload.chapter_ids, payload.section_filter,
    )
    if payload.question_count not in _selection_counts(len(eligible), subject, exam.slug, payload.section_filter):
        raise HTTPException(
            status_code=409,
            detail=(
                f"{len(eligible)} eligible active questions are available; "
                f"the requested {payload.question_count}-question test is unavailable."
            ),
        )

    # Determine selection mode and get questions
    if payload.section_filter is not None:
        if ssc_maths_section_spec(payload.section_filter) is not None:
            # Virtual SSC section: use the exact deterministic range already
            # resolved by _selection, then shuffle only the display order.
            selected = list(eligible)
            random.SystemRandom().shuffle(selected)
        else:
            # Section-based test: get questions from the specified section
            selected = _get_questions_by_section(
                db, subject.id, payload.section_filter, payload.question_count
            )
    elif chapter is not None:
        selection_mode = "PYQ" if is_pyq else difficulty.value if difficulty else "MIXED"
        selected, _ = _rotated_sample(db, user_id, chapter.id, selection_mode,
                                      eligible, payload.question_count)
    elif subject.slug == "reasoning" and payload.test_type == "MISCELLANEOUS":
        selected = _balanced_chapter_sample(eligible, payload.question_count)
    else:
        selected = random.SystemRandom().sample(eligible, payload.question_count)

    # Calculate duration: SSC sections keep the SSC rule (36 seconds per
    # question); other section-based tests keep their 42-second rule.
    if payload.section_filter is not None:
        seconds_per_question = (
            SSC_SECONDS_PER_QUESTION
            if ssc_maths_section_spec(payload.section_filter) is not None
            or payload.section_filter.startswith("ssc_english_")
            or payload.section_filter.startswith("ssc_reasoning_")
            or payload.section_filter.startswith("ssc_gk_")
            else 42
        )
        duration_seconds = payload.question_count * seconds_per_question
    else:
        duration_seconds = payload.question_count * SECONDS_PER_QUESTION

    attempt = TestAttempt(
        user_id=user_id,
        exam_id=exam.id,
        subject_id=subject.id,
        chapter_id=chapter.id if chapter else None,
        test_type=payload.test_type,
        difficulty=difficulty,
        is_pyq=is_pyq,
        question_count=payload.question_count,
        duration_seconds=duration_seconds,
    )
    try:
        db.add(attempt)
        db.flush()
        db.add_all(
            TestQuestion(test_attempt_id=attempt.id, question_id=q.id, question_order=index)
            for index, q in enumerate(selected, start=1)
        )
        db.commit()
        db.refresh(attempt)
        return attempt
    except Exception:
        db.rollback()
        raise


def get_active_test(db: Session, attempt_id: uuid.UUID, user_id: uuid.UUID):
    try:
        attempt = _owned_attempt(db, attempt_id, user_id, lock=True)
        now = datetime.now(timezone.utc)
        if attempt.status == TestAttemptStatus.IN_PROGRESS and now >= deadline(attempt):
            _finalize(db, attempt, now, timed_out=True)
            db.commit()
        else:
            db.commit()
        return attempt
    except Exception:
        db.rollback()
        raise


def save_answer(
    db: Session,
    attempt_id: uuid.UUID,
    test_question_id: uuid.UUID,
    selected_option: str,
    user_id: uuid.UUID,
):
    try:
        attempt = _owned_attempt(db, attempt_id, user_id, lock=True)
        now = datetime.now(timezone.utc)
        if attempt.status != TestAttemptStatus.IN_PROGRESS:
            raise HTTPException(status_code=409, detail="This test has already been submitted")
        if now >= deadline(attempt):
            _finalize(db, attempt, now, timed_out=True)
            db.commit()
            raise HTTPException(status_code=409, detail="Time expired; the test was auto-submitted")
        tq = db.execute(
            select(TestQuestion)
            .where(TestQuestion.id == test_question_id, TestQuestion.test_attempt_id == attempt.id)
            .options(joinedload(TestQuestion.question).joinedload(Question.options))
        ).unique().scalar_one_or_none()
        if tq is None:
            raise HTTPException(status_code=404, detail="Question is not part of this test")
        if not any(option.option_key == selected_option for option in tq.question.options):
            raise HTTPException(status_code=422, detail="Selected option is not valid for this question")
        answer = db.execute(
            select(UserAnswer).where(
                UserAnswer.test_attempt_id == attempt.id,
                UserAnswer.test_question_id == tq.id,
            )
        ).scalar_one_or_none()
        if answer is None:
            answer = UserAnswer(test_attempt_id=attempt.id, test_question_id=tq.id)
            db.add(answer)
        answer.selected_option = selected_option
        answer.is_answered = True
        answer.answered_at = now
        db.commit()
        return answer
    except HTTPException:
        if db.in_transaction():
            db.rollback()
        raise
    except Exception:
        db.rollback()
        raise


def submit_test(db: Session, attempt_id: uuid.UUID, user_id: uuid.UUID):
    try:
        attempt = _owned_attempt(db, attempt_id, user_id, lock=True)
        if attempt.status == TestAttemptStatus.IN_PROGRESS:
            now = datetime.now(timezone.utc)
            _finalize(db, attempt, now, timed_out=now >= deadline(attempt))
        db.commit()
        return attempt
    except Exception:
        db.rollback()
        raise