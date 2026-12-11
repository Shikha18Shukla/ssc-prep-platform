"""Focused tests for the dry-run-first section reconciliation workflow."""

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool

from app.scripts.neon_beta_db import (
    EXPECTED_DATABASE,
    EXPECTED_ROLE,
    BetaDatabaseError,
)
from app.scripts.section_reconcile import (
    SECTION_CONFIRMATION,
    SECTION_SCHEMES,
    _run_apply,
    apply_section_updates,
    build_section_audit,
    build_section_plan,
    expected_section_keys,
    filter_section_plan,
    read_only_connection,
)


OPTIONS = [("A", "Option A", True), ("B", "Option B", False),
           ("C", "Option C", False), ("D", "Option D", False)]


def _engine():
    return create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )


def _schema(engine):
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE exams (id TEXT PRIMARY KEY, name TEXT, slug TEXT)"))
        connection.execute(text("CREATE TABLE subjects (id TEXT PRIMARY KEY, exam_id TEXT, name TEXT, slug TEXT)"))
        connection.execute(text("CREATE TABLE chapters (id TEXT PRIMARY KEY, subject_id TEXT, subcategory_id TEXT, name TEXT, slug TEXT)"))
        connection.execute(text("CREATE TABLE subcategories (id TEXT PRIMARY KEY, name TEXT, slug TEXT)"))
        connection.execute(text(
            "CREATE TABLE questions (id TEXT PRIMARY KEY, chapter_id TEXT, question_text TEXT, "
            "image_url TEXT, explanation TEXT, difficulty TEXT, is_pyq BOOLEAN, pyq_year INTEGER, "
            "pyq_exam_name TEXT, source TEXT, is_active BOOLEAN, section TEXT, "
            "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
        ))
        connection.execute(text(
            "CREATE TABLE question_options (id TEXT PRIMARY KEY, question_id TEXT, option_key TEXT, "
            "option_text TEXT, display_order INTEGER, is_correct BOOLEAN)"
        ))


def _catalog(connection, exam_id, exam_slug, subject_id, subject_slug, chapter_id, chapter_slug, subcategory_id=None):
    connection.execute(
        text("INSERT INTO exams (id, name, slug) VALUES (:id, :name, :slug)"),
        {"id": exam_id, "name": exam_slug.upper(), "slug": exam_slug},
    )
    connection.execute(
        text("INSERT INTO subjects (id, exam_id, name, slug) VALUES (:id, :exam, :name, :slug)"),
        {"id": subject_id, "exam": exam_id, "name": subject_slug.title(), "slug": subject_slug},
    )
    connection.execute(
        text("INSERT INTO chapters (id, subject_id, subcategory_id, name, slug) VALUES (:id, :subject, :sub, :name, :slug)"),
        {"id": chapter_id, "subject": subject_id, "sub": subcategory_id,
         "name": chapter_slug.replace("-", " ").title(), "slug": chapter_slug},
    )


def _question(connection, question_id, chapter_id, stem, options, section=None, active=True, is_pyq=False):
    connection.execute(
        text(
            "INSERT INTO questions (id, chapter_id, question_text, difficulty, is_pyq, is_active, section, source) "
            "VALUES (:id, :chapter, :stem, 'EASY', :pyq, :active, :section, 'kept-source')"
        ),
        {"id": question_id, "chapter": chapter_id, "stem": stem,
         "pyq": is_pyq, "active": active, "section": section},
    )
    for order, (key, option_text, correct) in enumerate(options, start=1):
        connection.execute(
            text(
                "INSERT INTO question_options (id, question_id, option_key, option_text, display_order, is_correct) "
                "VALUES (:id, :question, :key, :text, :order, :correct)"
            ),
            {"id": f"{question_id}-{key}", "question": question_id, "key": key,
             "text": option_text, "order": order, "correct": correct},
        )


