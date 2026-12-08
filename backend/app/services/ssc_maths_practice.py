"""Config-driven SSC Maths categories, sections and mixed tests.

SSC Maths questions do not store section names.  Each chapter/difficulty pool
is ordered deterministically and read as virtual ranges: four sections of
10/20/30/40 questions and ten mixed tests of 30 questions (10 per difficulty).
The same question record is reused by every practice mode, so no question row
is duplicated and the 300-question target uses every question exactly once
across the mixed tests.

Arithmetic Maths and Advanced Maths are separate categories.  Their chapter
lists and section names are kept separate, and every pool query is constrained
to the category's database subcategory.
"""

from __future__ import annotations

from dataclasses import dataclass
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Chapter, Difficulty, Question, Subcategory
from app.services.question_validation import valid_questions

SSC_MATHS_SECTION_PREFIX = "ssc_maths_"
# SSC CGL Tier-I allows 60 minutes for 100 questions, i.e. 36 seconds per
# question.  This is also the platform's existing SSC default; Banking's
# 42-second timer is deliberately not reused here.
SSC_SECONDS_PER_QUESTION = 36
SECTION_SIZES = (10, 20, 30, 40)
SECTION_OFFSETS = (0, 10, 30, 60)
MIXED_TEST_COUNT = 10
MIXED_QUESTIONS_PER_DIFFICULTY = 10
MIXED_TEST_SIZE = MIXED_QUESTIONS_PER_DIFFICULTY * 3
DIFFICULTY_ORDER = (Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD)
# PYQ rows stay in the bank with their difficulty and provenance.  They are
# currently kept out of the regular virtual pools; flipping this flag (or
# clearing is_pyq in a future data pass) folds them into Easy/Medium/Hard
# without changing the UI, section names, or question records.
SSC_MATHS_INCLUDE_PYQ = False
DIFFICULTY_LABELS = {
    Difficulty.EASY: "Easy",
    Difficulty.MEDIUM: "Medium",
    Difficulty.HARD: "Hard",
}


@dataclass(frozen=True)
class SscMathsChapter:
    """One student-facing chapter; a chapter can span multiple DB chapters."""

    key: str
    name: str
    chapter_slugs: tuple[str, ...]


@dataclass(frozen=True)
class SscMathsCategory:
    """One student-facing Maths category backed by a database subcategory."""

    key: str
    name: str
    subcategory_slug: str
    chapters: tuple[SscMathsChapter, ...]


@dataclass(frozen=True)
class SscMathsPracticeSpec:
    """A virtual section or mixed test resolved from its public name."""

    category: SscMathsCategory
    chapter: SscMathsChapter
    section_filter: str
    kind: str  # "section" or "mixed"
    difficulty: Difficulty | None
    number: int
    offset: int
    target_count: int


SSC_MATHS_CHAPTERS: tuple[SscMathsChapter, ...] = (
    SscMathsChapter("percentage", "Percentage", ("percentage",)),
    SscMathsChapter("profit_and_loss", "Profit & Loss", ("profit-and-loss",)),
    SscMathsChapter("discount", "Discount", ("discount",)),
    SscMathsChapter("simple_interest", "Simple Interest", ("simple-interest",)),
    SscMathsChapter("compound_interest", "Compound Interest", ("compound-interest",)),
    SscMathsChapter("ratio_and_proportion", "Ratio & Proportion", ("ratio-and-proportion",)),
    SscMathsChapter("partnership", "Partnership", ("partnership",)),
    SscMathsChapter("average", "Average", ("average",)),
    SscMathsChapter("age", "Age", ("age",)),
    SscMathsChapter(
        "mixture_and_alligation",
        "Mixture & Alligation",
        ("mixture", "alligation"),
    ),
    SscMathsChapter("time_and_work", "Time & Work", ("time-and-work",)),
    SscMathsChapter("pipe_and_cistern", "Pipe & Cistern", ("pipe-and-cistern",)),
    SscMathsChapter(
        "speed_time_distance",
        "Speed, Time & Distance",
        ("speed-time-and-distance",),
    ),
    SscMathsChapter("train", "Train", ("train",)),
    SscMathsChapter("boat_and_stream", "Boat & Stream", ("boat-and-stream",)),
    SscMathsChapter("data_interpretation", "Data Interpretation", ("data-interpretation",)),
    SscMathsChapter("race", "Race", ("race",)),
)

