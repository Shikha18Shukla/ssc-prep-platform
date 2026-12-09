# SSC English — Vocabulary Completion & Final Corrections Report

Date: 2026-12-08 · Local DB only (`127.0.0.1:5432/ssc_prep`, process-level override; `.env` untouched) · Not committed/pushed.

## 1. Five Descriptive corrections (IDs preserved, options/answers unchanged)

All five were ambiguous because both conventions are used in modern letter practice; each stem now states the explicit traditional-format rule, making exactly one option correct. Stems/explanations only were rewritten (also fixes “a application” → “an application” in #1). The accompanying auditor rule (`explicit_rule`) now returns a single answer for these items; Descriptive ambiguous flags: 5 → **0**.

| Question ID | Before (issue) | After (explicit context) | Correct answer (unchanged) |
|---|---|---|---|
| `406422e5-199a-4b2d-9725-c36d1241c33e` | Unknown principal salutation: “Sir/Madam” vs “Respected Sir/Madam” both defensible | “Under the textbook format in which an unnamed recipient is saluted only by the plain designation Sir/Madam, with no added honorific word…” | Sir/Madam |
| `11bcbec2-ebe9-40d0-b5b7-61a0965db319` | Unknown manager subscription: “Yours faithfully” vs “Yours sincerely” | “In the traditional British letter format, a letter saluted Sir/Madam because the recipient's name is unknown closes with…” | Yours faithfully |
| `b6e6f2ef-5e36-4807-a2d1-06fe4514476b` | Named recipient subscription: sincerely vs faithfully | “In the traditional British letter format, a recipient addressed by name closes with…” | Yours sincerely |
| `2f33c137-0fdc-4a53-bb65-67efaf7dce01` | Named officer subscription: sincerely vs faithfully | “In the traditional British letter format, a named recipient closes with…” | Yours sincerely |
| `96e54643-ba18-4dfc-8bca-216c87527187` | Unknown officer subscription: faithfully vs sincerely | “In the traditional British letter format, a letter saluted Sir/Madam because the officer's name is unknown closes with…” | Yours faithfully |

These remain MCQs about descriptive-writing conventions, not free-writing tests. Script: `backend/scripts/eng_fix_descriptive.py` (dry-run default; idempotent — second run: `planned=0, already_fixed=5`).

## 2. Vocabulary questions (90, original)

Generator: `backend/scripts/eng_gen_vocab.py` (deterministic, seed 7701) → `backend/data/english_completion/generated_vocab.json` + `import_payload_vocab.json` via `eng_build_vocab.py`; imported via `eng_import_vocab.py` through the real `question_import_service`.

Section counts: **Section 1 = 20, Section 2 = 30, Section 3 = 40** (`ssc_english_vocabulary_part_1/2/3`), all `is_pyq=False`.

Family mix (90): synonyms 20, antonyms 15, one-word substitutions 15, idioms & phrases 12, commonly confused words 12, contextual vocabulary 8, spelling 8. Every target word/phrase/answer is unique across the set (90 unique answers); polysemous words are asked with a sentence context. Difficulty metadata after final assignment: 20 Easy / 35 Medium / 25 Hard / 10 Advanced (see §4).

Inspection first: Banking “Vocabulary Based Questions” chapters (PO/Clerk, 40 each) were **not** copied or adapted — they belong to a different exam. No external vocabulary taxonomy/PDF/video source was used; banks are hand-authored in the generator.

## 3. All 23 units — final counts (live DB)

| # | Unit | Questions | Sections |
|---|---|---:|---|
| 1 | Descriptive | 90 | 20/30/40 |
| 2 | Parts of Speech | 90 | 20/30/40 |
| 3 | Basics of Grammar | 90 | 20/30/40 |
| 4 | Noun | 90 | 20/30/40 |
| 5 | Pronoun | 90 | 20/30/40 |
| 6 | Adjective | 90 | 20/30/40 |
| 7 | Article | 90 | 20/30/40 |
| 8 | Verb Basics | 90 | 20/30/40 |
| 9 | Verb Advance | 90 | 20/30/40 |
| 10 | Subject and Verb Agreement | 90 | 20/30/40 |
| 11 | Tense | 90 | 20/30/40 |
| 12 | Voice | 90 | 20/30/40 |
| 13 | Adverb | 90 | 20/30/40 |
| 14 | Conjunction | 90 | 20/30/40 |
| 15 | Narration | 90 | 20/30/40 |
| 16 | Question Tag | 90 | 20/30/40 |
| 17 | Preposition | 90 | 20/30/40 |
| 18 | Para Jumble | 90 | 20/30/40 |
| 19 | Cloze Test | 90 | 20/30/40 |
| 20 | Reading Comprehension | 90 | 20/30/40 |
| 21 | Spotting Errors | 90 | 20/30/40 |
| 22 | Sentence Improvement | 90 | 20/30/40 |
| 23 | Vocabulary | 90 | 20/30/40 |
| | **Total** | **2,070** | **69 sections** |

Introduction remains hidden/inactive with 0 items (by design). SSC English PYQs: **0**.

## 4. Difficulty standard (SSC CGL) — distribution verified in DB

`Difficulty` enum extended with `ADVANCED` (model `app/models/question.py`; Postgres `difficulty_level` type extended via `ALTER TYPE ... ADD VALUE`, local DB only). Per unit, exactly **20 EASY / 35 MEDIUM / 25 HARD / 10 ADVANCED** (verified live for all 23 units; totals 460/805/575/230). Assignment is by a rule-based rubric (`eng_difficulty_audit.py`: part progression, sentence/passage application, multi-step kinds — voice/narration transformations, para sequencing, passage inference, error-spotting/improvement, perfect/modal tenses, proximity agreement, special tags — ranked within unit; script `eng_assign_difficulty.py`, 423 records updated transactionally). Sections remain 20/30/40 at 36 s/question (720/1080/1440 s); difficulty is independent metadata and does not filter English section tests.

Below-standard screen: initial rubric flagged 70 isolated-recall Part-1 items (noun-kind by bare word 20, verb-form 10, comparative-degree 10, complete-sentence 10, précis/fact 20). The 40 truly context-free items (noun-kind, verb-form, degree) were rewritten as sentence-application items (same IDs/options/answers; `eng_fix_below.py`). The remaining 30 (sentence-option recognition, scenario-framed précis/fact) were reclassified Easy with context present. Final screen: **0 below-standard candidates**. Representative anchors: Easy = comparative in a than-sentence; Moderate = tense blank with time cue; Hard = passive/narration transformation, error-spotting with intervening phrase; Advanced = future-perfect-continuous, modal passive, either/or proximity agreement, RC inference, para-jumble chains.

## 5. Independent verification totals (2,070)

Recomputed independently (auditor-owned lexicons/rules in `eng_audit.py`, incl. new Vocabulary lexicons; stored keys never trusted), matched 1:1 DB↔datasets (2,070/2,070):

- Correct and verified: **2,070**
- Incorrect: **0**
- Ambiguous (genuine): **0** (5 Descriptive fixed; 57 broad-set flags in Pronoun/SVA/Conjunction/Narration are resolved by cues in their stems — antecedent gender/addressee, tense markers, logic direction — as itemised in `ENGLISH_CRITICAL_AUDIT.md`)
- Duplicate (exact): **0**
- Unresolved / unable to verify: **0**

## 6. Duplicate audit

Within-unit token Jaccard: ≥0.99: 0 pairs; ≥0.95: 3 (Cloze boilerplate variants); ≥0.90: 69 pairs (Para Jumble 46, Spotting 11, Cloze 5, RC 3, others) — template variants with different facts/names, not identical questions. Cross-unit ≥0.90: **0 pairs**. Vocabulary-internal: 1 pair ≥0.80 (aviary/apiary — distinct definitions), 0 ≥0.90.

## 7. Banking cross-bank originality

All 2,070 SSC English questions compared with all 24,162 Banking questions (`eng_banking_audit.py`): exact stem matches **0**; exact stem+options **0**; near matches ≥0.75: **2** (the same generic cause-connector pattern in Banking PO and Clerk “connectors” chapters — different wording and different correct connector; legitimate common grammar rule, not a copy); ≥0.90: **0**. No Banking passage/cloze content is reused. No confirmed Banking copies remain.

## 8. Provenance

All 2,070 questions are **original AI-generated SSC-style practice** (`is_pyq=False` everywhere in SSC English). DB `source` values are the established template `Original: SSC English unit practice (<Unit>) with independently audited answer.` (Vocabulary uses the same convention with its unit name). Generators: `eng_gen_grammar1–4.py`, `eng_gen_vocab.py`; datasets in `backend/data/english_completion/` (`generated_eng.json`, `generated_vocab.json`, refreshed import payloads). No source PDFs/videos/ledgers exist or were used for this set; nothing is labelled an official SSC/PYQ question. No Banking questions were copied.

## 9. Database before/after reconciliation

Before (snapshot `data/english_completion/snapshot_before_vocab_fix.json`): 36,974 questions / 158,649 options; SSC English 1,980 in 66 sections; attempts 71, answers 272, users 4, rotations 4, history 117; Maths 9,003; Banking 24,162.
Dry-runs before apply: Descriptive fix planned exactly **5** updates; Vocabulary import `would_import=90, duplicates=0, errors=0`.
Applied transactionally: 5 stem/explanation updates (IDs preserved); 90 Vocabulary inserts. Replays: fix script `planned=0, already_fixed=5`; both import payloads `would_import=0, duplicates=1980/90` (idempotent, zero additional changes).
After (live): **37,064 questions / 159,009 options**; SSC English **2,070 in 69 sections**; attempts **71**, answers 272, users 4, rotations 4, history 117 — all preserved. Maths 9,003 and Banking 24,162 unchanged. (Two zero-answer browser-verification attempts created during smoke checks were deleted immediately, restoring the baseline exactly; no user answers/history were affected.)

## 10. API / browser availability

- Service-layer availability for all 69 sections: 20/30/40 with `can_satisfy_request=true` (critical audit). Counts/durations: frontend cards show 20·12 min / 30·18 min / 40·24 min at 36 s/question.
- Authenticated browser (restarted current backend): SSC → English opens **directly at the chapter list**; Introduction absent; no category screen; no PYQ anywhere in the English flow; Vocabulary shows all three sections ready (20/20, 30/30, 40/40); opening Vocabulary Section 1 created a 20-question test with **720 s** duration (timer from 12:00) — the verification attempt was then removed (0 answers) to restore baseline; Back returns to the chapter list; no console errors.
- Runtime storage: frontend contains no hardcoded question text/options/answers (verified by grep; `TestPage` renders API data only). `ActiveTestQuestion`/`TestOption` schemas expose only key+text pre-submission (no correct answer/explanation); correct answers/explanations appear only in post-submission review. Generation JSONs are import artifacts, not runtime sources.

## 11. Tests

- Focused: `test_ssc_english_sections.py` + `test_ssc_maths_sections.py` + `test_google_auth.py` + production/catalogue suites — **60 passed**.
- Full backend suite (post-enum code): **498 passed, 0 failed** (10m08s) — Google-auth passes both standalone and in-suite this run; no failures to classify. (Earlier runs’ two obsolete-expectation failures were already fixed and included in this pass.)
- Frontend `npm run build`: **passed**.

## 12. Limitations

- Difficulty bands are rubric-ranked within each unit (absolute features documented in §4); “Advanced” in single-step units (e.g. Descriptive) denotes the unit’s hardest multi-concept items, calibrated against the same rubric — not externally benchmarked against released CGL papers (no local PYQ papers were available/used as references, and none are claimed).
- Cloze/RC/Para passages remain template-generated with shared boilerplate (different facts/slots per item); items were verified by independent rule recomputation, not by individual human review of all 2,070.
- Descriptive remains MCQ-about-writing (engine limitation, unchanged).
- 57 broad-set auditor flags (Pronoun/SVA/Conjunction/Narration) rely on stem cues for uniqueness, as itemised in the critical audit; they are classified resolved, not unresolved, with the reasoning recorded there.

## Files changed (not committed)

Modified: `backend/app/models/question.py` (ADVANCED), `backend/app/database/ssc_catalog.py`, `backend/app/services/{beta_scope,catalog_service,question_import_service,test_service}.py`, `frontend/src/pages/SSCPage.tsx`, `backend/tests/{test_ssc_english_sections,test_production_controls,test_catalog}.py`, `backend/ENGLISH_CRITICAL_AUDIT.md`, `backend/ENGLISH_COMPLETION_REPORT.md`.
Added scripts: `eng_gen_vocab.py`, `eng_build_vocab.py`, `eng_import_vocab.py`, `eng_fix_descriptive.py`, `eng_fix_below.py`, `eng_assign_difficulty.py`, `eng_difficulty_audit.py`, `eng_banking_audit.py`, `eng_refresh_payloads.py`, `eng_snapshot_vocab.py`, plus edits to `eng_audit.py`/`eng_critical_audit.py`/`eng_completion_common.py` (pre-existing from earlier phases).
Added data: `backend/data/english_completion/generated_vocab.json`, `import_payload_vocab.json`, refreshed `import_payload_eng.json`, `snapshot_before_vocab_fix.json`; this report.
Local DB only: +90 Vocabulary rows, 5 Descriptive stem/explanation updates, 40 contextualized stems, 423 difficulty assignments, `difficulty_level` enum +ADVANCED, Introduction deactivated (earlier phase). No commit/push.