def test_expected_section_keys_match_application_naming():
    reasoning = expected_section_keys(
        SECTION_SCHEMES[("ssc", "reasoning")], subcategory_slug=None, chapter_slug="analogy"
    )
    assert reasoning == {
        "ssc_reasoning_analogy_part_1": 10,
        "ssc_reasoning_analogy_part_2": 20,
        "ssc_reasoning_analogy_part_3": 30,
        "ssc_reasoning_analogy_part_4": 40,
    }
    gk = expected_section_keys(
        SECTION_SCHEMES[("ssc", "gk-gs")],
        subcategory_slug="science",
        chapter_slug="physics-basics",
    )
    assert gk == {
        "ssc_gk_science_physics_basics_part_1": 20,
        "ssc_gk_science_physics_basics_part_2": 30,
        "ssc_gk_science_physics_basics_part_3": 40,
    }
    english = expected_section_keys(
        SECTION_SCHEMES[("ssc", "english")], subcategory_slug=None, chapter_slug="noun"
    )
    assert english == {
        "ssc_english_noun_part_1": 20,
        "ssc_english_noun_part_2": 30,
        "ssc_english_noun_part_3": 40,
    }
    banking = expected_section_keys(
        SECTION_SCHEMES[("banking-clerk", "english")],
        subcategory_slug=None,
        chapter_slug="adjective",
    )
    assert banking == {
        "banking_clerk_english_adjective_part_1": 10,
        "banking_clerk_english_adjective_part_2": 15,
        "banking_clerk_english_adjective_part_3": 15,
    }


def test_section_plan_reports_eligible_counts_and_excludes_pyq():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "reasoning", "c1", "analogy")
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc1", "analogy")
        for index in range(10):
            _question(connection, f"p1-{index}", "pc1", f"Part one {index}", OPTIONS,
                      section="ssc_reasoning_analogy_part_1")
        for index in range(5):
            _question(connection, f"p2-{index}", "pc1", f"Part two {index}", OPTIONS,
                      section="ssc_reasoning_analogy_part_2")
        for index in range(3):
            _question(connection, f"u-{index}", "pc1", f"Unassigned {index}", OPTIONS)
        for index in range(2):
            _question(connection, f"pyq-{index}", "pc1", f"PYQ {index}", OPTIONS,
                      section="ssc_reasoning_analogy_part_1", is_pyq=True)

    try:
        from app.scripts.question_sync import load_catalog, collect_chapter_question_index
        with local.connect() as connection:
            local_catalog = load_catalog(connection)
            local_index = collect_chapter_question_index(connection)
        with production.connect() as connection:
            production_catalog = load_catalog(connection)
            production_index = collect_chapter_question_index(connection)
        plan = build_section_plan(local_catalog, production_catalog, local_index, production_index)
    finally:
        local.dispose()
        production.dispose()

    entry = next(entry for entry in plan["entries"] if entry["chapter"] == "analogy")
    assert entry["assigned"]["ssc_reasoning_analogy_part_1"] == 12
    assert entry["eligible"]["ssc_reasoning_analogy_part_1"] == 10
    assert entry["eligible"]["ssc_reasoning_analogy_part_2"] == 5
    assert entry["deficits"]["ssc_reasoning_analogy_part_1"] == 0
    assert entry["deficits"]["ssc_reasoning_analogy_part_2"] == 15
    assert entry["deficits"]["ssc_reasoning_analogy_part_3"] == 30
    assert entry["deficits"]["ssc_reasoning_analogy_part_4"] == 40
    assert entry["unassigned_eligible"] == 3


def test_section_plan_maps_by_fingerprint_and_refuses_conflicts():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _catalog(connection, "e1", "ssc", "s1", "reasoning", "c1", "analogy")
        _question(connection, "l1", "c1", "One", OPTIONS, section="ssc_reasoning_analogy_part_1")
        _question(connection, "l2", "c1", "Two", OPTIONS, section="ssc_reasoning_analogy_part_2")
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc1", "analogy")
        _question(connection, "p1", "pc1", "One", OPTIONS)
        _question(connection, "p2", "pc1", "Two", OPTIONS, section="ssc_reasoning_analogy_part_1")

    try:
        from app.scripts.question_sync import load_catalog, collect_chapter_question_index
        with local.connect() as connection:
            local_catalog = load_catalog(connection)
            local_index = collect_chapter_question_index(connection)
        with production.connect() as connection:
            production_catalog = load_catalog(connection)
            production_index = collect_chapter_question_index(connection)
        plan = build_section_plan(local_catalog, production_catalog, local_index, production_index)
    finally:
        local.dispose()
        production.dispose()

    assert len(plan["updates"]) == 1
    assert plan["updates"][0]["question_id"] == "p1"
    assert plan["updates"][0]["section"] == "ssc_reasoning_analogy_part_1"
    assert len(plan["conflicts"]) == 1
    assert plan["conflicts"][0]["question_id"] == "p2"
    entry = next(entry for entry in plan["entries"] if entry["chapter"] == "analogy")
    assert entry["status"] == "conflict"