ADVANCED_MATHS_CHAPTERS: tuple[SscMathsChapter, ...] = (
    SscMathsChapter("geometry", "Geometry", ("geometry",)),
    SscMathsChapter("coordinate_geometry", "Coordinate Geometry", ("coordinate-geometry",)),
    SscMathsChapter("mensuration", "Mensuration", ("mensuration",)),
    SscMathsChapter("statistics", "Statistics", ("statistics",)),
    SscMathsChapter("probability", "Probability", ("probability",)),
    SscMathsChapter("number_system", "Number System", ("number-system",)),
    SscMathsChapter("simplification", "Simplification", ("simplification",)),
    SscMathsChapter("hcf_and_lcm", "HCF & LCM", ("hcf-and-lcm",)),
    SscMathsChapter("algebra", "Algebra", ("algebra",)),
    SscMathsChapter("quadratic_equations", "Quadratic Equations", ("quadratic-equations",)),
    SscMathsChapter("trigonometry", "Trigonometry", ("trigonometry",)),
    SscMathsChapter(
        "maximum_and_minimum_value",
        "Maximum & Minimum Value",
        ("maximum-and-minimum-value",),
    ),
    SscMathsChapter("height_and_distance", "Height & Distance", ("height-and-distance",)),
)

SSC_MATHS_CATEGORIES: tuple[SscMathsCategory, ...] = (
    SscMathsCategory(
        "arithmetic_maths",
        "Arithmetic Maths",
        "arithmetic-maths",
        SSC_MATHS_CHAPTERS,
    ),
    SscMathsCategory(
        "advanced_maths",
        "Advanced Maths",
        "advanced-maths",
        ADVANCED_MATHS_CHAPTERS,
    ),
)

CATEGORY_BY_KEY = {category.key: category for category in SSC_MATHS_CATEGORIES}
CHAPTER_BY_KEY = {chapter.key: chapter for chapter in SSC_MATHS_CHAPTERS}
ADVANCED_CHAPTER_BY_KEY = {chapter.key: chapter for chapter in ADVANCED_MATHS_CHAPTERS}


def _section_namespace(category: SscMathsCategory) -> str:
    # Keep the existing Arithmetic Maths public section names byte-for-byte.
    return "" if category.key == "arithmetic_maths" else f"{category.key}_"


def _section_name(
    category: SscMathsCategory,
    chapter_key: str,
    difficulty: Difficulty,
    number: int,
) -> str:
    return (
        f"{SSC_MATHS_SECTION_PREFIX}{_section_namespace(category)}"
        f"{chapter_key}_{difficulty.value.lower()}_section_{number}"
    )


def _mixed_name(
    category: SscMathsCategory, chapter_key: str, number: int
) -> str:
    return (
        f"{SSC_MATHS_SECTION_PREFIX}{_section_namespace(category)}"
        f"{chapter_key}_mixed_test_{number}"
    )


def _build_specs() -> dict[str, SscMathsPracticeSpec]:
    specs: dict[str, SscMathsPracticeSpec] = {}
    for category in SSC_MATHS_CATEGORIES:
        for chapter in category.chapters:
            for difficulty in DIFFICULTY_ORDER:
                for number, (offset, size) in enumerate(
                    zip(SECTION_OFFSETS, SECTION_SIZES, strict=True), start=1
                ):
                    name = _section_name(category, chapter.key, difficulty, number)
                    specs[name] = SscMathsPracticeSpec(
                        category=category,
                        chapter=chapter,
                        section_filter=name,
                        kind="section",
                        difficulty=difficulty,
                        number=number,
                        offset=offset,
                        target_count=size,
                    )
            for number in range(1, MIXED_TEST_COUNT + 1):
                name = _mixed_name(category, chapter.key, number)
                specs[name] = SscMathsPracticeSpec(
                    category=category,
                    chapter=chapter,
                    section_filter=name,
                    kind="mixed",
                    difficulty=None,
                    number=number,
                    offset=(number - 1) * MIXED_QUESTIONS_PER_DIFFICULTY,
                    target_count=MIXED_TEST_SIZE,
                )
    return specs


SSC_MATHS_SPECS = _build_specs()


def ssc_maths_section_spec(section_filter: str | None) -> SscMathsPracticeSpec | None:
    if not section_filter:
        return None
    return SSC_MATHS_SPECS.get(section_filter)


def is_ssc_maths_section_name(section_filter: str | None) -> bool:
    return bool(section_filter and section_filter.startswith(SSC_MATHS_SECTION_PREFIX))


def ssc_category_subcategory_id(
    db: Session, subject_id: uuid.UUID, category: SscMathsCategory
) -> uuid.UUID | None:
    """Resolve a configured category to its active database subcategory."""
    return db.scalar(
        select(Subcategory.id).where(
            Subcategory.subject_id == subject_id,
            Subcategory.slug == category.subcategory_slug,
            Subcategory.is_active.is_(True),
        )
    )


