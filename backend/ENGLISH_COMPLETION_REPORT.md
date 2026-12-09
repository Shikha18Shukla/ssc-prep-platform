# SSC English Completion Report

Date: 2026-12-08 · Branch: `main` (not committed/pushed per instructions) · Local DB only (`127.0.0.1:5432/ssc_prep` via process-level override; `backend/.env` untouched)

## 1. Units added / preserved

SSC English subject (`ec77c1b9-6470-4b18-bcfe-8f1bb0d34631`) now has 24 chapters in this exact order:

1. Introduction (CH-01, **hidden from the visible catalogue** — see Addendum 2026-12-08 below; row preserved inactive, 0 questions/attempts)
2. Descriptive (CH-02, new)
3. Parts of Speech (CH-03)
4. Basics of Grammar (CH-04; existing `Basics` chapter renamed, ID preserved)
5. Noun (CH-05)
6. Pronoun (CH-06)
7. Adjective (CH-07)
8. Article (CH-08)
9. Verb Basics (CH-09)
10. Verb Advance (CH-10, new chapter row)
11. Subject and Verb Agreement (CH-11)
12. Tense (CH-12)
13. Voice (CH-13)
14. Adverb (CH-14)
15. Conjunction (CH-15)
16. Narration (CH-16)
17. Question Tag (CH-17)
18. Preposition (CH-18)
19. Para Jumble (CH-19)
20. Cloze Test (CH-20)
21. Reading Comprehension (CH-21)
22. Spotting Errors (CH-22; existing `Mixed Errors` chapter renamed, ID preserved)
23. Sentence Improvement (CH-23)
24. Vocabulary (pre-existing extra chapter, preserved last, no new questions)

Only two chapter rows were inserted (`descriptive`, `verb-advance`); two were renamed in place; all IDs/order otherwise preserved. No chapters deleted; no duplicate chapters created.

## 2. Question counts per unit (existing → new)

Before: SSC English had **0 questions** in every chapter. After import: **90 per unit** for CH-02…CH-23 (22 × 90 = **1,980 new questions**, all `is_pyq=False`, original). Introduction and Vocabulary remain 0 (preserved as-is).

DB totals: 34,994 → **36,974 questions** (+1,980); options 150,729 → 158,649 (+7,920 = 1,980 × 4). SSC Maths unchanged (9,003). Banking and all other subjects untouched.

## 3. Counts per section

Each unit has three stored sections (`ssc_english_<slug>_part_1/2/3`) with exactly **20 / 30 / 40** questions (verified in DB, 66 sections). Section 1 = EASY, Section 2 = MEDIUM, Section 3 = HARD stored difficulties; the UI labels them only “Section 1/2/3” (no difficulty labels invented). No PYQ section was added.

## 4. Timing reconciliation

Established SSC standard **36 s/question** used consistently end-to-end:

- Test service: `ssc_english_*` sections fixed-count (20/30/40) at `SSC_SECONDS_PER_QUESTION` (36) → durations **720 s / 1080 s / 1440 s** (12/18/24 min).
- Frontend `SSCPage.tsx`: English section cards show the same 20/30/40 counts and 12/18/24 minutes at 36 s/question.
- Verified by unit tests (`test_ssc_english_sections.py`) and live availability checks (browser showed “20 of 20 ready”, etc.).

## 5. Lecture/DPP handling

No lecture/DPP model exists in `backend/app` (no such tables/fields found). **Nothing was fabricated or populated**: chapters carry no lecture/DPP data, and no chapter was marked completed because questions were generated. CH-23 (and all units) have no lecture/DPP values, matching “populate only explicitly supplied values”.

## 6. Dedup / audit results

