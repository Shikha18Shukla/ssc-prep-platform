"""Production beta allowlist for completed SSC catalog sections."""

from app.config import settings
from app.database.banking_catalog import (
    BANKING_EXAM_SLUGS,
    BANKING_SUBJECTS,
    RETIRED_BANKING_EXAM_SLUGS,
)

_SUBJECTS = {"maths", "reasoning", "gk-gs", "english"}
_GK_SUBCATEGORIES = {"science"}
_BANKING_EXAMS = set(BANKING_EXAM_SLUGS)
_BANKING_SUBJECT_SLUGS = {subject_slug for _, subject_slug, _ in BANKING_SUBJECTS}


def subject_is_in_beta(exam_slug: str, subject_slug: str) -> bool:
    if exam_slug in RETIRED_BANKING_EXAM_SLUGS:
        return False
    if not settings.BETA_CATALOG_SCOPE:
        return True
    if exam_slug == "ssc":
        return subject_slug in _SUBJECTS
    return exam_slug in _BANKING_EXAMS and subject_slug in _BANKING_SUBJECT_SLUGS


def subcategory_is_in_beta(subject_slug: str, subcategory_slug: str) -> bool:
    if not settings.BETA_CATALOG_SCOPE:
        return True
    if subject_slug == "gk-gs":
        return subcategory_slug in _GK_SUBCATEGORIES
    return subject_slug in _SUBJECTS


def chapter_is_in_beta(exam_slug: str, subject_slug: str, subcategory_slug: str | None) -> bool:
    if exam_slug in RETIRED_BANKING_EXAM_SLUGS:
        return False
    if not settings.BETA_CATALOG_SCOPE:
        return True
    if not subject_is_in_beta(exam_slug, subject_slug):
        return False
    return subject_slug != "gk-gs" or subcategory_slug in _GK_SUBCATEGORIES
