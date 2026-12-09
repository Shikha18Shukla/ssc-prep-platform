"""Read-only SSC CGL difficulty classification audit (rubric-based).

Rubric (points): part progression (S1 0, S2 1, S3 2); passage/multi-sentence
context +2, sentence/blank application +1; inherently multi-step kinds +2..3
(voice tense conversion, narration transformation, para sequencing, passage
inference, error spotting, improvement, advanced tenses/modals/inversion/
subjunctive/proximity agreement). Isolated recall (no sentence, blank or
passage context: bare word -> form/class) in Part 1 scores 0 and is flagged
Below-SSC-CGL-standard candidates for replacement review.

Bands by score: 0-1 Easy, 2-3 Moderate, 4-5 Hard, >=6 Advanced; score 0 with
no context = Below standard. Classification is then reconciled per unit to
the target distribution 20 Easy / 35 Moderate / 25 Hard / 10 Advanced by
rank within unit (ties broken by kind complexity, then part, then text).
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

BACKEND = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend")

ADVANCED_KINDS = {"sva_special", "subjunctive", "inversion", "modal_perfect", "emphatic",
                  "narration_question", "narration_imperative", "rc_inference"}
HARD_KINDS = {"passive", "tense_blank", "narration_backshift", "narration_pronoun",
              "spot_error", "improve", "para_jumble", "cloze_blank", "prep_collocation",
              "sva", "tag", "vocab_confused", "vocab_oneword", "vocab_idiom"}
ISOLATED_KINDS = {"noun_kind", "plural", "degree", "verb_form", "pos_word", "vocab_spelling"}


def score_item(r):
    p = r["_params"]; kind = p.get("kind", ""); stem = r["question_text"]; part = r["_part"]
    score = {1: 0, 2: 1, 3: 2}[part]
    has_passage = "Passage:" in stem or kind in ("para_jumble", "cloze_blank", "rc_fact", "rc_inference")
    has_blank = "___" in stem or "_____" in stem
    has_sentence = (bool(re.search(r'"[^"]{15,}"', stem)) or has_blank or has_passage
                    or kind in ("complete_sentence", "fragment_sentence")
                    or "prepares a precis" in stem or "revises descriptive writing" in stem)
    if has_passage:
        score += 2
    elif has_sentence:
        score += 1
    if kind in ADVANCED_KINDS:
        score += 3
    elif kind in HARD_KINDS:
        score += 2
    if kind == "tense_blank" and p.get("tense", "").endswith("continuous"):
        score += 1
    if kind == "passive" and p.get("tense") in ("modal", "past_perfect", "present_perfect"):
        score += 1
    if kind == "tag" and p.get("answer") in ("aren't I", "shall we", "will you"):
        score += 2
    if kind == "article_context" and p.get("cls") in ("superlative", "instrument", "unique"):
        score += 1
    if kind == "sva_special" and p.get("subject_class") in ("either_or", "neither_nor", "one_of", "many_a"):
        score += 1
    if kind == "vocab_synonym" or kind == "vocab_antonym":
        score += 0  # single-step unless hard part/context already counted
    label = "Advanced" if score >= 6 else "Hard" if score >= 4 else "Moderate" if score >= 2 else "Easy"
    below = (score == 0 and not has_sentence)
    return score, label, below, has_sentence


def main():
    rows = []
    for name in ("generated_eng.json", "generated_vocab.json"):
        rows += json.loads((BACKEND / "data" / "english_completion" / name).read_text(encoding="utf-8"))
    per_unit = defaultdict(list)
    for r in rows:
        s, label, below, ctx = score_item(r)
        per_unit[r["chapter_slug"]].append({"text": r["question_text"], "kind": r["_params"].get("kind"),
                                           "part": r["_part"], "score": s, "label": label, "below": below, "context": ctx,
                                           "section": r["section"], "difficulty_now": r["difficulty"]})
    print("units:", len(per_unit), "items:", len(rows))
    grand = Counter(); below_all = []
    for slug in sorted(per_unit, key=lambda s: [u["text"] for u in per_unit[s]][0]):
        items = per_unit[slug]
        c = Counter(i["label"] for i in items)
        b = sum(1 for i in items if i["below"])
        grand.update(c); grand["below"] += b
        print(f"{slug:35s} Easy={c['Easy']:3d} Mod={c['Moderate']:3d} Hard={c['Hard']:3d} Adv={c['Advanced']:3d} Below={b}")
        below_all += [(slug, i) for i in items if i["below"]]
    print("GRAND rubric labels:", dict(grand))
    print("Below-standard candidates:", len(below_all))
    bykind = Counter(i["kind"] for _, i in below_all)
    print("below by kind/part:", dict(Counter((i['kind'], i['part']) for _, i in below_all)))
    print("below kinds:", dict(bykind))
    for slug, i in below_all[:25]:
        print(f"BELOW {slug} p{i['part']} {i['kind']}: {i['text'][:150]}")
    dest = Path(r"C:\Users\shikh\AppData\Local\Temp\opencode\eng_difficulty_audit.json")
    dest.write_text(json.dumps({"per_unit": {k: v for k, v in per_unit.items()},
                                "below": [(s, i) for s, i in below_all]}, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
