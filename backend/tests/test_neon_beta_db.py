"""Credential-free tests for Neon beta URL normalization and guards."""

import sys

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool

from app.config import Settings
from app.scripts.neon_beta_db import (
    CURRENT_AFFAIRS_CHAPTER_ID,
    BetaDatabaseError,
    beta_url_from_environment,
    build_migration_preflight_report,
    chapter_is_catalog_related,
    collect_beta_table_counts,
    collect_catalog_metadata,
    format_catalog_report,
    main,
)


POOLED_HOST = "ep-cool-breeze-123-pooler.us-east-2.aws.neon.tech"


@pytest.mark.parametrize("scheme", ["postgresql://", "postgres://"])
def test_standard_neon_url_is_normalized_to_psycopg3(monkeypatch, scheme):
    monkeypatch.setenv(
        "DATABASE_URL",
        f"{scheme}neondb_owner:p%40ss%3Aword@{POOLED_HOST}/neondb"
        "?sslmode=require&channel_binding=require",
    )

    url = beta_url_from_environment()

    assert url.drivername == "postgresql+psycopg"
    assert url.password == "p@ss:word"
    assert url.host == POOLED_HOST
    assert url.database == "neondb"
    assert url.query["sslmode"] == "require"
    assert url.query["channel_binding"] == "require"
    settings = Settings(
        _env_file=None,
        DATABASE_URL=(
            f"{scheme}neondb_owner:p%40ss%3Aword@{POOLED_HOST}/neondb"
            "?sslmode=require&channel_binding=require"
        ),
    )
    assert settings.DATABASE_URL.startswith("postgresql+psycopg://")
    assert "p%40ss%3Aword@" in settings.DATABASE_URL
    engine = create_engine(url)
    try:
        assert engine.dialect.name == "postgresql"
        assert engine.dialect.driver == "psycopg"
        assert engine.url.query["channel_binding"] == "require"
    finally:
        engine.dispose()


def test_sqlalchemy_psycopg_url_is_preserved(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        f"postgresql+psycopg://neondb_owner:synthetic@{POOLED_HOST}/neondb?sslmode=require",
    )
    assert beta_url_from_environment().drivername == "postgresql+psycopg"


@pytest.mark.parametrize(
    ("url", "error_code"),
    [
        (f"postgresql://neondb_owner:synthetic@{POOLED_HOST}/other?sslmode=require", "DATABASE_TARGET_MISMATCH"),
        ("postgresql://neondb_owner:synthetic@ep-cool-breeze.us-east-2.aws.neon.tech/neondb?sslmode=require", "NEON_POOLER_HOST_REQUIRED"),
        (f"postgresql://neondb_owner:synthetic@{POOLED_HOST}/neondb", "TLS_REQUIRED"),
        (f"postgresql://neondb_owner:synthetic@{POOLED_HOST}/neondb?sslmode=require&channel_binding=invalid", "CHANNEL_BINDING_INVALID"),
    ],
)
def test_unsafe_or_wrong_target_urls_fail_with_stage_and_safe_code(monkeypatch, url, error_code):
    monkeypatch.setenv("DATABASE_URL", url)

    with pytest.raises(BetaDatabaseError) as error:
        beta_url_from_environment()

    assert error.value.code == error_code
    assert "synthetic" not in str(error.value)
    assert "ep-cool-breeze" not in str(error.value)


