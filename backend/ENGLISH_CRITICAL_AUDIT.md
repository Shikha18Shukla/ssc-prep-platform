# SSC English — Critical Audit (read-only)

Date: 2026-12-08 · Scope: SSC English subject `ec77c1b9-6470-4b18-bcfe-8f1bb0d34631` only · DB: local `127.0.0.1:5432/ssc_prep` (process-only override in audit script; `.env` untouched) · **No database writes, no generation, no imports, no commits were performed by this audit.** Audit script: `backend/scripts/eng_critical_audit.py`; machine-readable output: temp `eng_critical_audit.json`.

## Method (coverage)

1. **DB inventory** for every SSC English chapter: stored active/all questions, section split (`_part_1/2/3`), `is_pyq` counts, `source` field census.
2. **API availability** per section computed through the real `test_service.get_test_availability` (read-only; no attempts created).
3. **Independent recomputation for every stored question**: each DB row was matched 1:1 (normalised text) to `backend/data/english_completion/generated_eng.json` (1,980/1,980 matched; correct-answer text, section, difficulty and explanation verified equal between DB and artifact), then the answer was recomputed from the item parameters using auditor-owned rules (`scripts/eng_audit.py`: verb-form/tense/passive composition, POS/noun/article lexicons, pronoun tables, narration maps, tag composition, collocation tables, para-order slot reconstruction, cloze blank and RC fact↔passage checks, spot-error token reconstruction, improvement replacement). The stored key was never used as the verifier.
4. **Structural checks on DB rows**: exactly 4 options, exactly 1 correct, distinct option texts, explanation contains the correct answer.
5. **Duplicates**: exact normalised-text duplicates across SSC English; token-set Jaccard near-duplicate pairs within each unit.
6. **Ambiguity screen**: for items whose auditor rule returns an acceptable *set*, checked whether any distractor also falls in the set, then classified each flag against the cues actually present in the stem (antecedent name/gender, tense markers, logic direction, letter context).

**Limitations (honest coverage boundaries):** recomputation is by independent automated rules/lexicons, not by a human reading all 1,980 items aloud; `fact`-kind items (39) are verified against a fact-value lexicon plus punctuation/quotation format rules rather than derivation; `prep_time`/`prep_place` context heuristics (58 items) encode standard collocation/context rules; near-duplicate analysis is within-unit token Jaccard (cross-unit pairs were covered by exact-match only); no external source documents exist to check against (see Provenance), so “adapted vs reproduced” could only be established as *none* from artifacts + metadata.

## Unit-by-unit table