def test_section_apply_updates_only_section_and_is_idempotent():
    production = _engine()
    _schema(production)
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc1", "analogy")
        _question(connection, "p1", "pc1", "One", OPTIONS)
        _question(connection, "p2", "pc1", "Manual review", OPTIONS,
                  section="ssc_reasoning_analogy_part_2")
        connection.execute(text("CREATE TABLE attempts (id TEXT PRIMARY KEY, payload TEXT)"))
        connection.execute(text("INSERT INTO attempts (id, payload) VALUES ('a1', 'keep-attempt')"))
    plan = {
        "updates": [
            {"question_id": "p1", "section": "ssc_reasoning_analogy_part_1", "key": "ssc/reasoning/analogy"}
        ],
        "conflicts": [],
    }
    try:
        with production.connect() as connection:
            with pytest.raises(BetaDatabaseError):
                with production.begin():
                    apply_section_updates(connection, plan, "wrong")

        with production.begin() as connection:
            assert apply_section_updates(connection, plan, SECTION_CONFIRMATION) == {
                "updated": 1, "skipped": 0
            }
        with production.begin() as connection:
            assert apply_section_updates(connection, plan, SECTION_CONFIRMATION) == {
                "updated": 0, "skipped": 1
            }
        with production.connect() as connection:
            row = connection.execute(text(
                "SELECT id, chapter_id, question_text, difficulty, is_pyq, is_active, "
                "source, section FROM questions WHERE id = 'p1'"
            )).mappings().one()
            assert row["id"] == "p1"
            assert row["chapter_id"] == "pc1"
            assert row["question_text"] == "One"
            assert row["difficulty"] == "EASY"
            assert bool(row["is_pyq"]) is False
            assert bool(row["is_active"]) is True
            assert row["source"] == "kept-source"
            assert row["section"] == "ssc_reasoning_analogy_part_1"
            options = connection.execute(text(
                "SELECT option_key, option_text, is_correct FROM question_options "
                "WHERE question_id = 'p1' ORDER BY display_order"
            )).all()
            assert [option[0] for option in options] == ["A", "B", "C", "D"]
            assert sum(bool(option[2]) for option in options) == 1
            assert connection.execute(text(
                "SELECT payload FROM attempts WHERE id = 'a1'"
            )).scalar_one() == "keep-attempt"
            assert connection.execute(text(
                "SELECT section FROM questions WHERE id = 'p2'"
            )).scalar_one() == "ssc_reasoning_analogy_part_2"
    finally:
        production.dispose()


def test_section_apply_refuses_non_null_conflict_and_rolls_back_prior_update():
    production = _engine()
    _schema(production)
    with production.begin() as connection:
        _catalog(connection, "p1", "ssc", "ps1", "reasoning", "pc1", "analogy")
        _question(connection, "p1", "pc1", "Null section", OPTIONS)
        _question(connection, "p2", "pc1", "Different section", OPTIONS,
                  section="ssc_reasoning_analogy_part_2")
    plan = {
        "updates": [
            {"question_id": "p1", "section": "ssc_reasoning_analogy_part_1", "key": "ssc/reasoning/analogy"},
            {"question_id": "p2", "section": "ssc_reasoning_analogy_part_1", "key": "ssc/reasoning/analogy"},
        ],
        "conflicts": [],
    }
    try:
        with pytest.raises(BetaDatabaseError) as error:
            with production.begin() as connection:
                apply_section_updates(connection, plan, SECTION_CONFIRMATION)
        assert error.value.code == "SECTION_CONFLICT"
        with production.connect() as connection:
            assert connection.execute(text(
                "SELECT section FROM questions WHERE id = 'p1'"
            )).scalar_one() is None
            assert connection.execute(text(
                "SELECT section FROM questions WHERE id = 'p2'"
            )).scalar_one() == "ssc_reasoning_analogy_part_2"
    finally:
        production.dispose()