- **Independent audit** (`scripts/eng_audit.py`): recomputes every answer from `_params` using auditor-owned lexicons/rules (verb-form tables, POS/settings lexicons, article phonetics, tense/passive composition, narration shift maps, tag composition, collocation/preposition rules, para-order slot reconstruction, cloze blank checks, RC fact↔passage checks, spot-error token reconstruction, improvement replacement checks) across **58 item kinds**. Final result: **1,980 rows, 0 failures** (structural checks included: 4 distinct options, explanation contains answer, difficulty/section/part consistency, `is_pyq=False`).
- One generator defect found and fixed during audit: a punctuation item template produced “is a engineer” → corrected to “an engineer” before import.
- **Exact dedup** vs the full pre-existing bank registry (34,994 texts): **0 collisions**. Within the new set all 1,980 texts are unique.
- **Near-duplicates**: token-set Jaccard within units — initially 41 pairs ≥0.99 (identical Para Jumble paragraphs under different label scrambles). Fixed in the generator (name/month/activity variation); re-check: **0 pairs ≥0.99**, 3 cloze pairs ≥0.95 (shared passage boilerplate with different slots), remaining ≥0.90 pairs are short drill variants/passage templates with different names, places, verbs or facts, analogous to numeric variants in the Maths banks.
- Import-service dedup on replay: second dry-run reported `duplicates: 1980, would_import: 0` (idempotent).

## 7. DB reconciliation

- Before snapshot (fresh, pre-import): 34,994 questions / 150,729 options / 71 attempts / 272 answers / SSC English 0 questions / 0 sections.
- Dry-run import: `total=1980, would_import=1980, duplicates=0, aborted=False, errors=0`.
- Apply: `imported=1980` in one transaction through `question_import_service`.
- After: 36,974 / 158,649; attempts **71** (see §9 note), answers 272, users unchanged, SSC Maths 9,003 unchanged, all 66 English sections at 20/30/40.
- No schema changes, no migrations; `section` column already existed on `questions`.

## 8. API / backend / frontend / browser tests

- Focused pytest: `tests/test_ssc_english_sections.py` + `tests/test_ssc_maths_sections.py` — **11 passed** (fixed counts, 720/1080/1440 s durations, wrong-chapter 422, shortfall 409).
- Full backend suite: **494 passed, 3 failed** (19m02s). Two failures were expectations made obsolete by the intentional English changes (production beta-scope now includes English; seed catalogue 196→197 chapters) — both tests updated (`test_production_controls.py`, `test_catalog.py`) and re-verified passing together with the Google-auth file (18 passed). The third is the known order-dependent Google-auth flake (`test_id_token_verification_rejects_bad_nonce_email_issuer_and_audience`), which passes standalone.
- Frontend `npm run build`: **passed** (`tsc -b && vite build`).
- Browser smoke (in-app browser, authenticated local session): home loaded with **no console errors**; `/ssc` redirects unauthenticated users to login; English flow Exam → English → Chapter-wise → All categories → Noun reached the section step showing Section 1/2/3 with 20/30/40 ready and 12/18/24 minutes; **Back** returned to the chapter list; no test was started from the section cards.
- Beta scope: `english` added to SSC beta allowlists (`beta_scope.py`, `catalog_service.py`) so English remains visible when `BETA_CATALOG_SCOPE=true` in production (it is false locally).

## 9. Limitations

- **Descriptive (CH-02)**: the test engine is MCQ-only (`valid_questions` requires A–D with exactly one correct option). CH-02 items are therefore objective MCQs *about* descriptive writing (letter format, salutation/subscription, précis length, connectors, unity/coherence) — not free-writing tasks. True descriptive writing would require new engine support (subjective answer capture + evaluation), which was out of scope; this is documented here rather than misrepresented.
- Questions are programmatically generated from parametric templates with auditor-recomputed keys and spot-checked samples; they were **not individually human-reviewed**. Cloze/RC passages share template boilerplate (different names/places/facts per item); a small number of preposition items rely on idiomatic collocation reading (intended answer + options make exactly one option defensible).
- Introduction (CH-01) and Vocabulary were preserved with 0 questions (no bank was supplied for them in this task).
- Browser smoke note: a stale-tab click sequence during smoke testing created one in-progress generic attempt (0 answers) under the signed-in local account; it was deleted immediately, restoring the attempts baseline of 71 exactly. No user history/answers were affected.
- Pre-existing known flake (unrelated): full-suite ordering failure in `tests/test_google_auth.py::test_id_token_verification_rejects_bad_nonce_email_issuer_and_audience` seen in earlier Maths batches (passes standalone); see §8 update when the suite finishes.