| Unit | DB chapter ID | Stored questions (S1/S2/S3) | API-available (S1/S2/S3) | Independently verified (recompute pass) | Issues | Provenance |
|---|---|---:|---:|---:|---|---|
| Introduction (`introduction`, inactive) | `0a078cf5-31a7-4da3-8c45-5614a172c27c` | 0 (0/0/0) | 422/422/422 | 0 (no items) | Hidden by design (`is_active=false`); 0 questions/attempts/history | n/a — no questions |
| Descriptive (`descriptive`) | `6808cc18-cf45-4d23-832a-216a1eae932f` | 90 (20/30/40) | 20/30/40 | 90 | **5 genuinely ambiguous** letter-format items (see below); MCQ-about-writing limitation | Cat-1 original AI-generated (90 matched) |
| Parts of Speech (`parts-of-speech`) | `4b4d2d8a-0df8-45ff-8c31-14a18972a979` | 90 (20/30/40) | 20/30/40 | 90 | none found | Cat-1 original (90) |
| Basics of Grammar (`basics-of-grammar`) | `99e4995a-c572-4cd1-8aac-d69368a026a4` | 90 (20/30/40) | 20/30/40 | 90 | 4 punctuation items flagged by case-insensitive distinctness check only (exact texts distinct; by design) | Cat-1 original (90) |
| Noun (`noun`) | `3fc0ae9d-ea94-4cc5-8e17-f0cf0b6a8aac` | 90 (20/30/40) | 20/30/40 | 90 | none found | Cat-1 original (90) |
| Pronoun (`pronoun`) | `1bd42b96-0196-46c9-b767-533f171a8156` | 90 (20/30/40) | 20/30/40 | 90 | 20 broad-set flags, all resolved by antecedent gender/addressee cues in stem | Cat-1 original (90) |
| Adjective (`adjective`) | `cdbd82a0-99f4-4102-a2f0-dec5198a0771` | 90 (20/30/40) | 20/30/40 | 90 | none found | Cat-1 original (90) |
| Article (`article`) | `5209221e-31a1-47f7-977f-3a5c87e896c0` | 90 (20/30/40) | 20/30/40 | 90 | none found | Cat-1 original (90) |
| Verb Basics (`verb-basics`) | `6f43f92d-d428-4756-b075-596d7632d597` | 90 (20/30/40) | 20/30/40 | 90 | none found | Cat-1 original (90) |
| Verb Advance (`verb-advance`) | `409e07ff-0fef-419a-90ba-1e30a188c253` | 90 (20/30/40) | 20/30/40 | 90 | 2 near-dup pairs ≥0.90 (template variants) | Cat-1 original (90) |
| Subject and Verb Agreement (`subject-and-verb-agreement`) | `ba86494d-26dc-44df-b0e8-8d7e606d1e57` | 90 (20/30/40) | 20/30/40 | 90 | 29 broad-set flags, all resolved by tense cues in stem (e.g. “present today” → *is*) | Cat-1 original (90) |
| Tense (`tense`) | `2fc35bfc-40d8-4a06-98d2-0d69e17099ca` | 90 (20/30/40) | 20/30/40 | 90 | none found | Cat-1 original (90) |
| Voice (`voice`) | `9d20b971-45da-4423-8123-2cb5c845a62d` | 90 (20/30/40) | 20/30/40 | 90 | none found | Cat-1 original (90) |
| Adverb (`adverb`) | `d0ce953a-3429-472d-bf50-5a7184737d85` | 90 (20/30/40) | 20/30/40 | 90 | none found | Cat-1 original (90) |
| Conjunction (`conjunction`) | `052e8e84-22a1-42db-9822-3d1e69dc3d68` | 90 (20/30/40) | 20/30/40 | 90 | 4 broad-set flags, resolved by logic direction (comma+result clause → *so*, not *because*) | Cat-1 original (90) |
| Narration (`narration`) | `e7b3db28-efdb-46cc-b240-4ca86abd4469` | 90 (20/30/40) | 20/30/40 | 90 | 4 broad-set flags, resolved by speaker gender in stem; 1 near-dup pair ≥0.90 | Cat-1 original (90) |
| Question Tag (`question-tag`) | `86dc4812-1ccc-4ba1-8aaf-5ad1f690b772` | 90 (20/30/40) | 20/30/40 | 90 | 1 near-dup pair ≥0.90 | Cat-1 original (90) |
| Preposition (`preposition`) | `54bb6f37-a97f-482a-8f3d-0600ab4a5339` | 90 (20/30/40) | 20/30/40 | 90 | none found by recomputation; items rely on idiomatic context reading (intended answer is the only option fitting the phrase) | Cat-1 original (90) |
| Para Jumble (`para-jumble`) | `f71083df-bf33-40a9-a361-d5c4945163b2` | 90 (20/30/40) | 20/30/40 | 90 | 46 near-dup pairs ≥0.90 (shared activity vocabulary across variants; 0 pairs ≥0.95, 0 identical sentence-sets after generator fix) | Cat-1 original (90) |
| Cloze Test (`cloze-test`) | `efd06af7-52cd-4633-baae-c4d494a48f17` | 90 (20/30/40) | 20/30/40 | 90 | 3 near-dup pairs ≥0.95 + 2 ≥0.90 (shared passage boilerplate, different slots/blanks) | Cat-1 original (90) |
| Reading Comprehension (`reading-comprehension`) | `719c3d7c-dd2a-4fbc-a412-77f03a5c02c1` | 90 (20/30/40) | 20/30/40 | 90 | 3 near-dup pairs ≥0.90 (template passages, different facts) | Cat-1 original (90) |
| Spotting Errors (`spotting-errors`) | `453ce466-2ac1-4e2c-b243-5531b48f90d6` | 90 (20/30/40) | 20/30/40 | 90 | 11 near-dup pairs ≥0.90 (short template sentences) | Cat-1 original (90) |
| Sentence Improvement (`sentence-improvement`) | `a21d1d00-bff6-4879-9344-6808509e6380` | 90 (20/30/40) | 20/30/40 | 90 | none found | Cat-1 original (90) |
| Vocabulary (`vocabulary`) | `6010abbb-51ba-4d53-9693-04ed90a0370d` | **0 (0/0/0)** | **0/0/0** | 0 (no items) | **No questions exist** — see failure reason below | n/a — no questions |