def _chapter_ids(
    db: Session,
    subject_id: uuid.UUID,
    category: SscMathsCategory,
    chapter: SscMathsChapter,
) -> list[uuid.UUID]:
    subcategory_id = ssc_category_subcategory_id(db, subject_id, category)
    if subcategory_id is None:
        return []
    rows = db.execute(
        select(Chapter.id, Chapter.slug).where(
            Chapter.subject_id == subject_id,
            Chapter.subcategory_id == subcategory_id,
            Chapter.slug.in_(chapter.chapter_slugs),
            Chapter.is_active.is_(True),
        )
    ).all()
    by_slug = {row.slug: row.id for row in rows}
    return [
        by_slug[slug]
        for slug in chapter.chapter_slugs
        if slug in by_slug
    ]


def ordered_pool(
    db: Session,
    subject_id: uuid.UUID,
    category: SscMathsCategory,
    chapter: SscMathsChapter,
    difficulty: Difficulty,
) -> list[Question]:
    """Return valid category questions for a chapter/difficulty in stable order.

    PYQ rows are excluded unless ``SSC_MATHS_INCLUDE_PYQ`` is enabled.
    """
    chapter_ids = _chapter_ids(db, subject_id, category, chapter)
    if not chapter_ids:
        return []
    query = (
        select(Question)
        .where(
            Question.chapter_id.in_(chapter_ids),
            Question.is_active.is_(True),
            Question.difficulty == difficulty,
        )
        .options(joinedload(Question.options))
        .order_by(Question.created_at, Question.id)
    )
    if not SSC_MATHS_INCLUDE_PYQ:
        query = query.where(Question.is_pyq.is_(False))
    questions = db.execute(query).scalars().unique().all()
    return valid_questions(list(questions))


def _slice_available(length: int, offset: int, size: int) -> int:
    return max(0, min(size, length - offset))


def _pools_for_subject(
    db: Session, subject_id: uuid.UUID
) -> tuple[
    dict[str, uuid.UUID],
    dict[str, dict[str, list[uuid.UUID]]],
    dict[str, dict[str, dict[Difficulty, list[Question]]]],
]:
    slug_by_category = {
        category.key: category.subcategory_slug
        for category in SSC_MATHS_CATEGORIES
    }
    subcategory_rows = db.execute(
        select(Subcategory.id, Subcategory.slug).where(
            Subcategory.subject_id == subject_id,
            Subcategory.slug.in_(list(slug_by_category.values())),
            Subcategory.is_active.is_(True),
        )
    ).all()
    subcategory_id_by_slug = {row.slug: row.id for row in subcategory_rows}
    category_key_by_subcategory_id = {
        subcategory_id_by_slug[category.subcategory_slug]: category.key
        for category in SSC_MATHS_CATEGORIES
        if category.subcategory_slug in subcategory_id_by_slug
    }

    ids_by_category: dict[str, dict[str, list[uuid.UUID]]] = {
        category.key: {chapter.key: [] for chapter in category.chapters}
        for category in SSC_MATHS_CATEGORIES
    }
    pools: dict[str, dict[str, dict[Difficulty, list[Question]]]] = {
        category.key: {
            chapter.key: {difficulty: [] for difficulty in DIFFICULTY_ORDER}
            for chapter in category.chapters
        }
        for category in SSC_MATHS_CATEGORIES
    }
    if not category_key_by_subcategory_id:
        return subcategory_id_by_slug, ids_by_category, pools

    chapter_rows = db.execute(
        select(Chapter.id, Chapter.slug, Chapter.subcategory_id).where(
            Chapter.subject_id == subject_id,
            Chapter.subcategory_id.in_(list(category_key_by_subcategory_id)),
            Chapter.is_active.is_(True),
        )
    ).all()
    chapter_by_category_slug = {
        (category.key, slug): chapter
        for category in SSC_MATHS_CATEGORIES
        for chapter in category.chapters
        for slug in chapter.chapter_slugs
    }
    question_chapter_key: dict[uuid.UUID, tuple[str, str]] = {}
    for row in chapter_rows:
        category_key = category_key_by_subcategory_id.get(row.subcategory_id)
        if category_key is None:
            continue
        chapter = chapter_by_category_slug.get((category_key, row.slug))
        if chapter is None:
            continue
        ids_by_category[category_key][chapter.key].append(row.id)
        question_chapter_key[row.id] = (category_key, chapter.key)

    if question_chapter_key:
        query = (
            select(Question)
            .where(
                Question.chapter_id.in_(list(question_chapter_key)),
                Question.is_active.is_(True),
                Question.difficulty.in_(DIFFICULTY_ORDER),
            )
            .options(joinedload(Question.options))
            .order_by(Question.created_at, Question.id)
        )
        if not SSC_MATHS_INCLUDE_PYQ:
            query = query.where(Question.is_pyq.is_(False))
        questions = db.execute(query).scalars().unique().all()
        for question in valid_questions(list(questions)):
            keys = question_chapter_key.get(question.chapter_id)
            if keys is None:
                continue
            category_key, chapter_key = keys
            pools[category_key][chapter_key][question.difficulty].append(question)
    return subcategory_id_by_slug, ids_by_category, pools