def test_missing_process_url_does_not_fall_back_to_dotenv(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(BetaDatabaseError) as error:
        beta_url_from_environment()

    assert error.value.code == "DATABASE_URL_MISSING"
    assert error.value.stage == "environment"


def _base_preflight_args(**overrides):
    args = dict(
        revisions=["0009_generic_beta_invites"],
        beta_invitation_counts={},
        beta_capacity_counts={},
        duplicate_normalized_email_count=0,
        null_password_hash_count=0,
        current_affairs_chapter_exists=True,
        current_affairs_active_question_count=444,
        data_counts={
            "users": 6,
            "exams": 3,
            "subjects": 18,
            "chapters": 81,
            "questions": 4610,
            "test_attempts": 71,
            "auth_sessions": 0,
        },
    )
    args.update(overrides)
    return args


def test_migration_preflight_report_at_revision_0009():
    """Preflight report for the current production schema state (revision 0009)."""
    report = build_migration_preflight_report(**_base_preflight_args())

    assert report["alembic_revisions"] == ["0009_generic_beta_invites"]
    assert report["expected_head"] == "0012_auth_replacement"
    assert report["beta_invitations"] == {"exists": False, "row_count": None, "tables": {}}
    assert report["beta_capacity"] == {"exists": False, "tables": {}}
    assert report["duplicate_normalized_email_count"] == 0
    assert report["null_password_hash_count"] == 0
    assert report["current_affairs"]["exists"] is True
    assert report["current_affairs"]["active_question_count"] == 444
    assert report["current_affairs"]["backfill_covers_all_active"] is True
    assert report["data_counts"]["test_attempts"] == 71


def test_migration_preflight_report_flags_beta_rows_and_blockers():
    report = build_migration_preflight_report(
        **_base_preflight_args(
            beta_invitation_counts={"beta_invitations": 2},
            beta_capacity_counts={"beta_capacity": 1},
            duplicate_normalized_email_count=1,
            null_password_hash_count=3,
            current_affairs_chapter_exists=False,
            current_affairs_active_question_count=0,
        )
    )

    assert report["beta_invitations"] == {
        "exists": True,
        "row_count": 2,
        "tables": {"beta_invitations": 2},
    }
    assert report["beta_capacity"] == {"exists": True, "tables": {"beta_capacity": 1}}
    assert report["duplicate_normalized_email_count"] == 1
    assert report["null_password_hash_count"] == 3
    assert report["current_affairs"]["exists"] is False
    assert report["current_affairs"]["backfill_covers_all_active"] is False


def test_migration_preflight_report_backfill_not_covered_when_active_questions_exceed_capacity():
    report = build_migration_preflight_report(
        **_base_preflight_args(current_affairs_chapter_exists=True, current_affairs_active_question_count=445)
    )

    assert report["current_affairs"]["backfill_covers_all_active"] is False


def test_migration_preflight_report_is_pii_safe():
    report = build_migration_preflight_report(**_base_preflight_args())

    assert "emails" not in report["beta_invitations"]
    assert "email" not in report["beta_invitations"]
    assert "password_hash" not in report["data_counts"]
    assert "connection" not in report
    assert report["current_affairs"]["chapter_id"] == "cf6ad0da-7cec-439c-a5f0-ede65dc39f29"


@pytest.mark.parametrize(
    ("present_tables", "expected_invitations", "expected_capacity"),
    [
        (
            {"beta_invitations", "beta_capacity"},
            {"beta_invitations": 3},
            {"beta_capacity": 2},
        ),
        (
            {"beta_invitations_legacy", "beta_capacity_legacy"},
            {"beta_invitations_legacy": 5},
            {"beta_capacity_legacy": 1},
        ),
        (set(), {}, {}),
        (
            {"beta_invitations", "beta_invitations_legacy", "beta_capacity", "beta_capacity_legacy"},
            {"beta_invitations": 3, "beta_invitations_legacy": 5},
            {"beta_capacity": 2, "beta_capacity_legacy": 1},
        ),
    ],
)
def test_collect_beta_table_counts_handles_all_table_name_states(
    present_tables, expected_invitations, expected_capacity
):
    row_counts = {
        "beta_invitations": 3,
        "beta_invitations_legacy": 5,
        "beta_capacity": 2,
        "beta_capacity_legacy": 1,
    }
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    with engine.begin() as connection:
        for name in present_tables:
            connection.execute(text(f"CREATE TABLE {name} (id INTEGER PRIMARY KEY)"))
            for index in range(row_counts[name]):
                connection.execute(
                    text(f"INSERT INTO {name} (id) VALUES (:id)"), {"id": index}
                )
    try:
        with engine.connect() as connection:
            invitations, capacity = collect_beta_table_counts(connection, present_tables)
    finally:
        engine.dispose()

    assert invitations == expected_invitations
    assert capacity == expected_capacity


EXAM_ID = "11111111-1111-1111-1111-111111111111"
SUBJECT_ID = "22222222-2222-2222-2222-222222222222"
MATH_SUBJECT_ID = "33333333-3333-3333-3333-333333333333"
BANKING_CHAPTER_ID = "44444444-4444-4444-4444-444444444444"
ALGEBRA_CHAPTER_ID = "55555555-5555-5555-5555-555555555555"


def _catalog_sqlite_engine(*, with_section: bool = True, with_current_affairs: bool = True):
    """Disposable catalog database with the real production table shapes."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    section_column = ", section TEXT" if with_section else ""
    with engine.begin() as connection:
        connection.execute(text(
            "CREATE TABLE exams (id TEXT PRIMARY KEY, name TEXT NOT NULL, slug TEXT NOT NULL)"
        ))
        connection.execute(text(
            "CREATE TABLE subjects (id TEXT PRIMARY KEY, exam_id TEXT, name TEXT NOT NULL, slug TEXT NOT NULL)"
        ))
        connection.execute(text(
            "CREATE TABLE chapters (id TEXT PRIMARY KEY, subject_id TEXT, name TEXT NOT NULL, slug TEXT NOT NULL)"
        ))
        connection.execute(text(
            "CREATE TABLE questions (id TEXT PRIMARY KEY, chapter_id TEXT, "
            f"question_text TEXT, is_active BOOLEAN NOT NULL DEFAULT 1{section_column})"
        ))

        connection.execute(
            text("INSERT INTO exams (id, name, slug) VALUES (:id, 'SSC CGL', 'ssc-cgl')"),
            {"id": EXAM_ID},
        )
        connection.execute(
            text("INSERT INTO subjects (id, exam_id, name, slug) VALUES (:id, :exam, 'General Awareness', 'general-awareness')"),
            {"id": SUBJECT_ID, "exam": EXAM_ID},
        )
        connection.execute(
            text("INSERT INTO subjects (id, exam_id, name, slug) VALUES (:id, :exam, 'Mathematics', 'mathematics')"),
            {"id": MATH_SUBJECT_ID, "exam": EXAM_ID},
        )
        if with_current_affairs:
            connection.execute(
                text("INSERT INTO chapters (id, subject_id, name, slug) VALUES (:id, :subject, 'Current Affairs', 'current-affairs')"),
                {"id": CURRENT_AFFAIRS_CHAPTER_ID, "subject": SUBJECT_ID},
            )
        connection.execute(
            text("INSERT INTO chapters (id, subject_id, name, slug) VALUES (:id, :subject, 'Banking Awareness', 'banking-awareness')"),
            {"id": BANKING_CHAPTER_ID, "subject": SUBJECT_ID},
        )
        connection.execute(
            text("INSERT INTO chapters (id, subject_id, name, slug) VALUES (:id, :subject, 'Algebra', 'algebra')"),
            {"id": ALGEBRA_CHAPTER_ID, "subject": MATH_SUBJECT_ID},
        )

        question_rows = [
            ("q1", CURRENT_AFFAIRS_CHAPTER_ID, True, "current_affairs_test_1"),
            ("q2", CURRENT_AFFAIRS_CHAPTER_ID, True, "current_affairs_test_1"),
            ("q3", CURRENT_AFFAIRS_CHAPTER_ID, True, "current_affairs_test_2"),
            ("q4", CURRENT_AFFAIRS_CHAPTER_ID, False, "current_affairs_test_2"),
            ("q5", BANKING_CHAPTER_ID, True, None),
            ("q6", ALGEBRA_CHAPTER_ID, True, None),
            ("q7", ALGEBRA_CHAPTER_ID, True, None),
        ]
        for question_id, chapter_id, is_active, section in question_rows:
            params = {"id": question_id, "chapter": chapter_id, "active": is_active}
            if with_section:
                connection.execute(
                    text("INSERT INTO questions (id, chapter_id, is_active, section, question_text) "
                         "VALUES (:id, :chapter, :active, :section, 'secret question text')"),
                    {**params, "section": section},
                )
            else:
                connection.execute(
                    text("INSERT INTO questions (id, chapter_id, is_active, question_text) "
                         "VALUES (:id, :chapter, :active, 'secret question text')"),
                    params,
                )
    return engine


def test_catalog_chapter_matching_accepts_awareness_names():
    assert chapter_is_catalog_related("Current Affairs")
    assert chapter_is_catalog_related("Banking Awareness")
    assert chapter_is_catalog_related("General Awareness")
    assert chapter_is_catalog_related("GK/GS")
    assert chapter_is_catalog_related(None, "general-knowledge")
    assert not chapter_is_catalog_related("Algebra")
    assert not chapter_is_catalog_related("Banking", "banking-reasoning")


def test_collect_catalog_metadata_maps_subjects_exams_and_chapter_counts():
    engine = _catalog_sqlite_engine()
    try:
        with engine.connect() as connection:
            report = collect_catalog_metadata(connection)
    finally:
        engine.dispose()

    assert report["schema"]["questions_section_column"] is True
    assert {subject["name"] for subject in report["subjects"]} == {
        "General Awareness",
        "Mathematics",
    }
    assert all(subject["exam_name"] == "SSC CGL" for subject in report["subjects"])

    chapters = {chapter["id"]: chapter for chapter in report["chapters"]}
    assert chapters[CURRENT_AFFAIRS_CHAPTER_ID]["catalog_related"] is True
    assert chapters[BANKING_CHAPTER_ID]["catalog_related"] is True
    assert chapters[ALGEBRA_CHAPTER_ID]["catalog_related"] is False
    assert chapters[CURRENT_AFFAIRS_CHAPTER_ID]["active_question_count"] == 3
    assert chapters[CURRENT_AFFAIRS_CHAPTER_ID]["section_assignments"] == {
        "current_affairs_test_1": 2,
        "current_affairs_test_2": 1,
    }
    assert chapters[ALGEBRA_CHAPTER_ID]["active_question_count"] == 2
    assert chapters[ALGEBRA_CHAPTER_ID]["section_assignments"] == {}
    assert report["catalog_related_chapter_ids"] == [
        BANKING_CHAPTER_ID,
        CURRENT_AFFAIRS_CHAPTER_ID,
    ]
    expected = report["expected_current_affairs_chapter"]
    assert expected["exists"] is True
    assert expected["chapter"]["name"] == "Current Affairs"
    assert expected["chapter"]["subject_name"] == "General Awareness"
    assert report["totals"] == {
        "subjects": 2,
        "chapters": 3,
        "catalog_related_chapters": 2,
        "active_questions": 6,
    }


def test_collect_catalog_metadata_handles_absent_section_column_and_expected_chapter():
    engine = _catalog_sqlite_engine(with_section=False, with_current_affairs=False)
    try:
        with engine.connect() as connection:
            report = collect_catalog_metadata(connection)
    finally:
        engine.dispose()

    assert report["schema"]["questions_section_column"] is False
    assert all(chapter["section_assignments"] == {} for chapter in report["chapters"])
    expected = report["expected_current_affairs_chapter"]
    assert expected["exists"] is False
    assert expected["chapter"] is None

    lines = format_catalog_report(
        {
            **report,
            "database_identity": {
                "database": "neondb",
                "role": "neondb_owner",
                "read_only": "on",
            },
        }
    )
    rendered = "\n".join(lines)
    assert "NOT FOUND" in rendered
    assert "ABSENT (migration 0011 not applied)" in rendered
    assert "postgresql://" not in rendered
    assert "supersecret" not in rendered
    assert "secret question text" not in rendered


def test_catalog_action_fails_clearly_without_process_database_url(monkeypatch, capsys):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setattr(sys, "argv", ["neon_beta_db.py", "catalog"])

    assert main() == 1

    captured = capsys.readouterr()
    assert "DATABASE_URL" in captured.err
    assert ".env" in captured.err