def test_run_apply_rejects_scopes_outside_ssc_english_and_reasoning(monkeypatch):
    for exam, subject in (
        ("ssc", "maths"),
        ("ssc", "gk-gs"),
        ("banking-po", "english"),
        (None, None),
    ):
        with pytest.raises(BetaDatabaseError) as error:
            _run_apply(SECTION_CONFIRMATION, exam, subject)
        assert error.value.code == "APPLY_SCOPE_NOT_ALLOWED"

    def stop_after_scope():
        raise BetaDatabaseError("environment", "SCOPE_ALLOWED_PROBE", "stop")

    monkeypatch.setattr(
        "app.scripts.section_reconcile.beta_url_from_environment",
        stop_after_scope,
    )
    for exam, subject in (("ssc", "english"), ("ssc", "reasoning")):
        with pytest.raises(BetaDatabaseError) as error:
            _run_apply(SECTION_CONFIRMATION, exam, subject)
        assert error.value.code == "SCOPE_ALLOWED_PROBE"


def _exam(connection, exam_id, slug="ssc"):
    connection.execute(
        text("INSERT INTO exams (id, name, slug) VALUES (:id, :name, :slug)"),
        {"id": exam_id, "name": slug.upper(), "slug": slug},
    )


def _subject_chapter(connection, exam_id, subject_id, subject_slug, chapter_id, chapter_slug):
    connection.execute(
        text("INSERT INTO subjects (id, exam_id, name, slug) VALUES (:id, :exam, :name, :slug)"),
        {"id": subject_id, "exam": exam_id, "name": subject_slug.title(), "slug": subject_slug},
    )
    connection.execute(
        text("INSERT INTO chapters (id, subject_id, name, slug) VALUES (:id, :subject, :name, :slug)"),
        {
            "id": chapter_id,
            "subject": subject_id,
            "name": chapter_slug.title(),
            "slug": chapter_slug,
        },
    )


def _two_subject_section_plan(production_english_section):
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _exam(connection, "e1")
        _subject_chapter(connection, "e1", "s-eng", "english", "c-eng", "noun")
        _subject_chapter(connection, "e1", "s-rea", "reasoning", "c-rea", "analogy")
        _question(connection, "l-eng", "c-eng", "English question", OPTIONS,
                  section="ssc_english_noun_part_1")
        _question(connection, "l-rea", "c-rea", "Reasoning question", OPTIONS,
                  section="ssc_reasoning_analogy_part_1")
    with production.begin() as connection:
        _exam(connection, "p1")
        _subject_chapter(connection, "p1", "ps-eng", "english", "pc-eng", "noun")
        _subject_chapter(connection, "p1", "ps-rea", "reasoning", "pc-rea", "analogy")
        _question(connection, "p-eng", "pc-eng", "English question", OPTIONS,
                  section=production_english_section)
        _question(connection, "p-rea", "pc-rea", "Reasoning question", OPTIONS)

    from app.scripts.question_sync import load_catalog, collect_chapter_question_index
    with local.connect() as connection:
        local_catalog = load_catalog(connection)
        local_index = collect_chapter_question_index(connection)
    with production.connect() as connection:
        production_catalog = load_catalog(connection)
        production_index = collect_chapter_question_index(connection)
    plan = build_section_plan(
        local_catalog, production_catalog, local_index, production_index
    )
    return local, production, plan


