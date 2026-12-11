"""Tests for the ADVANCED difficulty enum migration and compatibility guard."""

from contextlib import nullcontext
import importlib.util
from pathlib import Path

from app.scripts.question_sync import unsupported_difficulty_labels


MIGRATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "migrations"
    / "versions"
    / "0013_advanced_difficulty.py"
)


class _FakeContext:
    def autocommit_block(self):
        return nullcontext()


class _FakeOp:
    def __init__(self):
        self.statements = []
        self.context = _FakeContext()

    def get_context(self):
        return self.context

    def execute(self, statement):
        self.statements.append(str(statement))


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0013", MIGRATION_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_migration_0013_is_next_after_0012_and_adds_advanced_idempotently():
    module = _load_migration()
    assert module.revision == "0013_advanced_difficulty"
    assert module.down_revision == "0012_auth_replacement"

    fake_op = _FakeOp()
    module.op = fake_op
    module.upgrade()

    assert len(fake_op.statements) == 1
    statement = fake_op.statements[0]
    assert "ALTER TYPE public.difficulty_level" in statement
    assert "ADD VALUE IF NOT EXISTS 'ADVANCED'" in statement

    module.downgrade()
    assert len(fake_op.statements) == 1


def test_difficulty_compatibility_reports_only_unsupported_labels():
    required = {"EASY": 3, "HARD": 2, "ADVANCED": 5}
    assert unsupported_difficulty_labels(required, {"EASY", "MEDIUM", "HARD"}) == {
        "ADVANCED": 5
    }
    assert unsupported_difficulty_labels(
        required, {"EASY", "MEDIUM", "HARD", "ADVANCED"}
    ) == {}