## Totals

- **Total questions audited:** 1,980 stored SSC English questions (22 supplied units × 90). Introduction and Vocabulary contribute 0 items.
- **Fully correct:** **1,975** (recompute pass + structural pass + exactly one defensible answer).
- **Incorrect:** **0** (no recomputation failures; no field mismatches DB vs generated artifact).
- **Ambiguous:** **5 genuinely ambiguous** (all Descriptive/letter-format; IDs below). A further 57 items were flagged by the broad acceptable-set screen and resolved as uniquely correct from stem cues (Pronoun 20, SVA 29, Conjunction 4, Narration 4) — not counted as ambiguous.
- **Duplicated:** exact duplicates **0**. Near-duplicate *pairs* (token Jaccard, within unit): ≥0.99: **0**; ≥0.95: **3** (all Cloze); ≥0.90: **69 pairs** total (Para Jumble 46, Spotting Errors 11, Cloze 5 incl. the ≥0.95s, RC 3, Verb Advance 2, Narration 1, Question Tag 1). These are template variants (different names/facts/activities), not identical questions.
- **Unknown provenance:** **0 of 1,980**.

### Genuinely ambiguous items (Descriptive, letter_map) — both options defensible
Stems whose options contain two standard formal-letter conventions (e.g. “Sir/Madam” vs “Respected Sir/Madam” for an unknown principal; “Yours faithfully” vs “Yours sincerely”):
`406422e5-199a-4b2d-9725-c36d1241c33e`, `11bcbec2-ebe9-40d0-b5b7-61a0965db319`, `b6e6f2ef-5e36-4807-a2d1-06fe4514476b`, `2f33c137-0fdc-4a53-bb65-67efaf7dce01`, `96e54643-ba18-4dfc-8bca-216c87527187`.
(Flagged only — not corrected, per audit-only instruction. Remedy when authorised: replace the competing distractor.)

### Structural note (not defects)
4 Basics-of-Grammar punctuation items (`28dec830…`, `5333a219…`, `cef9c5eb…`, `fc95ef03…`) have options differing only by capitalisation/punctuation, so a case-insensitive distinctness check reports 3; exact-text distinctness is 4 with exactly 1 correct — correct by design for punctuation items. Explanations: 0 missing the correct answer. Bad-structure rows under exact-text rules: **0**.

## Provenance (exact breakdown)

All 1,980 SSC English questions are **Category 1 — Original AI-generated practice questions**:

- DB `source` census: 66 distinct source strings, every one of the form `Original: SSC English unit practice (<Unit>) with independently audited answer.` (22 units × EASY/MEDIUM/HARD × 20/40/30). `is_pyq=false` on all 1,980; SSC English PYQ count = **0**.
- Generating artifacts: `backend/scripts/eng_gen_grammar1.py` (CH-02–06), `eng_gen_grammar2.py` (CH-07–14), `eng_gen_grammar3.py` (CH-15–18), `eng_gen_grammar4.py` (CH-19–23), `eng_completion_common.py`, assembled by `eng_build.py` into `backend/data/english_completion/generated_eng.json` + `import_payload_eng.json`, imported via `eng_import.py` → `question_import_service`.
- Category 2 (adapted from identifiable source): **0**. Category 3 (reproduced PYQ): **0**. Category 4 (unknown): **0** at batch level — provenance is established per-item by the DB source string + 1:1 match to the generated dataset row.
- **No source PDFs, YouTube/video research records, source ledgers or page references exist for this English set** (none were used; generator scripts contain no external document/video citations — templates and word banks are hand-authored in the scripts). No citation is claimed beyond the script/dataset provenance above. Nothing in this set is labelled an official SSC question or PYQ.

## Vocabulary — specific failure reason