## 10. Exact files changed

Modified (tracked):
- `backend/app/database/ssc_catalog.py` — English catalogue order/names aligned to CH-01…CH-23 (+ preserved Vocabulary).
- `backend/app/services/beta_scope.py` — SSC beta subjects + `english`.
- `backend/app/services/catalog_service.py` — SSC beta subject list + `english`.
- `backend/app/services/question_import_service.py` — optional `section` field support (JSON/CSV, ≤100 chars, persisted).
- `backend/app/services/test_service.py` — `ssc_english_` three-section prefix; fixed 20/30/40 counts; chapter-bound validation; 36 s/question timing.
- `frontend/src/pages/SSCPage.tsx` — English Section 1/2/3 step (availability-checked cards, fixed counts/minutes, back to chapter list).
- `backend/tests/test_production_controls.py`, `backend/tests/test_catalog.py` — expectations updated for the intentional English beta-scope inclusion and +1 seed-catalogue chapter (197).

Added (untracked, ready to commit with the above):
- `backend/scripts/eng_completion_common.py`, `eng_gen_grammar1.py` (CH-02–06), `eng_gen_grammar2.py` (CH-07–14), `eng_gen_grammar3.py` (CH-15–18), `eng_gen_grammar4.py` (CH-19–23), `eng_build.py`, `eng_audit.py`, `eng_dedup.py`, `eng_import.py`
- `backend/tests/test_ssc_english_sections.py`
- `backend/data/english_completion/generated_eng.json`, `backend/data/english_completion/import_payload_eng.json`
- `backend/ENGLISH_COMPLETION_REPORT.md` (this file)

Not committed/pushed, per instructions. No `git add .` was used at any point.

> **Final state update:** Vocabulary (90) was subsequently generated/imported and the five ambiguous Descriptive items fixed; difficulty metadata now follows 20 Easy / 35 Medium / 25 Hard / 10 Advanced per unit (enum extended). Final live totals: 2,070 SSC English questions across 23 units (69 sections), all independently verified. See `ENGLISH_VOCABULARY_COMPLETION_REPORT.md` and the final addendum in `ENGLISH_CRITICAL_AUDIT.md`. Earlier counts in this document describe the pre-Vocabulary state.

---

## Addendum (2026-12-08): Navigation and catalogue corrections

Applied after the initial completion pass, per follow-up instructions. Nothing committed/pushed.

1. **Category-selection screen removed for English.** Clicking English in `SSCPage.tsx` now sets `CHAPTER_WISE` automatically and jumps straight to the chapter list (progress: Exam → Subject → Chapter → Sections). The “Choose a category / All categories / No categories are configured…” screen is never rendered for English (guarded `!isEnglish` on the shared category step, which other subjects still use). Back from Sections returns to the chapter list; Back from the chapter list returns to Subjects.
2. **Introduction unit hidden.** Reference check first: SSC English `introduction` chapter had **0 questions, 0 attempts, 0 rotations, 0 history**. It was deactivated only (`is_active=false`, scoped by `subject_id` = SSC English + slug), not deleted; other subjects’ Introduction chapters (GK-GS) untouched. `"Introduction"` was also removed from the English list in `ssc_catalog.py` so reseeds do not recreate/reactivate it. Frontend additionally filters `slug === "introduction"` out of the English chapter list as a defence in depth. The 22 supplied units (CH-02…CH-23) all remain; pre-existing `Vocabulary` extra chapter remains visible last, as before.
3. **No PYQ navigation for English.** English never reaches the generic question-count/summary steps (guarded `!isEnglish`), so no “Previous Year Questions” tab/section appears anywhere in the English flow — only Section 1 (20), Section 2 (30), Section 3 (40). PYQ behaviour for Reasoning and other subjects is unchanged (the PYQ toggle/source screens still render for them), and no PYQ records were altered.
4. **Verification (authenticated browser, local session):** SSC → English landed immediately on “Choose a chapter” with Introduction absent and no category/PYQ text; representative chapters **Noun**, **Tense**, **Para Jumble** each showed exactly three sections with 20/12 min, 30/18 min, 40/24 min ready counts; Back returned to the chapter list each time; console errors: none; navigation checks created **no test attempts** (attempts remained 71, answers 272).
5. **Tests:** focused suite `test_ssc_english_sections.py` + `test_ssc_maths_sections.py` — **12 passed**, including a new test that an inactive English chapter is excluded from `list_active_chapters_for_selection`. Frontend `npm run build` passed. Full backend suite: 494 passed / 3 failed (see §8 — two obsolete expectations since updated and re-verified, one known Google-auth ordering flake).
6. **Files changed in this addendum:** `frontend/src/pages/SSCPage.tsx`, `backend/app/database/ssc_catalog.py`, `backend/tests/test_ssc_english_sections.py`, plus local DB only (Introduction `is_active=false` for SSC English).

