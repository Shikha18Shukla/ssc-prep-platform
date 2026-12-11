"""Focused tests for the guarded, insert-only question synchronization tool."""

import enum
import uuid

import pytest
from sqlalchemy import Boolean, Integer, String, Text, Uuid, create_engine, text
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.exc import OperationalError
from sqlalchemy.pool import StaticPool

from app.scripts.neon_beta_db import BetaDatabaseError, _safe_postgres_diagnostic
from app.scripts.question_sync import (
    CATALOG_CONFIRMATION,
    INSERT_BATCH_SIZE,
    OPTION_BATCH_SIZE,
    OPTION_INSERT_COLUMNS,
    PRODUCTION_CONFIRMATION,
    QUESTION_INSERT_COLUMNS,
    _column_type_token,
    _execute_production,
    _normalize_bind_value,
    _parameter_summary,
    _stable_option_id,
    _stable_question_id,
    apply_catalog_plan,
    apply_insert_plan,
    build_catalog_insert_plan,
    build_duplicate_audit,
    build_insert_plan,
    build_integrity_audit,
    build_reconciliation,
    collect_chapter_question_index,
    load_catalog,
    main,
    question_fingerprint,
    valid_options,
)


def _engine():
    return create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )


def _schema(engine, *, with_questions: bool = True) -> None:
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE exams (id TEXT PRIMARY KEY, name TEXT, slug TEXT)"))
        connection.execute(text("CREATE TABLE subjects (id TEXT PRIMARY KEY, exam_id TEXT, name TEXT, slug TEXT)"))
        connection.execute(text("CREATE TABLE subcategories (id TEXT PRIMARY KEY, subject_id TEXT, name TEXT, slug TEXT)"))
        connection.execute(text(
            "CREATE TABLE chapters (id TEXT PRIMARY KEY, subject_id TEXT, subcategory_id TEXT, name TEXT, slug TEXT)"
        ))
        if with_questions:
            connection.execute(text(
                """
                CREATE TABLE questions (
                    id TEXT PRIMARY KEY, chapter_id TEXT, question_text TEXT,
                    image_url TEXT, explanation TEXT, difficulty TEXT,
                    is_pyq BOOLEAN, pyq_year INTEGER, pyq_exam_name TEXT, source TEXT,
                    is_active BOOLEAN, section TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            ))
            connection.execute(text(
                """
                CREATE TABLE question_options (
                    id TEXT PRIMARY KEY, question_id TEXT, option_key TEXT,
                    option_text TEXT, display_order INTEGER, is_correct BOOLEAN
                )
                """
            ))


def _catalog(connection, exam_id, exam_slug, subject_id, subject_slug, chapter_id, chapter_slug, chapter_name=None):
    connection.execute(
        text("INSERT INTO exams (id, name, slug) VALUES (:id, :name, :slug) ON CONFLICT (id) DO NOTHING"),
        {"id": exam_id, "name": exam_slug.upper(), "slug": exam_slug},
    )
    connection.execute(
        text("INSERT INTO subjects (id, exam_id, name, slug) VALUES (:id, :exam, :name, :slug) ON CONFLICT (id) DO NOTHING"),
        {"id": subject_id, "exam": exam_id, "name": subject_slug.replace("-", " ").title(), "slug": subject_slug},
    )
    connection.execute(
        text("INSERT INTO chapters (id, subject_id, name, slug) VALUES (:id, :subject, :name, :slug)"),
        {
            "id": chapter_id,
            "subject": subject_id,
            "name": chapter_name or chapter_slug.replace("-", " ").title(),
            "slug": chapter_slug,
        },
    )


def _question(connection, question_id, chapter_id, stem, options, section=None, active=True, is_pyq=False, difficulty="EASY"):
    connection.execute(
        text(
            "INSERT INTO questions (id, chapter_id, question_text, difficulty, is_pyq, is_active, section) "
            "VALUES (:id, :chapter, :stem, :difficulty, :pyq, :active, :section)"
        ),
        {
            "id": question_id,
            "chapter": chapter_id,
            "stem": stem,
            "difficulty": difficulty,
            "pyq": is_pyq,
            "active": active,
            "section": section,
        },
    )
    for order, (key, option_text, is_correct) in enumerate(options, start=1):
        connection.execute(
            text(
                "INSERT INTO question_options (id, question_id, option_key, option_text, display_order, is_correct) "
                "VALUES (:id, :question, :key, :text, :order, :correct)"
            ),
            {
                "id": f"{question_id}-{key}",
                "question": question_id,
                "key": key,
                "text": option_text,
                "order": order,
                "correct": is_correct,
            },
        )


OPTIONS = [("A", "Option A", True), ("B", "Option B", False),
           ("C", "Option C", False), ("D", "Option D", False)]


def test_fingerprint_is_stable_across_formatting_and_option_order():
    first = question_fingerprint(
        "  What is  2 + 2? ",
        [("A", "4", True), ("B", "3", False), ("C", "5", False), ("D", "6", False)],
    )
    reordered = question_fingerprint(
        "what is 2 + 2?",
        [("d", "6", False), ("b", "3", False), ("a", "4", True), ("c", "5", False)],
    )
    different_answer = question_fingerprint(
        "What is 2 + 2?",
        [("A", "4", False), ("B", "3", True), ("C", "5", False), ("D", "6", False)],
    )

    assert first == reordered
    assert first != different_answer


def test_fingerprint_normalizes_unicode_and_distinguishes_image_presence():
    composed = "Caf\u00e9 question"
    decomposed = "Cafe\u0301 question"

    assert question_fingerprint(composed, OPTIONS) == question_fingerprint(decomposed, OPTIONS)
    assert question_fingerprint("Q", OPTIONS, None) != question_fingerprint("Q", OPTIONS, "/a.png")
    assert question_fingerprint("Q", OPTIONS, "/a.png") == question_fingerprint("Q", OPTIONS, "/b.png")


def test_valid_options_requires_single_answer_and_complete_mcq():
    assert valid_options(OPTIONS)
    assert valid_options(OPTIONS + [("E", "Option E", False)])
    assert not valid_options(OPTIONS[:3])
    assert not valid_options(OPTIONS + [("E", "", False)])
    assert not valid_options([("A", "1", True), ("A", "2", False), ("B", "3", False), ("C", "4", False)])
    assert not valid_options([("A", "1", True), ("B", "2", True), ("C", "3", False), ("D", "4", False)])


def test_reconciliation_uses_natural_keys_and_attributes_missing_questions():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "reasoning", "c1", "analogy")
        _catalog(connection, "e1", "ssc", "s2", "gk-gs", "c2", "introduction", "Introduction A")
        _catalog(connection, "e1", "ssc", "s2", "gk-gs", "c3", "introduction", "Introduction B")
        _catalog(connection, "e1", "ssc", "s2", "gk-gs", "c4", "introduction", "Introduction C")
        _catalog(connection, "e1", "ssc", "s1", "reasoning", "c5", "mystery")
        _catalog(connection, "e1", "ssc", "s3", "english", "c6", "noun")
        _question(connection, "q1", "c1", "Shared question", OPTIONS, "ssc_reasoning_analogy_part_1")
        _question(connection, "q2", "c1", "Second question", OPTIONS, "ssc_reasoning_analogy_part_1")
        _question(connection, "q3", "c1", "Third question", OPTIONS, "ssc_reasoning_analogy_part_2")
        _question(connection, "q4", "c5", "Mystery question", OPTIONS)
        _question(connection, "q5", "c6", "Noun question", OPTIONS)
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc1", "analogy")
        _catalog(connection, "p1", "ssc", "ps2", "gk-gs", "pc2", "introduction", "Production Introduction")
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc3", "extra")
        _question(connection, "p-q1", "pc1", "Shared question", OPTIONS)
        _question(connection, "p-q2", "pc1", "Production only question", OPTIONS)

    try:
        with local.connect() as local_connection:
            local_catalog = load_catalog(local_connection)
            local_index = collect_chapter_question_index(local_connection)
        with production.connect() as production_connection:
            production_catalog = load_catalog(production_connection)
            production_index = collect_chapter_question_index(production_connection)
    finally:
        local.dispose()
        production.dispose()

    reconciliation = build_reconciliation(
        local_catalog, production_catalog, local_index, production_index
    )
    entries = {
        f"{entry['exam']}/{entry['subject']}/{entry['chapter']}": entry
        for entry in reconciliation["chapters"]
    }

    analogy = entries["ssc/reasoning/analogy"]
    assert analogy["status"] == "needs_question_import"
    assert analogy["local_active"] == 3
    assert analogy["production_active"] == 2
    assert analogy["missing_active_questions"] == 2
    assert analogy["existing_active_questions"] == 1
    assert analogy["production_only_active_questions"] == 1
    assert analogy["section_mismatches"] == 1
    assert entries["ssc/gk-gs/introduction"]["status"] == "manual_mapping_required"
    assert entries["ssc/reasoning/mystery"]["status"] == "missing_chapter_in_production"
    assert entries["ssc/reasoning/mystery"]["missing_active_questions"] == 1
    assert reconciliation["missing_subjects"] == ["ssc/english"]
    assert reconciliation["production_only_chapters"] == ["ssc/reasoning/extra"]
    assert reconciliation["totals"]["local_active"] == 5
    assert reconciliation["totals"]["production_active"] == 2
    assert reconciliation["totals"]["missing_active_questions"] == 4
    assert reconciliation["totals"]["existing_active_questions"] == 1
    assert reconciliation["totals"]["production_only_active_questions"] == 1

    plan = build_insert_plan(reconciliation, local_index, production_index, local_catalog)
    assert len(plan["inserts"]) == 2
    assert plan["inserts"][0]["key"] == "ssc/reasoning/analogy"
    assert {blocked["key"] for blocked in plan["blocked"]} == {
        "ssc/gk-gs/introduction",
        "ssc/reasoning/mystery",
        "ssc/english/noun",
    }


def test_apply_insert_plan_is_idempotent_and_never_overwrites():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "reasoning", "c1", "analogy")
        _question(connection, "q1", "c1", "New question", OPTIONS, "ssc_reasoning_analogy_part_1")
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc1", "analogy")
        _question(connection, "existing", "pc1", "Existing question", OPTIONS)

    try:
        with local.connect() as local_connection:
            local_catalog = load_catalog(local_connection)
            local_index = collect_chapter_question_index(local_connection)
        with production.connect() as production_connection:
            production_catalog = load_catalog(production_connection)
            production_index = collect_chapter_question_index(production_connection)
        reconciliation = build_reconciliation(
            local_catalog, production_catalog, local_index, production_index
        )
        plan = build_insert_plan(reconciliation, local_index, production_index, local_catalog)
        assert len(plan["inserts"]) == 1

        with local.connect() as local_connection:
            with production.begin() as production_connection:
                with pytest.raises(BetaDatabaseError):
                    apply_insert_plan(
                        local_connection, production_connection, plan, "wrong confirmation"
                    )
            with production.connect() as check:
                assert check.execute(text("SELECT count(*) FROM questions")).scalar_one() == 1

            with production.begin() as production_connection:
                result = apply_insert_plan(
                    local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                )
            assert result == {
                "inserted_questions": 1,
                "skipped_questions": 0,
                "inserted_options": 4,
            }
            with production.begin() as production_connection:
                replay = apply_insert_plan(
                    local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                )
            assert replay["inserted_questions"] == 0
            assert replay["skipped_questions"] == 1

        with production.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM questions")).scalar_one() == 2
            assert connection.execute(text("SELECT count(*) FROM question_options")).scalar_one() == 8
            existing = connection.execute(
                text("SELECT question_text FROM questions WHERE id = 'existing'")
            ).scalar_one()
            assert existing == "Existing question"
    finally:
        local.dispose()
        production.dispose()


def _plan_for(local, production, **filters):
    with local.connect() as local_connection:
        local_catalog = load_catalog(local_connection)
        local_index = collect_chapter_question_index(local_connection)
    with production.connect() as production_connection:
        production_catalog = load_catalog(production_connection)
        production_index = collect_chapter_question_index(production_connection)
    reconciliation = build_reconciliation(
        local_catalog, production_catalog, local_index, production_index
    )
    return build_insert_plan(
        reconciliation, local_index, production_index, local_catalog, **filters
    )


def test_apply_detects_deterministic_id_conflict_instead_of_silent_skip():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "reasoning", "c1", "analogy")
        _question(connection, "q1", "c1", "New question", OPTIONS)
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc1", "analogy")

    plan = _plan_for(local, production)
    assert len(plan["inserts"]) == 1
    conflict_id = str(
        _stable_question_id(
            plan["inserts"][0]["production_chapter_id"], plan["inserts"][0]["fingerprint"]
        )
    )
    with production.begin() as connection:
        _question(connection, conflict_id, "pc1", "Different question", OPTIONS)

    try:
        with local.connect() as local_connection:
            with pytest.raises(BetaDatabaseError) as error:
                with production.begin() as production_connection:
                    apply_insert_plan(
                        local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                    )
        assert error.value.code == "DETERMINISTIC_ID_CONFLICT"
        with production.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM questions")).scalar_one() == 1
    finally:
        local.dispose()
        production.dispose()


def test_apply_rolls_back_entire_transaction_when_a_row_fails():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "reasoning", "c1", "analogy")
        _question(connection, "a-good", "c1", "Good question", OPTIONS)
        _question(connection, "b-good", "c1", "Second good question", OPTIONS)
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc1", "analogy")

    plan = _plan_for(local, production)
    assert len(plan["inserts"]) == 2
    plan["inserts"][1]["production_chapter_id"] = "missing-chapter"

    try:
        with local.connect() as local_connection:
            with pytest.raises(BetaDatabaseError) as error:
                with production.begin() as production_connection:
                    apply_insert_plan(
                        local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                    )
        assert error.value.code == "PRODUCTION_CHAPTER_MISSING"
        with production.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM questions")).scalar_one() == 0
            assert connection.execute(text("SELECT count(*) FROM question_options")).scalar_one() == 0
    finally:
        local.dispose()
        production.dispose()


def test_apply_rejects_missing_production_chapter_reference():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "reasoning", "c1", "analogy")
        _question(connection, "q1", "c1", "New question", OPTIONS)
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc1", "analogy")

    plan = _plan_for(local, production)
    plan["inserts"][0]["production_chapter_id"] = "missing-chapter"

    try:
        with local.connect() as local_connection:
            with pytest.raises(BetaDatabaseError) as error:
                with production.begin() as production_connection:
                    apply_insert_plan(
                        local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                    )
        assert error.value.code == "PRODUCTION_CHAPTER_MISSING"
        with production.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM questions")).scalar_one() == 0
    finally:
        local.dispose()
        production.dispose()


def test_apply_preserves_all_question_metadata_and_touches_only_question_tables():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "reasoning", "c1", "analogy")
        _question(connection, "q1", "c1", "New question", OPTIONS)
        connection.execute(text(
            "UPDATE questions SET difficulty='MEDIUM', explanation='Kept explanation', "
            "source='Kept source', is_pyq=true, pyq_year=2023, pyq_exam_name='SSC CGL', "
            "image_url='/images/q1.png' WHERE id='q1'"
        ))
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc1", "analogy")

    plan = _plan_for(local, production)
    try:
        with local.connect() as local_connection:
            with production.begin() as production_connection:
                result = apply_insert_plan(
                    local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                )
        assert result["inserted_questions"] == 1
        with production.connect() as connection:
            row = connection.execute(text(
                "SELECT chapter_id, difficulty, explanation, source, is_pyq, pyq_year, "
                "pyq_exam_name, is_active, section, image_url FROM questions"
            )).mappings().one()
            assert row["chapter_id"] == "pc1"
            assert row["difficulty"] == "MEDIUM"
            assert row["explanation"] == "Kept explanation"
            assert row["source"] == "Kept source"
            assert bool(row["is_pyq"]) is True
            assert row["pyq_year"] == 2023
            assert row["pyq_exam_name"] == "SSC CGL"
            assert bool(row["is_active"]) is True
            assert row["section"] is None
            assert row["image_url"] == "/images/q1.png"
            assert connection.execute(text("SELECT count(*) FROM exams")).scalar_one() == 1
            assert connection.execute(text("SELECT count(*) FROM chapters")).scalar_one() == 1
    finally:
        local.dispose()
        production.dispose()


def _scoped_chapter(connection, chapter_id, subject_id, subcategory_id, slug, name):
    connection.execute(
        text(
            "INSERT INTO chapters (id, subject_id, subcategory_id, name, slug) "
            "VALUES (:id, :subject, :sub, :name, :slug)"
        ),
        {"id": chapter_id, "subject": subject_id, "sub": subcategory_id, "name": name, "slug": slug},
    )


def _catalog_fixtures(
    production_introduction_scope: str = "economics",
    production_subcategories: tuple[str, ...] = ("economics", "geography", "history"),
):
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        connection.execute(text("INSERT INTO exams (id, name, slug) VALUES ('e1', 'SSC', 'ssc')"))
        connection.execute(text("INSERT INTO subjects (id, exam_id, name, slug) VALUES ('s-eng', 'e1', 'English', 'english')"))
        connection.execute(text("INSERT INTO subjects (id, exam_id, name, slug) VALUES ('s-gk', 'e1', 'GK / GS', 'gk-gs')"))
        for sub_id, slug in (("sub-econ", "economics"), ("sub-geo", "geography"), ("sub-hist", "history")):
            connection.execute(
                text("INSERT INTO subcategories (id, subject_id, name, slug) VALUES (:id, 's-gk', :name, :slug)"),
                {"id": sub_id, "name": slug.title(), "slug": slug},
            )
        _scoped_chapter(connection, "c-adj", "s-eng", None, "adjective", "Adjective")
        _scoped_chapter(connection, "c-noun", "s-eng", None, "noun", "Noun")
        _scoped_chapter(connection, "c-econ", "s-gk", "sub-econ", "introduction", "Introduction")
        _scoped_chapter(connection, "c-geo", "s-gk", "sub-geo", "introduction", "Introduction")
        _scoped_chapter(connection, "c-hist", "s-gk", "sub-hist", "introduction", "Introduction")
    with production.begin() as connection:
        connection.execute(text("INSERT INTO exams (id, name, slug) VALUES ('p1', 'SSC', 'ssc')"))
        connection.execute(text("INSERT INTO subjects (id, exam_id, name, slug) VALUES ('ps-gk', 'p1', 'GK / GS', 'gk-gs')"))
        for scope in production_subcategories:
            connection.execute(
                text("INSERT INTO subcategories (id, subject_id, name, slug) VALUES (:id, 'ps-gk', :name, :slug)"),
                {"id": f"p-{scope[:4]}", "name": scope.title(), "slug": scope},
            )
        if production_introduction_scope != "economics":
            connection.execute(
                text("INSERT INTO subcategories (id, subject_id, name, slug) VALUES ('p-misc', 'ps-gk', 'Misc', :slug)"),
                {"slug": production_introduction_scope},
            )
        subcategory = (
            f"p-{production_introduction_scope[:4]}"
            if production_introduction_scope in production_subcategories
            else "p-misc"
        )
        _scoped_chapter(connection, "p-intro", "ps-gk", subcategory, "introduction", "Introduction")
    return local, production


def test_catalog_plan_is_insert_only_and_resolves_introduction_by_subcategory():
    local, production = _catalog_fixtures()
    try:
        with local.connect() as local_connection:
            local_catalog = load_catalog(local_connection)
        with production.connect() as production_connection:
            production_catalog = load_catalog(production_connection)
    finally:
        local.dispose()
        production.dispose()

    plan = build_catalog_insert_plan(local_catalog, production_catalog)
    assert [subject["subject"] for subject in plan["subjects"]] == ["english"]
    assert plan["skipped_subjects"] == 1
    assert plan["skipped_chapters"] == 1
    assert plan["conflicts"] == []
    assert sorted(item["scope"] for item in plan["chapters"] if item["subject"] == "gk-gs") == [
        "geography",
        "history",
    ]
    assert len(plan["chapters"]) == 4


def test_catalog_plan_refuses_unverified_production_introduction_scope():
    local, production = _catalog_fixtures(production_introduction_scope="misc")
    try:
        with local.connect() as local_connection:
            local_catalog = load_catalog(local_connection)
        with production.connect() as production_connection:
            production_catalog = load_catalog(production_connection)
            plan = build_catalog_insert_plan(local_catalog, production_catalog)
            with pytest.raises(BetaDatabaseError) as error:
                with production.begin() as production_connection:
                    apply_catalog_plan(production_connection, plan, CATALOG_CONFIRMATION)
    finally:
        local.dispose()
        production.dispose()

    assert any(
        conflict["reason"] == "unverified_production_scope:misc"
        for conflict in plan["conflicts"]
    )
    assert error.value.code == "CATALOG_MAPPING_UNRESOLVED"


def test_catalog_apply_is_idempotent_and_preserves_existing_rows():
    local, production = _catalog_fixtures()
    try:
        with local.connect() as local_connection:
            local_catalog = load_catalog(local_connection)
        with production.connect() as production_connection:
            production_catalog = load_catalog(production_connection)
        plan = build_catalog_insert_plan(local_catalog, production_catalog)

        with pytest.raises(BetaDatabaseError):
            with production.begin() as production_connection:
                apply_catalog_plan(production_connection, plan, "wrong")

        with production.begin() as production_connection:
            result = apply_catalog_plan(production_connection, plan, CATALOG_CONFIRMATION)
        assert result == {
            "inserted_subjects": 1,
            "skipped_subjects": 0,
            "inserted_subcategories": 0,
            "skipped_subcategories": 0,
            "inserted_chapters": 4,
            "skipped_chapters": 0,
        }
        with production.begin() as production_connection:
            replay = apply_catalog_plan(production_connection, plan, CATALOG_CONFIRMATION)
        assert replay == {
            "inserted_subjects": 0,
            "skipped_subjects": 1,
            "inserted_subcategories": 0,
            "skipped_subcategories": 0,
            "inserted_chapters": 0,
            "skipped_chapters": 4,
        }
        with production.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM chapters")).scalar_one() == 5
            assert connection.execute(
                text("SELECT name FROM chapters WHERE id = 'p-intro'")
            ).scalar_one() == "Introduction"
            new_ids = {
                row[0]
                for row in connection.execute(
                    text("SELECT id FROM chapters WHERE id <> 'p-intro'")
                ).all()
            }
            assert new_ids.isdisjoint({"c-adj", "c-noun", "c-econ", "c-geo", "c-hist"})
    finally:
        local.dispose()
        production.dispose()


def test_catalog_apply_inserts_missing_subcategories_before_chapters():
    local, production = _catalog_fixtures(production_subcategories=("economics",))
    try:
        with local.connect() as local_connection:
            local_catalog = load_catalog(local_connection)
        with production.connect() as production_connection:
            production_catalog = load_catalog(production_connection)
        plan = build_catalog_insert_plan(local_catalog, production_catalog)
        assert plan["conflicts"] == []
        assert [item["slug"] for item in plan["subcategories"]] == ["geography", "history"]
        assert plan["skipped_subcategories"] == 1

        with production.begin() as production_connection:
            result = apply_catalog_plan(production_connection, plan, CATALOG_CONFIRMATION)
        assert result["inserted_subcategories"] == 2
        assert result["inserted_chapters"] == 4

        with production.connect() as connection:
            rows = connection.execute(text(
                "SELECT id, subject_id, slug FROM subcategories "
                "WHERE slug IN ('geography', 'history') ORDER BY slug"
            )).all()
            assert [row[2] for row in rows] == ["geography", "history"]
            assert all(row[1] == "ps-gk" for row in rows)
            assert {row[0] for row in rows}.isdisjoint({"sub-geo", "sub-hist"})
            assert connection.execute(text(
                "SELECT count(*) FROM chapters WHERE subcategory_id IN "
                "(SELECT id FROM subcategories WHERE slug IN ('geography', 'history'))"
            )).scalar_one() == 2
    finally:
        local.dispose()
        production.dispose()


def test_batch_filters_scope_inserts_and_reject_empty_or_foreign_batches():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "reasoning", "c1", "analogy")
        _catalog(connection, "e1", "ssc", "s2", "english", "c2", "noun")
        _question(connection, "q1", "c1", "Reasoning question", OPTIONS)
        _question(connection, "q2", "c2", "English question", OPTIONS)
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc1", "analogy")
        _catalog(connection, "p2", "ssc", "ps2", "english", "pc2", "noun")

    try:
        plan = _plan_for(local, production, exam="ssc", subject="reasoning")
        assert {item["key"] for item in plan["inserts"]} == {"ssc/reasoning/analogy"}
        assert plan["matched_chapter_keys"] == ["ssc/reasoning/analogy"]

        empty = _plan_for(local, production, exam="ssc", subject="gk-gs")
        with local.connect() as local_connection:
            with pytest.raises(BetaDatabaseError) as error:
                with production.begin() as production_connection:
                    apply_insert_plan(
                        local_connection, production_connection, empty, PRODUCTION_CONFIRMATION
                    )
        assert error.value.code == "BATCH_FILTER_EMPTY"

        plan["inserts"][0]["key"] = "ssc/english/noun"
        with local.connect() as local_connection:
            with pytest.raises(BetaDatabaseError) as error:
                with production.begin() as production_connection:
                    apply_insert_plan(
                        local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                    )
        assert error.value.code == "BATCH_FILTER_VIOLATION"
    finally:
        local.dispose()
        production.dispose()


def test_invalid_option_records_are_excluded_from_inserts_and_reported():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "reasoning", "c1", "analogy")
        _question(connection, "q-good", "c1", "Good question", OPTIONS)
        _question(
            connection,
            "q-bad",
            "c1",
            "Bad question",
            [("A", "1", True), ("B", "2", True), ("C", "3", False), ("D", "4", False)],
        )
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc1", "analogy")

    try:
        plan = _plan_for(local, production)
        assert [item["local_question_id"] for item in plan["inserts"]] == ["q-good"]
        assert len(plan["excluded_invalid"]) == 1
        assert plan["excluded_invalid"][0]["local_question_id"] == "q-bad"
        assert "correct_answer_count:2" in plan["excluded_invalid"][0]["reasons"]

        with local.connect() as local_connection:
            with production.begin() as production_connection:
                result = apply_insert_plan(
                    local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                )
        assert result["inserted_questions"] == 1
    finally:
        local.dispose()
        production.dispose()


def test_duplicate_audit_prefers_active_valid_representative():
    local = _engine()
    _schema(local)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "reasoning", "c1", "analogy")
        _question(connection, "a-inactive", "c1", "Same question", OPTIONS, active=False)
        _question(connection, "b-active", "c1", "Same question", OPTIONS, active=True)

    try:
        with local.connect() as connection:
            catalog = load_catalog(connection)
            index = collect_chapter_question_index(connection)
    finally:
        local.dispose()

    groups = build_duplicate_audit(catalog, index)
    assert len(groups) == 1
    group = groups[0]
    assert group["record_count"] == 2
    assert group["active_count"] == 1
    assert group["retained_question_id"] == "b-active"
    assert group["duplicate_question_ids"] == ["a-inactive"]
    fingerprint = group["fingerprint"]
    assert index["c1"]["fingerprints"][fingerprint]["id"] == "b-active"


def test_blocked_manual_mapping_questions_are_explicitly_counted():
    local, production = _catalog_fixtures()
    with local.begin() as connection:
        _question(connection, "blocked-q", "c-econ", "Blocked question", OPTIONS)
    try:
        with local.connect() as local_connection:
            local_catalog = load_catalog(local_connection)
            local_index = collect_chapter_question_index(local_connection)
        with production.connect() as production_connection:
            production_catalog = load_catalog(production_connection)
            production_index = collect_chapter_question_index(production_connection)
    finally:
        local.dispose()
        production.dispose()

    reconciliation = build_reconciliation(
        local_catalog, production_catalog, local_index, production_index
    )
    entry = next(
        entry
        for entry in reconciliation["chapters"]
        if (entry["exam"], entry["subject"], entry["chapter"]) == ("ssc", "gk-gs", "introduction")
    )
    assert entry["status"] == "manual_mapping_required"
    assert entry["blocked_active_questions"] == 1
    assert entry["missing_active_questions"] == 0
    assert reconciliation["totals"]["manual_mapping_active_questions"] == 1

    plan = build_insert_plan(reconciliation, local_index, production_index, local_catalog)
    blocked = next(item for item in plan["blocked"] if item["key"] == "ssc/gk-gs/introduction")
    assert blocked["blocked_active_questions"] == 1


def test_plan_treats_catalog_chapter_with_zero_questions_as_empty_index():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "english", "c-empty", "introduction", "Introduction")
        _catalog(connection, "e1", "ssc", "s1", "english", "c-adj", "adjective")
        _question(connection, "q1", "c-adj", "Adjective question", OPTIONS)
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "english", "pc-empty", "introduction", "Introduction")
        _catalog(connection, "p1", "ssc", "ps1", "english", "pc-adj", "adjective")

    try:
        plan = _plan_for(local, production, exam="ssc", subject="english")
    finally:
        local.dispose()
        production.dispose()

    assert plan["blocked"] == []
    assert {item["key"] for item in plan["inserts"]} == {"ssc/english/adjective"}


def test_plan_blocks_chapter_id_absent_from_catalog_instead_of_keyerror():
    local_catalog = {
        "chapters": {("ssc", "english", "adjective"): [{"id": "known-id", "name": "Adjective"}]}
    }
    reconciliation = {
        "chapters": [
            {
                "exam": "ssc",
                "subject": "english",
                "chapter": "ghost",
                "local_chapter_ids": ["ghost-id"],
                "production_chapter_ids": ["production-id"],
                "status": "needs_question_import",
                "local_active": 2,
                "missing_active_questions": 2,
                "blocked_active_questions": 0,
            }
        ]
    }

    plan = build_insert_plan(reconciliation, {}, {}, local_catalog)

    assert plan["inserts"] == []
    assert plan["blocked"] == [
        {
            "key": "ssc/english/ghost",
            "reason": "local_chapter_not_in_catalog",
            "blocked_active_questions": 2,
        }
    ]


def test_apply_preflight_blocks_unsupported_difficulty_before_insert(monkeypatch):
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "english", "c1", "adjective")
        _question(connection, "q1", "c1", "Advanced question", OPTIONS, difficulty="ADVANCED")
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "english", "pc1", "adjective")

    plan = _plan_for(local, production)
    assert len(plan["inserts"]) == 1

    monkeypatch.setattr(
        "app.scripts.question_sync.production_difficulty_labels",
        lambda connection: {"EASY", "MEDIUM", "HARD"},
    )
    try:
        with local.connect() as local_connection:
            with pytest.raises(BetaDatabaseError) as error:
                with production.begin() as production_connection:
                    apply_insert_plan(
                        local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                    )
        assert error.value.code == "ENUM_VALUE_UNSUPPORTED"
        assert "ADVANCED=1" in str(error.value)
        assert "Advanced question" not in str(error.value)
        with production.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM questions")).scalar_one() == 0

        monkeypatch.setattr(
            "app.scripts.question_sync.production_difficulty_labels",
            lambda connection: {"EASY", "MEDIUM", "HARD", "ADVANCED"},
        )
        with local.connect() as local_connection:
            with production.begin() as production_connection:
                result = apply_insert_plan(
                    local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                )
        assert result["inserted_questions"] == 1
    finally:
        local.dispose()
        production.dispose()


def test_safe_postgres_diagnostic_reports_sqlstate_table_and_column_only():
    class Diagnostic:
        message_primary = "invalid input value for enum difficulty_level"
        table_name = "questions"
        column_name = "difficulty"
        constraint_name = None

    class FakePostgresError(Exception):
        sqlstate = "22P02"
        diag = Diagnostic()

    message = _safe_postgres_diagnostic(FakePostgresError())

    assert "SQLSTATE=22P02" in message
    assert "table_name=questions" in message
    assert "column_name=difficulty" in message


def test_audit_requires_process_database_url(monkeypatch, capsys):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    assert main(["audit"]) == 1

    error = capsys.readouterr().err
    assert "DATABASE_URL" in error


def test_apply_batches_uuid_ids_advanced_enum_nullable_pyq_and_options():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    chapter_id = str(uuid.uuid4())
    local_question_id = str(uuid.uuid4())
    with local.begin() as connection:
        _catalog(connection, str(uuid.uuid4()), "ssc", str(uuid.uuid4()), "english",
                 chapter_id, "adjective")
        _question(
            connection, local_question_id, chapter_id,
            "Advanced question", OPTIONS, difficulty="ADVANCED",
        )
    with production.begin() as connection:
        _catalog(connection, str(uuid.uuid4()), "ssc", str(uuid.uuid4()), "english",
                 chapter_id, "adjective")

    plan = _plan_for(local, production)
    assert len(plan["inserts"]) == 1
    item = plan["inserts"][0]
    expected_question_id = str(
        _stable_question_id(item["production_chapter_id"], item["fingerprint"])
    )

    try:
        with local.connect() as local_connection:
            with production.begin() as production_connection:
                result = apply_insert_plan(
                    local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                )
        assert result == {
            "inserted_questions": 1,
            "skipped_questions": 0,
            "inserted_options": 4,
        }
        with production.connect() as connection:
            row = connection.execute(text(
                "SELECT id, difficulty, pyq_year, pyq_exam_name FROM questions"
            )).mappings().one()
            assert row["id"] == expected_question_id
            assert uuid.UUID(row["id"]).version == 5
            assert row["difficulty"] == "ADVANCED"
            assert row["pyq_year"] is None
            assert row["pyq_exam_name"] is None
            option_ids = set(connection.execute(text(
                "SELECT id FROM question_options"
            )).scalars().all())
            assert option_ids == {
                str(_stable_option_id(uuid.UUID(expected_question_id), key))
                for key, _, _ in OPTIONS
            }
    finally:
        local.dispose()
        production.dispose()


def test_apply_batch_duplicate_retry_counts_skip_without_error():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "english", "c1", "adjective")
        _question(connection, "q1", "c1", "Duplicated question", OPTIONS)
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "english", "pc1", "adjective")

    plan = _plan_for(local, production)
    plan["inserts"].append(dict(plan["inserts"][0]))

    try:
        with local.connect() as local_connection:
            with production.begin() as production_connection:
                result = apply_insert_plan(
                    local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                )
        assert result == {
            "inserted_questions": 1,
            "skipped_questions": 1,
            "inserted_options": 4,
        }
        with production.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM questions")).scalar_one() == 1
            assert connection.execute(text("SELECT count(*) FROM question_options")).scalar_one() == 4
    finally:
        local.dispose()
        production.dispose()


def test_apply_spans_multiple_bounded_batches(monkeypatch):
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "english", "c1", "adjective")
        for index in range(3):
            _question(connection, f"q{index}", "c1", f"Question {index}", OPTIONS)
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "english", "pc1", "adjective")

    monkeypatch.setattr("app.scripts.question_sync.INSERT_BATCH_SIZE", 2)
    monkeypatch.setattr("app.scripts.question_sync.OPTION_BATCH_SIZE", 1)
    plan = _plan_for(local, production)

    try:
        with local.connect() as local_connection:
            with production.begin() as production_connection:
                result = apply_insert_plan(
                    local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                )
        assert result == {
            "inserted_questions": 3,
            "skipped_questions": 0,
            "inserted_options": 12,
        }
        with production.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM questions")).scalar_one() == 3
            assert connection.execute(text("SELECT count(*) FROM question_options")).scalar_one() == 12
    finally:
        local.dispose()
        production.dispose()


def test_apply_batch_rolls_back_question_when_option_insert_is_not_confirmed():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "english", "c1", "adjective")
        _question(connection, "q1", "c1", "New question", OPTIONS)
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "english", "pc1", "adjective")

    plan = _plan_for(local, production)
    item = plan["inserts"][0]
    question_id = str(
        _stable_question_id(item["production_chapter_id"], item["fingerprint"])
    )
    planted_option_id = str(_stable_option_id(uuid.UUID(question_id), "A"))
    with production.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO question_options (id, question_id, option_key, option_text, "
                "display_order, is_correct) VALUES (:id, 'other', 'A', 'planted', 1, true)"
            ),
            {"id": planted_option_id},
        )

    try:
        with local.connect() as local_connection:
            with pytest.raises(BetaDatabaseError) as error:
                with production.begin() as production_connection:
                    apply_insert_plan(
                        local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                    )
        assert error.value.code == "OPTION_INSERT_NOT_CONFIRMED"
        assert "Question 1" not in str(error.value)
        with production.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM questions")).scalar_one() == 0
            assert connection.execute(text("SELECT count(*) FROM question_options")).scalar_one() == 1
    finally:
        local.dispose()
        production.dispose()


def test_apply_schema_preflight_rejects_missing_insert_column():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "english", "c1", "adjective")
        _question(connection, "q1", "c1", "New question", OPTIONS)
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "english", "pc1", "adjective")
        connection.execute(text("ALTER TABLE questions DROP COLUMN pyq_exam_name"))

    plan = _plan_for(local, production)

    try:
        with local.connect() as local_connection:
            with pytest.raises(BetaDatabaseError) as error:
                with production.begin() as production_connection:
                    apply_insert_plan(
                        local_connection, production_connection, plan, PRODUCTION_CONFIRMATION
                    )
        assert error.value.code == "PRODUCTION_SCHEMA_MISMATCH"
        assert "questions.pyq_exam_name: column missing" in str(error.value)
        with production.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM questions")).scalar_one() == 0
    finally:
        local.dispose()
        production.dispose()


class _FailingProductionConnection:
    def execute(self, statement, params=None):
        raise OperationalError("INSERT INTO questions", params, Exception("SECRET-DB-DETAIL"))


def test_operation_failure_reports_parameter_shapes_but_never_values():
    secret_stem = "UNIQUE-SECRET-STEM-123"
    secret_option = "UNIQUE-SECRET-OPTION-456"
    params = {
        "id": str(uuid.uuid4()),
        "chapter_id": str(uuid.uuid4()),
        "question_text": secret_stem,
        "image_url": None,
        "explanation": secret_option,
        "difficulty": "ADVANCED",
        "is_pyq": False,
        "pyq_year": None,
        "pyq_exam_name": None,
        "source": "local",
        "is_active": True,
        "section": None,
    }

    with pytest.raises(BetaDatabaseError) as error:
        _execute_production(
            _FailingProductionConnection(),
            "insert_question_batch",
            text("INSERT INTO questions (...) VALUES (...)"),
            params,
        )

    message = str(error.value)
    assert error.value.code == "PRODUCTION_OPERATION_FAILED"
    assert "insert_question_batch" in message
    assert f"question_text=str:{len(secret_stem)}" in message
    assert "difficulty=str:8" in message
    assert "pyq_year=NoneType" in message
    assert "id=UUID" not in message  # normalized to str before binding
    assert secret_stem not in message
    assert secret_option not in message
    assert "SECRET-DB-DETAIL" not in message


def test_parameter_normalization_handles_uuid_and_str_enum_without_losing_value():
    class AdvancedDifficulty(str, enum.Enum):
        ADVANCED = "ADVANCED"

    question_id = uuid.uuid4()
    assert _normalize_bind_value(question_id) == str(question_id)
    assert _normalize_bind_value(AdvancedDifficulty.ADVANCED) == "ADVANCED"
    assert type(_normalize_bind_value(AdvancedDifficulty.ADVANCED)) is str

    summary = _parameter_summary(
        {
            "id": question_id,
            "difficulty": AdvancedDifficulty.ADVANCED,
            "pyq_year": None,
            "question_text": "SECRET",
        }
    )
    assert "id=UUID" in summary
    assert "difficulty=AdvancedDifficulty" in summary
    assert "pyq_year=NoneType" in summary
    assert "question_text=str:6" in summary
    assert "SECRET" not in summary


def test_insert_batch_sizes_remain_below_sqlite_parameter_limit():
    assert INSERT_BATCH_SIZE * len(QUESTION_INSERT_COLUMNS) < 999
    assert OPTION_BATCH_SIZE * 5 * len(OPTION_INSERT_COLUMNS) < 999


def test_column_type_token_classifies_uuid_enum_and_scalar_insert_types():
    assert _column_type_token(Uuid()) == "uuid"
    assert (
        _column_type_token(ENUM(name="difficulty_level", create_type=False))
        == "enum:difficulty_level"
    )
    assert _column_type_token(Boolean()) == "boolean"
    assert _column_type_token(Integer()) == "integer"
    assert _column_type_token(Text()) == "text"
    assert _column_type_token(String(100)) == "varchar"
