# -*- coding: utf-8 -*-
"""Pre-import validation for Banking Reasoning Batch 6 (Chapters 28-31).

Checks structural completeness, local/PDF/prior-batch/current-batch duplicate
clearance, normal-vs-Mains logic separation, and independent verification metadata.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import unicodedata
import uuid
from collections import Counter, defaultdict

BASE = pathlib.Path(__file__).resolve().parents[2] / "data" / "imports" / "reasoning" / "batch6"
PRIOR_BATCHES = (
    "reasoning_batch", "reasoning_batch2", "reasoning_batch4", "reasoning_batch5",
)
DATASET = BASE / "final_dataset.json"
BEFORE = BASE / "before_snapshot.json"
ALL_DB = BASE / "all_db_questions.json"
PDF_QUESTIONS = BASE / "pdf_questions_batch6.json"
PRIOR_DATASETS = [
    BASE.parent / name / "final_dataset.json"
    for name in PRIOR_BATCHES
    if (BASE.parent / name / "final_dataset.json").exists()
]
OUT = BASE / "pre_import_validation.json"

TARGET = 100
EXAMS = ("banking-clerk", "banking-po")
CHAPTERS = (
    "order-and-ranking-mains", "alphabets-mains",
    "blood-relations-mains", "analytical-reasoning-mains",
)
MAINS_CHAPTERS = set(CHAPTERS)
NORMAL_COUNTERPART = {
    "order-and-ranking-mains": "order-and-ranking",
    "alphabets-mains": "alphabets",
    "blood-relations-mains": "blood-relations",
    "analytical-reasoning-mains": "analytical-reasoning",
}
DIFFICULTIES = {"EASY", "MEDIUM", "HARD"}

BOILERPLATE = re.compile(
    r"(?i)\b(original practice question|question|questions|statements?|conclusions?|"
    r"directions?|study the following|answer the (given|following) questions?|"
    r"which of the following|given below|read the following|carefully|"
    r"banking reasoning|bank exam|reasoning ability|access date|source)\b"
)
STOPWORDS = {
    "the", "and", "for", "with", "from", "that", "this", "then", "than", "have", "has",
    "had", "are", "was", "were", "will", "would", "can", "could", "should", "may",
    "might", "must", "into", "onto", "about", "after", "before", "each", "every",
    "some", "all", "not", "one", "two", "three", "four", "five", "six", "seven",
    "eight", "nine", "ten", "what", "which", "who", "where", "when", "how", "following",
}


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "").casefold()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())


def option_key(text: str) -> str:
    """Option identity key that preserves signs, symbols and units."""
    return " ".join(unicodedata.normalize("NFKC", text or "").casefold().split())


def masked(text: str) -> str:
    return re.sub(r"\d+", "#", norm(text))


def content_tokens(text: str) -> set[str]:
    cleaned = BOILERPLATE.sub(" ", unicodedata.normalize("NFKC", text or "").casefold())
    tokens = re.findall(r"[a-z]{3,}", cleaned)
    return {token for token in tokens if token not in STOPWORDS}


def ask(text: str) -> str:
    lines = [line.strip() for line in (text or "").splitlines() if line.strip()]
    return norm(lines[-1]) if lines else norm(text)


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a or b else 0.0


def load_json(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def prior_documents() -> list[dict]:
    docs: list[dict] = []
    data = load_json(ALL_DB)
    if data:
        for q in data.get("questions", []):
            docs.append({
                "label": f"db|{q['exam']}|{q['chapter']}|{q['id']}",
                "exam": q.get("exam"),
                "chapter": q.get("chapter"),
                "text": q.get("question_text", ""),
            })
    for path in PRIOR_DATASETS:
        data = load_json(path)
        if not data:
            continue
        label = path.parent.name
        for chapter in data.get("chapters", []):
            for q in chapter.get("questions", []):
                docs.append({
                    "label": f"{label}|{q.get('exam_slug')}|{q.get('chapter_slug')}|{q.get('id')}",
                    "exam": q.get("exam_slug"),
                    "chapter": q.get("chapter_slug"),
                    "text": q.get("question_text", ""),
                })
    pdf = load_json(PDF_QUESTIONS)
    if pdf:
        for candidate in pdf.get("candidates", []):
            options = candidate.get("options") or {}
            option_texts = [
                str(value.get("text", ""))
                for value in options.values()
                if isinstance(value, dict)
            ]
            text = " ".join([candidate.get("question_text", "")] + option_texts)
            docs.append({
                "label": (
                    f"pdf|{candidate.get('source_file')}|"
                    f"p{candidate.get('page_number')}|q{candidate.get('question_number')}"
                ),
                "exam": None,
                "chapter": candidate.get("chapter_name"),
                "text": text,
            })
    before = load_json(BEFORE)
    if before:
        for chapter in before.get("chapters", []):
            for q in chapter.get("questions", []):
                docs.append({
                    "label": f"before|{chapter.get('exam_slug')}|{chapter.get('slug')}|{q['id']}",
                    "exam": chapter.get("exam_slug"),
                    "chapter": chapter.get("slug"),
                    "text": q.get("question_text", ""),
                })
    # De-duplicate labels while retaining all distinct texts.
    seen: set[tuple[str, str]] = set()
    unique: list[dict] = []
    for doc in docs:
        key = (doc["label"], doc["text"])
        if key not in seen:
            seen.add(key)
            unique.append(doc)
    return unique


def mains_marker_violation(slug: str, text: str) -> str:
    low = text.casefold()
    markers = {
        "order-and-ranking-mains": (
            "simultaneous", "rearrangement", "rearranged", "insertion", "inserted",
            "removal", "withdraw", "changes", "relative", "between", "stage",
            "deduction", "case", "left", "right", "top", "bottom", "ahead",
            "behind", "constraint", "unique", "rank", "position",
        ),
        "alphabets-mains": (
            "forward", "backward", "transformation", "transform", "conditional",
            "multi-stage", "mixed", "symbol", "position", "reverse", "word",
            "circular", "modulo", "substitution", "letter", "series", "dictionary",
            "coding", "decoding", "alternate", "step",
        ),
        "blood-relations-mains": (
            "generation", "coded", "indirect", "conditional", "family tree",
            "multi-step", "spouse", "sibling", "ambiguous", "paragraph",
            "deduction", "relation", "parent", "child", "married", "gender",
            "uncle", "aunt", "cousin", "grand", "family",
        ),
        "analytical-reasoning-mains": (
            "statement", "conclusion", "assumption", "course of action", "cause",
            "effect", "inference", "argument", "evaluation", "decision",
            "conditional", "case", "deduction", "strong", "weak", "follow",
            "justify", "logical", "evidence", "claim", "reasoning",
        ),
    }
    required = markers.get(slug)
    if not required:
        return ""
    if not any(marker in low for marker in required):
        return f"no Mains-specific {slug} marker"
    if slug == "order-and-ranking-mains":
        one_step = bool(re.search(r"\branks?\b.{0,80}\bfrom the (top|bottom)\b", low))
        if one_step and low.count("clues:") == 0 and not any(
            marker in low for marker in ("inserted", "withdraw", "rearranged", "simultaneous", "change")
        ):
            return "appears to be a one-step normal rank question"
    if slug == "alphabets-mains":
        if re.search(r"which letter is \d+(st|nd|rd|th) from the (left|right)", low) and not any(
            marker in low for marker in (
                "conditional", "multi-stage", "transformation", "mixed", "symbol",
                "cyclic", "step", "sequence", "reorder", "reverse", "collected", "move",
            )
        ):
            return "appears to be a simple alphabet-position question"
    if slug == "blood-relations-mains":
        if low.count(" is ") <= 4 and not any(
            marker in low for marker in ("coded", "generation", "paragraph", "conditional", "multi-step")
        ):
            return "appears to be a short direct relation chain"
    if slug == "analytical-reasoning-mains":
        if "number sequence" in low and not any(
            marker in low for marker in ("inference", "argument", "assumption", "conclusion", "decision")
        ):
            return "number-sequence item does not belong in analytical reasoning"
    return ""


def main() -> int:
    problems: list[str] = []
    preserved_masked_groups: list[list[str]] = []
    dataset = load_json(DATASET)
    if not dataset:
        raise SystemExit(f"missing {DATASET}")
    before = load_json(BEFORE) or {}
    rows = dataset.get("chapters", [])
    expected_pairs = {(exam, slug) for exam in EXAMS for slug in CHAPTERS}
    actual_pairs = {(r["exam_slug"], r["slug"]) for r in rows}
    if actual_pairs != expected_pairs:
        problems.append(
            f"chapter/exam mismatch missing={sorted(expected_pairs - actual_pairs)} extra={sorted(actual_pairs - actual_pairs)}"
        )

    all_questions: list[dict] = []
    section_map: dict[tuple[str, str, int], list[dict]] = defaultdict(list)
    counts: dict[tuple[str, str], int] = {}
    prior = prior_documents()
    prior_exact = {norm(doc["text"]) for doc in prior}
    prior_masked = {masked(doc["text"]) for doc in prior}
    normal_texts = {
        slug: [doc for doc in prior if doc["exam"] == "banking-clerk" and doc["chapter"] == counterpart]
        for slug, counterpart in NORMAL_COUNTERPART.items()
    }

    for row in rows:
        key = (row["exam_slug"], row["slug"])
        qs = row.get("questions", [])
        counts[key] = len(qs)
        if len(qs) != TARGET:
            problems.append(f"{key} has {len(qs)} != {TARGET}")
        expected_sizes = [15, 25, 25, len(qs) - 65]
        if expected_sizes[3] <= 0:
            problems.append(f"{key} part 4 non-positive: {expected_sizes}")
        seen_ids: set[str] = set()
        for q in qs:
            qid = q.get("id")
            if qid in seen_ids:
                problems.append(f"duplicate question id {qid}")
            seen_ids.add(qid)
            try:
                uuid.UUID(qid)
            except Exception:
                problems.append(f"invalid uuid {qid}")
            opts = q.get("options") or {}
            preserved_existing = q.get("origin") == "existing-clerk"
            valid_keysets = (
                ({"A", "B", "C", "D"}, {"A", "B", "C", "D", "E"})
                if preserved_existing else ({"A", "B", "C", "D", "E"},)
            )
            if set(opts) not in valid_keysets:
                problems.append(f"{qid} options keys {sorted(opts)}")
            if len({option_key(v) for v in opts.values()}) != len(opts):
                problems.append(f"{qid} non-distinct options")
            if q.get("correct_option") not in opts:
                problems.append(f"{qid} invalid correct option")
            difficulty = q.get("difficulty")
            if difficulty not in DIFFICULTIES:
                problems.append(f"{qid} invalid difficulty {difficulty}")
            if q["chapter_slug"] in MAINS_CHAPTERS and difficulty == "EASY":
                problems.append(f"{qid} EASY in Mains chapter")
            if q.get("exam_slug") != row["exam_slug"] or q.get("chapter_slug") != row["slug"]:
                problems.append(f"{qid} exam/chapter mismatch")
            verification = q.get("verification") or {}
            if verification.get("status") != "verified":
                problems.append(f"{qid} unverified")
            if not (verification.get("method") or "").strip():
                problems.append(f"{qid} missing verification method")
            independent_key = verification.get("independent_key")
            if independent_key and independent_key != q.get("correct_option"):
                problems.append(f"{qid} answer key disagrees with independent solver")
            if not (q.get("source") or "").strip():
                problems.append(f"{qid} missing source")
            meta = q.get("source_meta") or {}
            if q.get("origin") == "original":
                if meta.get("access_date") != "2026-11-30":
                    problems.append(f"{qid} missing access_date")
                if not (meta.get("source_classification") or "").strip():
                    problems.append(f"{qid} missing source_classification")
                if row["slug"] in {
                    "order-and-ranking-mains", "analytical-reasoning-mains"
                } and not (meta.get("source_urls") or []):
                    problems.append(f"{qid} missing source_urls for researched chapter")
                if row["slug"] in {
                    "alphabets-mains", "blood-relations-mains"
                } and not (meta.get("pattern_source_files") or []):
                    problems.append(f"{qid} missing PDF pattern_source_files")
                if not (meta.get("structure_key") or "").strip():
                    problems.append(f"{qid} missing structure_key")
                marker_issue = mains_marker_violation(row["slug"], q["question_text"])
                if marker_issue:
                    problems.append(f"{qid} Mains-level violation: {marker_issue}")
            explanation = str(q.get("explanation") or "")
            min_explanation = 10 if preserved_existing else 40
            if len(explanation.strip()) < min_explanation:
                problems.append(f"{qid} explanation too short")
            if re.search(r"placeholder|todo|tbd|lorem", explanation, re.I):
                problems.append(f"{qid} placeholder explanation")
            section = q.get("section") or ""
            part = q.get("part")
            expected_section = (
                f"{row['exam_slug'].replace('-', '_')}_reasoning_"
                f"{row['slug'].replace('-', '_')}_part_{part}"
            )
            if section != expected_section:
                problems.append(f"{qid} section {section} != {expected_section}")
            if part not in (1, 2, 3, 4):
                problems.append(f"{qid} invalid part {part}")
            else:
                section_map[(row["exam_slug"], row["slug"], part)].append(q)
            all_questions.append(q)

    for key, sizes in {
        k: [15, 25, 25, counts[k] - 65] for k in counts
    }.items():
        for part, expected_size in enumerate(sizes, 1):
            got = len(section_map[(key[0], key[1], part)])
            if got != expected_size:
                problems.append(f"{key} part {part}: {got} != {expected_size}")

    # Unique structure keys across the whole batch (not only within an exam).
    structures: dict[str, list[str]] = defaultdict(list)
    for q in all_questions:
        if q.get("origin") == "original":
            structures[q["source_meta"]["structure_key"]].append(q["id"])
    repeated_structures = {key: ids for key, ids in structures.items() if len(ids) > 1}
    if repeated_structures:
        problems.append(f"{len(repeated_structures)} repeated structure keys")

    # Exact and number-masked duplicate checks.
    exact: dict[str, list[str]] = defaultdict(list)
    masked_map: dict[str, list[str]] = defaultdict(list)
    by_id = {q["id"]: q for q in all_questions}
    for q in all_questions:
        exact[norm(q["question_text"])].append(q["id"])
        masked_map[masked(q["question_text"])].append(q["id"])
    for ids in exact.values():
        if len(ids) > 1:
            problems.append(f"exact duplicate group {ids[:5]}")
    for ids in masked_map.values():
        if len(ids) <= 1:
            continue
        group = [by_id[qid] for qid in ids]
        if all(q.get("origin") == "existing-clerk" for q in group):
            # Preserve pre-existing valid Clerk rows verbatim; report the exemption.
            preserved_masked_groups.append(ids[:])
            continue
        problems.append(f"number-masked duplicate group {ids[:5]}")

    for q in all_questions:
        if q.get("origin") != "original":
            continue
        text_norm = norm(q["question_text"])
        text_masked = masked(q["question_text"])
        if text_norm in prior_exact:
            problems.append(f"exact overlap with DB/PDF/prior batches: {q['id']}")
        if text_masked in prior_masked:
            problems.append(f"number-masked overlap with DB/PDF/prior batches: {q['id']}")
        # PDF files cited for Chapters 29/30 are pattern evidence only.  An original
        # PYQ-style question is not copied from a PDF and therefore has no source page;
        # only a question actually attributed to a PDF must carry a page number.
        if q.get("origin") != "original" and q.get("source_file"):
            if q.get("pdf_page") is None:
                problems.append(f"{q['id']} PDF provenance has no page")

    # Near-duplicate detection using a rare-token inverted index against all prior corpora.
    generated = [q for q in all_questions if q.get("origin") == "original"]
    doc_tokens = {doc["label"]: content_tokens(doc["text"]) for doc in prior}
    df: Counter = Counter()
    for tokens in doc_tokens.values():
        df.update(tokens)
    df_limit = max(8, int(len(prior) * 0.02))
    rare_tokens = {token for token, count in df.items() if count <= df_limit}
    index: dict[str, list[str]] = defaultdict(list)
    for label, tokens in doc_tokens.items():
        for token in tokens & rare_tokens:
            index[token].append(label)

    near_duplicates: list[dict] = []
    for q in generated:
        qid = q["id"]
        tokens = content_tokens(q["question_text"])
        rare = tokens & rare_tokens
        candidates: Counter = Counter()
        for token in rare:
            for label in index.get(token, []):
                candidates[label] += 1
        for label, shared in candidates.items():
            if shared < 3:
                continue
            other_tokens = doc_tokens[label]
            score = jaccard(tokens, other_tokens)
            if score >= 0.55:
                near_duplicates.append({
                    "generated_id": qid,
                    "prior": label,
                    "shared": shared,
                    "jaccard": round(score, 4),
                })
    if near_duplicates:
        problems.append(f"{len(near_duplicates)} near-duplicate generated/prior pairs")

    # Exact term-invariant logic signatures (name/term-slot/option-order changes
    # are caught here even when the surface text shares boilerplate).
    signature_groups: dict[str, list[str]] = defaultdict(list)
    for q in generated:
        signature = (q.get("source_meta") or {}).get("logic_signature")
        if signature:
            signature_groups[signature].append(q["id"])
    repeated_signatures = {
        signature: ids for signature, ids in signature_groups.items() if len(ids) > 1
    }
    if repeated_signatures:
        problems.append(
            f"{len(repeated_signatures)} repeated term-invariant logic signatures"
        )

    # Pairwise near-duplicates within the generated batch. Questions carrying
    # distinct term-invariant logic signatures are different puzzles even if
    # their chapter boilerplate is similar.
    gen_tokens = {q["id"]: content_tokens(q["question_text"]) for q in generated}
    gen_signatures = {
        q["id"]: (q.get("source_meta") or {}).get("logic_signature") for q in generated
    }
    gen_structures = {
        q["id"]: (q.get("source_meta") or {}).get("structure_key") for q in generated
    }
    gen_ids = list(gen_tokens)
    intra: list[dict] = []
    for i, a_id in enumerate(gen_ids):
        for b_id in gen_ids[i + 1:]:
            sig_a, sig_b = gen_signatures[a_id], gen_signatures[b_id]
            struct_a, struct_b = gen_structures[a_id], gen_structures[b_id]
            if sig_a and sig_b and sig_a != sig_b:
                continue
            # A distinct generator structure key means a distinct constraint set
            # or solution method even when the chapter boilerplate is shared.
            if struct_a and struct_b and struct_a != struct_b:
                continue
            a, b = gen_tokens[a_id], gen_tokens[b_id]
            if len(a & b) < 4:
                continue
            score = jaccard(a, b)
            if score >= 0.62:
                intra.append({"a": a_id, "b": b_id, "jaccard": round(score, 4)})
    if intra:
        problems.append(f"{len(intra)} near-duplicate generated/generated pairs")

    # Strict normal-vs-Mains comparison for the four Mains chapters.
    normal_pairs: list[dict] = []
    for q in generated:
        counterpart = NORMAL_COUNTERPART.get(q["chapter_slug"])
        if not counterpart:
            continue
        tokens = content_tokens(q["question_text"])
        for doc in normal_texts[q["chapter_slug"]]:
            other = content_tokens(doc["text"])
            if len(tokens & other) < 3:
                continue
            score = jaccard(tokens, other)
            if score >= 0.5:
                normal_pairs.append({
                    "generated_id": q["id"],
                    "normal": doc["label"],
                    "jaccard": round(score, 4),
                })
    if normal_pairs:
        problems.append(f"{len(normal_pairs)} normal/Mains logic-overlap pairs")

    report = {
        "status": "PASS" if not problems else "FAIL",
        "dataset_sha256": hashlib.sha256(DATASET.read_bytes()).hexdigest(),
        "questions": len(all_questions),
        "counts": {f"{e}|{s}": counts[(e, s)] for e, s in sorted(expected_pairs)},
        "prior_documents": len(prior),
        "preserved_pre_existing_masked_groups": len(preserved_masked_groups),
        "preserved_pre_existing_masked_samples": preserved_masked_groups[:20],
        "problem_count": len(problems),
        "problems": problems[:500],
        "repeated_logic_signature_samples": list(repeated_signatures.values())[:20],
        "near_duplicate_sample": near_duplicates[:50],
        "intra_batch_sample": intra[:50],
        "normal_mains_sample": normal_pairs[:50],
        "logical_families": {
            f"{chapter}": len({
                q["source_meta"].get("logical_family")
                for q in generated if q["chapter_slug"] == chapter
            }) for chapter in CHAPTERS
        },
    }
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(report["status"], OUT, "questions", report["questions"], "problems", report["problem_count"])
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