def test_section_plan_scope_filter_restricts_entries_updates_and_conflicts():
    local, production, plan = _two_subject_section_plan(
        "ssc_english_noun_part_2"
    )
    try:
        assert len(plan["updates"]) == 1
        assert len(plan["conflicts"]) == 1

        english = filter_section_plan(plan, exam="ssc", subject="english")
        assert [entry["chapter"] for entry in english["entries"]] == ["noun"]
        assert english["updates"] == []
        assert len(english["conflicts"]) == 1
        assert english["totals"]["conflicts"] == 1

        reasoning = filter_section_plan(plan, subject="reasoning")
        assert [entry["chapter"] for entry in reasoning["entries"]] == ["analogy"]
        assert reasoning["conflicts"] == []
        assert len(reasoning["updates"]) == 1
        assert reasoning["totals"]["planned_updates"] == 1

        noun = filter_section_plan(plan, chapter="noun")
        assert [entry["chapter"] for entry in noun["entries"]] == ["noun"]

        missing = filter_section_plan(plan, chapter="does-not-exist")
        assert missing["entries"] == []
        assert missing["updates"] == []
        assert missing["conflicts"] == []
        assert missing["totals"]["planned_updates"] == 0
    finally:
        local.dispose()
        production.dispose()


def test_scoped_apply_updates_only_selected_subject_and_preserves_conflict():
    local, production, plan = _two_subject_section_plan(
        "ssc_english_noun_part_2"
    )
    try:
        scoped = filter_section_plan(plan, exam="ssc", subject="reasoning")
        assert scoped["conflicts"] == []
        assert len(scoped["updates"]) == 1

        with production.begin() as connection:
            result = apply_section_updates(connection, scoped, SECTION_CONFIRMATION)
        assert result == {"updated": 1, "skipped": 0}

        with production.connect() as connection:
            reasoning_section = connection.execute(
                text("SELECT section FROM questions WHERE id = 'p-rea'")
            ).scalar_one()
            english_section = connection.execute(
                text("SELECT section FROM questions WHERE id = 'p-eng'")
            ).scalar_one()
        assert reasoning_section == "ssc_reasoning_analogy_part_1"
        assert english_section == "ssc_english_noun_part_2"
    finally:
        local.dispose()
        production.dispose()


def _audit_fixture():
    local = _engine()
    production = _engine()
    _schema(local)
    _schema(production)
    with local.begin() as connection:
        _exam(connection, "e1")
        _subject_chapter(connection, "e1", "s-eng", "english", "c-eng", "noun")
        _subject_chapter(connection, "e1", "s-rea", "reasoning", "c-rea", "analogy")
        _subject_chapter(connection, "e1", "s-bank", "banking", "c-bank", "awareness")
        _subject_chapter(connection, "e1", "s-maths", "maths", "c-maths", "geometry")
        _question(connection, "l-e1", "c-eng", "English one", OPTIONS,
                  section="ssc_english_noun_part_1")
        _question(connection, "l-e2", "c-eng", "English two", OPTIONS,
                  section="ssc_english_noun_part_2")
        _question(connection, "l-e3", "c-eng", "English three", OPTIONS,
                  section="ssc_english_noun_part_1")
        _question(connection, "l-r1", "c-rea", "Reasoning one", OPTIONS,
                  section="ssc_reasoning_analogy_part_1")
        _question(connection, "l-b1", "c-bank", "Banking one", OPTIONS,
                  section="banking_awareness_part_1")
        _question(connection, "l-m1", "c-maths", "Maths one", OPTIONS)
    with production.begin() as connection:
        _exam(connection, "p1")
        _subject_chapter(connection, "p1", "ps-eng", "english", "pc-eng", "noun")
        _subject_chapter(connection, "p1", "ps-rea", "reasoning", "pc-rea", "analogy")
        _subject_chapter(connection, "p1", "ps-bank", "banking", "pc-bank", "awareness")
        _subject_chapter(connection, "p1", "ps-maths", "maths", "pc-maths", "geometry")
        _question(connection, "p-e1", "pc-eng", "English one", OPTIONS)
        _question(connection, "p-e2", "pc-eng", "English two", OPTIONS,
                  section="ssc_english_noun_part_1")
        _question(connection, "p-e3", "pc-eng", "English three", OPTIONS,
                  section="ssc_english_noun_part_1")
        _question(connection, "p-e4", "pc-eng", "Production only", OPTIONS,
                  section="ssc_english_noun_part_1")
        _question(connection, "p-e5", "pc-eng", "Unknown question", OPTIONS)
        _question(connection, "p-r1", "pc-rea", "Reasoning one", OPTIONS)
        _question(connection, "p-b1", "pc-bank", "Banking one", OPTIONS)
        _question(connection, "p-m1", "pc-maths", "Maths one", OPTIONS)

    from app.scripts.question_sync import load_catalog, collect_chapter_question_index
    with local.connect() as connection:
        local_catalog = load_catalog(connection)
        local_index = collect_chapter_question_index(connection)
    with production.connect() as connection:
        production_catalog = load_catalog(connection)
        production_index = collect_chapter_question_index(connection)
    return (
        local, production, local_catalog, local_index,
        production_catalog, production_index,
    )


