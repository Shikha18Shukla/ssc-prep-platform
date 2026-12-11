"""Readiness endpoint: 200 only at the shipped migration head, 503 otherwise."""

from sqlalchemy.exc import OperationalError, ProgrammingError

from app.routers import health


class _Result:
    def __init__(self, value):
        self._value = value

    def scalar_one_or_none(self):
        return self._value


class _Connection:
    def __init__(self, revision=None, error: Exception | None = None):
        self.revision = revision
        self.error = error

    def execute(self, statement):
        if self.error is not None:
            raise self.error
        if "alembic_version" in str(statement):
            return _Result(self.revision)
        return _Result(1)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class _Engine:
    def __init__(self, connection: _Connection):
        self.connection = connection

    def connect(self):
        return self.connection


def _patch(monkeypatch, connection: _Connection):
    monkeypatch.setattr(health, "engine", _Engine(connection))
    monkeypatch.setattr(health, "expected_schema_revision", lambda: "0012_auth_replacement")


def test_ready_at_head_revision(client, monkeypatch):
    _patch(monkeypatch, _Connection(revision="0012_auth_replacement"))
    response = client.get("/api/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_ready_fails_when_database_is_behind_head(client, monkeypatch):
    _patch(monkeypatch, _Connection(revision="0009_generic_beta_invites"))
    response = client.get("/api/ready")
    assert response.status_code == 503
    assert response.json()["detail"] == "Database schema is not at the required revision"


def test_ready_fails_when_revision_table_is_missing(client, monkeypatch):
    _patch(monkeypatch, _Connection(error=ProgrammingError("SELECT version_num", {}, Exception("missing table"))))
    response = client.get("/api/ready")
    assert response.status_code == 503
    assert response.json()["detail"] == "Database or required schema unavailable"


def test_ready_fails_when_database_is_unreachable(client, monkeypatch):
    _patch(monkeypatch, _Connection(error=OperationalError("SELECT 1", {}, Exception("connection refused"))))
    response = client.get("/api/ready")
    assert response.status_code == 503
    assert response.json()["detail"] == "Database or required schema unavailable"


def test_ready_reports_503_when_migration_scripts_cannot_load(client, monkeypatch):
    def boom():
        raise RuntimeError("bad migration script")

    monkeypatch.setattr(health, "expected_schema_revision", boom)
    response = client.get("/api/ready")
    assert response.status_code == 503
    assert response.json()["detail"] == "Database or required schema unavailable"