def _chapter_catalog_entry(
    chapter: SscMathsChapter,
    chapter_ids: list[uuid.UUID],
    chapter_pools: dict[Difficulty, list[Question]],
) -> dict:
    total_question_count = sum(len(pool) for pool in chapter_pools.values())
    difficulties: list[dict] = []
    for difficulty in DIFFICULTY_ORDER:
        pool = chapter_pools[difficulty]
        sections = []
        for number, (offset, size) in enumerate(
            zip(SECTION_OFFSETS, SECTION_SIZES, strict=True), start=1
        ):
            available = _slice_available(len(pool), offset, size)
            sections.append({
                "number": number,
                "target_count": size,
                "available_count": available,
                "duration_seconds": size * SSC_SECONDS_PER_QUESTION,
                "can_start": available >= size,
                "section_filter": None,  # filled by the category builder
            })
        difficulties.append({
            "level": difficulty.value,
            "label": DIFFICULTY_LABELS[difficulty],
            "available_question_count": len(pool),
            "sections": sections,
        })

    mixed_tests = []
    for number in range(1, MIXED_TEST_COUNT + 1):
        offset = (number - 1) * MIXED_QUESTIONS_PER_DIFFICULTY
        available = sum(
            _slice_available(
                len(chapter_pools[difficulty]),
                offset,
                MIXED_QUESTIONS_PER_DIFFICULTY,
            )
            for difficulty in DIFFICULTY_ORDER
        )
        mixed_tests.append({
            "number": number,
            "target_count": MIXED_TEST_SIZE,
            "available_count": available,
            "duration_seconds": MIXED_TEST_SIZE * SSC_SECONDS_PER_QUESTION,
            "can_start": available >= MIXED_TEST_SIZE,
            "section_filter": None,  # filled by the category builder
        })

    return {
        "key": chapter.key,
        "name": chapter.name,
        "chapter_id": str(chapter_ids[0]) if chapter_ids else None,
        "chapter_slugs": list(chapter.chapter_slugs),
        "total_question_count": total_question_count,
        "difficulties": difficulties,
        "mixed_tests": mixed_tests,
    }


def build_ssc_maths_catalog(db: Session, subject_id: uuid.UUID) -> dict:
    """Build availability for both SSC Maths categories and all their chapters."""
    subcategory_id_by_slug, ids_by_category, pools = _pools_for_subject(
        db, subject_id
    )
    categories: list[dict] = []
    for category in SSC_MATHS_CATEGORIES:
        chapters: list[dict] = []
        for chapter in category.chapters:
            entry = _chapter_catalog_entry(
                chapter,
                ids_by_category[category.key][chapter.key],
                pools[category.key][chapter.key],
            )
            for level in entry["difficulties"]:
                for section in level["sections"]:
                    section["section_filter"] = _section_name(
                        category, chapter.key, Difficulty(level["level"]), section["number"]
                    )
            for test in entry["mixed_tests"]:
                test["section_filter"] = _mixed_name(
                    category, chapter.key, test["number"]
                )
            chapters.append(entry)

        subcategory_id = subcategory_id_by_slug.get(category.subcategory_slug)
        categories.append({
            "key": category.key,
            "name": category.name,
            "slug": category.subcategory_slug,
            "subcategory_id": str(subcategory_id) if subcategory_id else None,
            "chapter_count": len(chapters),
            "total_question_count": sum(
                chapter["total_question_count"] for chapter in chapters
            ),
            "chapters": chapters,
        })

    return {
        "subject_id": str(subject_id),
        "seconds_per_question": SSC_SECONDS_PER_QUESTION,
        "section_sizes": list(SECTION_SIZES),
        "mixed_test_count": MIXED_TEST_COUNT,
        "categories": categories,
    }