def test_readonly_audit_classifies_null_conflict_existing_and_unmatched():
    (
        local, production, local_catalog, local_index,
        production_catalog, production_index,
    ) = _audit_fixture()
    try:
        report = build_section_audit(
            local_catalog, production_catalog, local_index, production_index
        )
        assert set(report["subjects"]) == {"english", "reasoning"}
        assert report["totals"]["banking_or_maths_included"] == 0
        assert all(
            entry["subject"] in {"english", "reasoning"}
            for entry in report["chapters"]
        )

        english = report["subjects"]["english"]
        assert english["active_identities"] == 5
        assert english["null_sections"] == 2
        assert english["safe_backfill"] == 1
        assert english["conflicts"] == 1
        assert english["existing_ok"] == 1
        assert english["unmatched_existing"] == 1
        assert english["manual_null"] == 1

        reasoning = report["subjects"]["reasoning"]
        assert reasoning["active_identities"] == 1
        assert reasoning["null_sections"] == 1
        assert reasoning["safe_backfill"] == 1
        assert reasoning["conflicts"] == 0

        noun = next(
            entry for entry in report["chapters"]
            if entry["subject"] == "english" and entry["chapter"] == "noun"
        )
        assert noun["production_chapter_ids"] == ["pc-eng"]
        mismatch_rows = {
            (row["stored"], row["expected"]): row["count"]
            for row in noun["mismatches"]
        }
        assert mismatch_rows[("<NULL>", "ssc_english_noun_part_1")] == 1
        assert mismatch_rows[("<NULL>", "<NONE>")] == 1
        assert mismatch_rows[("ssc_english_noun_part_1", "ssc_english_noun_part_2")] == 1
        assert mismatch_rows[("ssc_english_noun_part_1", "<NONE>")] == 1
        review_reasons = {
            detail["question_id"]: detail["reason"]
            for detail in noun["manual_review_details"]
        }
        assert review_reasons == {
            "p-e2": "existing_section_conflicts_with_verified_target",
            "p-e4": "existing_section_without_local_match",
            "p-e5": "null_without_verified_target",
        }

        reasoning_only = build_section_audit(
            local_catalog, production_catalog, local_index, production_index,
            subjects=("reasoning",),
        )
        assert set(reasoning_only["subjects"]) == {"reasoning"}
    finally:
        local.dispose()
        production.dispose()


def test_read_only_connection_sets_read_only_transaction_before_queries(monkeypatch):
    statements = []

    class FakeResult:
        def __init__(self, value):
            self.value = value

        def one(self):
            return self.value

    class FakeConnection:
        def execute(self, statement):
            sql = str(statement)
            statements.append(sql)
            if "current_database" in sql:
                return FakeResult((EXPECTED_DATABASE, EXPECTED_ROLE, "on"))
            return FakeResult(None)

        def begin(self):
            return self

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    class FakeEngine:
        def __init__(self):
            self.connection = FakeConnection()
            self.disposed = False

        def connect(self):
            return self.connection

        def dispose(self):
            self.disposed = True

    engine = FakeEngine()
    monkeypatch.setattr(
        "app.scripts.question_sync.create_engine",
        lambda *args, **kwargs: engine,
    )

    with read_only_connection(object()) as connection:
        assert connection is engine.connection

    assert statements[0] == "SET TRANSACTION READ ONLY"
    assert "current_database" in statements[1]
    assert engine.disposed
