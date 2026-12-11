"""Health check endpoints."""

import logging
from functools import lru_cache
from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory
from fastapi import APIRouter
from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.database.session import engine

from app.config import settings

router = APIRouter()
logger = logging.getLogger("ssc_prep.readiness")


@lru_cache(maxsize=1)
def expected_schema_revision() -> str:
    """Return the migration head shipped with this application image."""
    migration_config = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))
    return ScriptDirectory.from_config(migration_config).get_current_head()


def _unavailable(detail: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=detail)


@router.get("/health")
async def health_check() -> dict[str, str]:
    """Check if the API is running and healthy."""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@router.get("/ready")
def readiness_check() -> dict[str, str]:
    """Return ready only when the database is reachable at the application's head revision."""
    try:
        expected_revision = expected_schema_revision()
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
            actual_revision = connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one_or_none()
    except SQLAlchemyError as exc:
        # Keep the reason in server-side logs without exposing the DSN or credentials.
        logger.error("Readiness database check failed: %s", type(exc).__name__)
        raise _unavailable("Database or required schema unavailable") from exc
    except Exception as exc:  # noqa: BLE001 - any dependency failure must report 503, not 500
        logger.error("Readiness schema check failed: %s", type(exc).__name__)
        raise _unavailable("Database or required schema unavailable") from exc
    if actual_revision != expected_revision:
        # Revisions are schema identifiers, not secrets; log both to make a
        # pending production migration immediately diagnosable.
        logger.error(
            "Readiness schema mismatch: database=%s expected=%s",
            actual_revision,
            expected_revision,
        )
        raise _unavailable("Database schema is not at the required revision")
    return {"status": "ready", "service": settings.APP_NAME, "version": settings.APP_VERSION}