---

## Addendum (2026-12-09): SSC English test-type selection

Supersedes the "jumps straight to the chapter list" wording in the earlier addendum. Only `frontend/src/pages/SSCPage.tsx` changed; no question bank, schema, or other subject was modified. Nothing committed/pushed.

### Change
- Clicking **SSC → English** now opens **Choose a test type** with both functional options, matching the Reasoning experience:
  - **Chapter-wise Test** — "Practice questions from one selected chapter."
  - **Miscellaneous Test** — "Practice questions randomly drawn across this subject's chapters."
- Chapter-wise → existing 23-chapter list (all supplied units plus Vocabulary; Introduction still hidden), then the unchanged English section cards: Section 1 = 20 questions / 12 min, Section 2 = 30 / 18, Section 3 = 40 / 24 (36 s/question).
- Miscellaneous → normal question-count flow over eligible active English questions; the PYQ "Question set" toggle is hidden for English so no separate PYQ section appears. Back navigation: Sections → Chapter list → Test type → Subject; Miscellaneous Summary → Questions → Test type.
- Reasoning's test-type screen and its 10/20/30/40 section structure were left unchanged; Maths/Banking untouched.

### Actual browser verification (production build on :4173, live local backend)
1. SSC → English showed **Choose a test type** with both cards and the exact descriptions above — passed.
2. No PYQ card/tab anywhere in the English flow — passed.
3. Chapter-wise → chapter list: **23 chapters**, Vocabulary present, **Introduction absent**, no category or PYQ entry — passed.
4. Vocabulary opened three sections: `20 Questions · 12 minutes`, `30 · 18`, `40 · 24`, each "n of n questions ready"; the old arbitrary count selector was absent — passed.
5. Back from Vocabulary sections returned to the chapter list, then to the test-type screen — passed.
6. Miscellaneous → question-count screen: **2,070 eligible active questions**, counts 10/15/20/25 (this mode's pre-existing normal flow), **no PYQ fieldset**, no "Previous Year" text on count or summary — passed.
7. Miscellaneous 10-question test started from the browser: attempt `('MISCELLANEOUS', 'ssc', 'english')`, 10 distinct questions, 360 s duration, `is_pyq=False`, and **all 10 questions scoped to `ssc/english`** (no Reasoning/Maths/Banking rows). The temporary verification attempt and its test questions were deleted afterwards — passed.
8. Reasoning rechecked after the change: test-type screen intact; Coding Decoding still shows four sections 10/6, 20/12, 30/18, 40/24 — passed.

### Tests, build, preservation
- `npm run build` (tsc + vite) succeeded after the change.
- Focused regression `test_ssc_english_sections.py`, `test_ssc_reasoning_sections.py`, `test_ssc_maths_sections.py`, `test_catalog.py`, `test_auth.py` → **44 passed** (4 pre-existing collection warnings).
- Live local DB: 38,555 questions / 164,973 options; English 2,070 active, 69 sections, 0 active PYQ; reasoning 2,200 active / 88 sections; Maths 9,003; Banking 24,162 unchanged; attempts 71, answers 272, users 4, rotations 4, history 117 — identical to baseline.
- No incomplete checks for this task.

