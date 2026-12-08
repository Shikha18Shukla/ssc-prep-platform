"""Validation and duplicate detection for generated Arithmetic questions."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

STOPWORDS = {
    "a", "an", "the", "of", "in", "on", "for", "to", "and", "or", "is", "are", "was", "were",
    "be", "been", "by", "with", "from", "at", "as", "it", "its", "this", "that", "these", "those",
    "he", "she", "his", "her", "him", "they", "their", "them", "we", "our", "you", "your", "i",
    "if", "then", "than", "what", "how", "much", "many", "find", "calculate", "given", "also",
    "respectively", "each", "per", "every", "after", "before", "now", "new", "original", "total",
    "same", "equal", "number", "value", "amount", "percentage", "percent", "rate", "ratio",
}

NUMBER_RE = re.compile(r"(?:rs\.?\s*)?-?\d[\d,]*(?:\.\d+)?\s*(?:%|kg|g|litres?|l|km|marks?|votes?|items?|articles?|chairs?|cakes?|pens?|toys?|years?|months?|days?|hours?)?", re.I)


def norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def numeric_skeleton(text: str) -> str:
    """Replace every number (and its unit) with a marker, keeping words."""
    lowered = unicodedata.normalize("NFKC", text).casefold()
    lowered = NUMBER_RE.sub(" <n> ", lowered)
    lowered = re.sub(r"rs\.?", " rs ", lowered)
    lowered = re.sub(r"[^a-z<>\s]", " ", lowered)
    return " ".join(lowered.split())


def content_tokens(text: str) -> set[str]:
    lowered = unicodedata.normalize("NFKC", text).casefold()
    lowered = NUMBER_RE.sub(" <n> ", lowered)
    words = re.findall(r"[a-z]+|<n>", lowered)
    return {w for w in words if w not in STOPWORDS and len(w) > 1}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _numeric_part(value: str) -> str | None:
    m = re.search(r"-?\d[\d,]*(?:\.\d+)?", value)
    return m.group(0).replace(",", "") if m else None


def _option_is_number(value: str) -> bool:
    return _numeric_part(value) is not None


@dataclass
class Issue:
    code: str
    detail: str


class Registry:
    def __init__(self, existing_rows: list[dict], semantic_threshold: float = 0.93):
        self.exact: set[str] = set()
        self.skeletons: set[str] = set()
        self.tokens: list[set[str]] = []
        self.token_index: dict[str, list[int]] = {}
        self.semantic_threshold = semantic_threshold
        for row in existing_rows:
            self.add(row["question_text"])

    def add(self, text: str) -> None:
        self.exact.add(norm(text))
        self.skeletons.add(numeric_skeleton(text))
        index = len(self.tokens)
        ts = content_tokens(text)
        self.tokens.append(ts)
        for token in ts:
            self.token_index.setdefault(token, []).append(index)

    def duplicate_reason(self, text: str) -> str | None:
        key = norm(text)
        if key in self.exact:
            return "exact duplicate"
        sk = numeric_skeleton(text)
        if sk in self.skeletons:
            return "number-swapped duplicate"
        ts = content_tokens(text)
        if not ts:
            return None
        # Only questions sharing one of the rarest three content tokens can be
        # near-duplicates; this keeps generation fast without weakening checks.
        rare = sorted(ts, key=lambda token: len(self.token_index.get(token, ())))[:3]
        candidates: set[int] = set()
        for token in rare:
            candidates.update(self.token_index.get(token, ()))
        for idx in candidates:
            if jaccard(ts, self.tokens[idx]) >= self.semantic_threshold:
                return "semantic duplicate"
        return None


def validate_question(chapter: str, difficulty: str, text: str, answer: str,
                      options: list[str], explanation: str,
                      registry: Registry | None = None) -> list[Issue]:
    issues: list[Issue] = []
    if not text or len(text) < 25:
        issues.append(Issue("short_text", "question text is too short"))
    if not answer:
        issues.append(Issue("missing_answer", "answer is empty"))
    if len(options) != 4:
        issues.append(Issue("option_count", f"{len(options)} options instead of 4"))
    if len(set(options)) != len(options):
        issues.append(Issue("duplicate_options", "options are not unique"))
    if answer not in options:
        issues.append(Issue("answer_not_in_options", "correct answer is absent from options"))
    if not explanation or len(explanation) < 15:
        issues.append(Issue("short_explanation", "explanation is too short"))

    for option in options:
        if not option or option.strip() == "":
            issues.append(Issue("empty_option", "an option is empty"))
        if option.strip().lower() in {"none", "none of these", "cannot be determined", "data insufficient"}:
            issues.append(Issue("placeholder_option", f"placeholder option: {option}"))

    answer_number = _numeric_part(answer)
    if answer_number is not None:
        value = float(answer_number)
        if "%" in answer and not (-100 <= value <= 1000):
            issues.append(Issue("percentage_range", f"implausible percentage: {answer}"))
        if ("Rs" in answer or "rs" in answer) and value < 0:
            issues.append(Issue("negative_money", f"negative money answer: {answer}"))
        if value < 0 and any(word in text.casefold() for word in ("number of", "people", "students", "votes", "items", "articles", "chairs", "cakes", "pens", "toys")):
            issues.append(Issue("negative_count", f"negative count answer: {answer}"))

    # The explanation must at least mention the numeric answer.  This catches
    # recipes whose explanation was copied from a different formula.
    if answer_number is not None and explanation:
        digits = answer_number.rstrip("0").rstrip(".")
        if digits and digits not in explanation.replace(",", ""):
            # allow rounded forms such as 22.22 vs 22.2222
            short = digits[:4]
            if short not in explanation.replace(",", ""):
                issues.append(Issue("answer_not_in_explanation",
                                    f"answer {answer} not mentioned in explanation"))

    if registry is not None:
        reason = registry.duplicate_reason(text)
        if reason:
            issues.append(Issue("duplicate", reason))
    return issues