Vocabulary (`6010abbb-51ba-4d53-9693-04ed90a0370d`, active, `subcategory_id=NULL` exactly like the other SSC English chapters) has **zero stored questions**, therefore zero section rows and zero API availability (0/0/0). This is not a mapping/filter bug: the same chapter-mapping, active-flag and section-filter logic returns 20/30/40 for every sibling chapter, and availability correctly computes 0 here. Root cause: **no generation/import ever targeted this chapter** — it is a pre-existing extra catalogue chapter preserved untouched while the supplied CH-02…CH-23 set (22 units) was built; Vocabulary was not among the supplied units. Vocabulary-*named* questions elsewhere are Banking chapters (`banking-po`/`banking-clerk` English “Vocabulary Based Questions”, 40 each; `banking-others` 0) — different exams/subjects, not usable as SSC Vocabulary sections.

## Introduction — records and dependencies

Row `0a078cf5-31a7-4da3-8c45-5614a172c27c` still exists, `is_active=false`, `display_order=1`. Dependencies: questions **0**, test attempts **0**, chapter rotations **0**, question history **0**. Deactivation therefore hides it with no data loss; API availability for its (non-existent) sections returns 422.

## Descriptive — special handling

All 90 Descriptive items are MCQs *about* descriptive writing (letter salutation/subscription/subject-line conventions, précis length ≈⅓, essay/report structure, connectors, paragraph unity/coherence). They are **not suitable as descriptive-writing production practice** and must not be represented as such: the engine is MCQ-only, so no free-writing response is captured or evaluated. As objective theory/convention questions they are auditable and pass recomputation (except the 5 ambiguous letter items above).

## PYQs

SSC English contains **0 PYQ records** (`is_pyq=true` count = 0 across all 24 chapters). Every stored English question is original practice (Category 1); none is mislabelled as a PYQ or official SSC question.

## 20/30/40 requirement verdict

- CH-02…CH-23 (22 supplied units): **met** — stored 20/30/40, API-available 20/30/40, recompute-verified 90/90 each (Descriptive: 89 unambiguous + 1… see note: 85 fully unambiguous + 5 ambiguous).
- Vocabulary: **not met** (0/0/0 — no questions exist).
- Introduction: hidden, 0 items (by design after the catalogue correction).

## Regression safety of this audit

Read-only: the audit ran `SELECT`s and read-only service availability calls on local `ssc_prep` only, with rollbacks after availability checks. No questions were generated, imported, deleted, updated or corrected; no commits/pushes. (Note: a full-backend-suite run launched earlier for the previous task completed during this audit — 494 passed, 3 failed: two expectations made obsolete by the intentional English beta-scope/catalogue changes, since updated and re-verified passing, plus the known order-dependent Google-auth flake which passes standalone. It uses the isolated test database and does not affect these audit numbers.)

## Final addendum (superseding the status above where stated)

Subsequent authorised phases resolved the open items in this report; see `ENGLISH_VOCABULARY_COMPLETION_REPORT.md` for full detail:

- **Five ambiguous Descriptive items fixed** (IDs in report §1): stems now state the explicit traditional-format rule; options/answers/IDs unchanged; Descriptive ambiguous flags 5 → 0.
- **Vocabulary completed**: 90 original questions imported (20/30/40). The “no questions exist” failure above is resolved — live DB/API show 20/30/40 available. Remaining limitation unchanged: Descriptive items are MCQs about writing conventions, not free-writing production.
- **Final totals (live-verified)**: 2,070 SSC English questions, 23 units × 90, 69 sections; recompute-pass 2,070/2,070; incorrect 0; genuine ambiguous 0; exact duplicates 0; unmatched 0; PYQ 0. The 57 stem-resolved broad-set flags and template near-duplicate analysis above remain as documented.
- **Difficulty**: `ADVANCED` added to the difficulty enum; every unit now stores exactly 20 Easy / 35 Medium / 25 Hard / 10 Advanced. Difficulty screen after contextualizing 40 isolated-recall stems: 0 below-standard candidates.
- **Banking originality**: 0 exact matches vs 24,162 Banking questions; only generic-rule near matches (different wording/answers).
- **Runtime**: DB-backed via API only; no answers exposed pre-submission; frontend has no hardcoded question content.
- **Regression**: full suite 498 passed / 0 failed (post-enum); frontend build passed; Vocabulary Section 1 live-created at 720 s in browser verification (verification attempt removed, baseline attempts 71 restored).
