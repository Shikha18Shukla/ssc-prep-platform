# Banking Reasoning Chapters 28-31 — Batch 6 Final Report

Batch validation status: **PASS**

## 1. Starting and final counts

| Exam | Chapter | Starting active | Final active | Retained | New added | Sections |
|---|---|---:|---:|---:|---:|---|
| banking-clerk | 28 order-and-ranking-mains | 40 | 100 | 40 | 60 | 15/25/25/35 |
| banking-po | 28 order-and-ranking-mains | 0 | 100 | 0 | 100 | 15/25/25/35 |
| banking-clerk | 29 alphabets-mains | 40 | 100 | 40 | 60 | 15/25/25/35 |
| banking-po | 29 alphabets-mains | 0 | 100 | 0 | 100 | 15/25/25/35 |
| banking-clerk | 30 blood-relations-mains | 40 | 100 | 40 | 60 | 15/25/25/35 |
| banking-po | 30 blood-relations-mains | 0 | 100 | 0 | 100 | 15/25/25/35 |
| banking-clerk | 31 analytical-reasoning-mains | 40 | 100 | 40 | 60 | 15/25/25/35 |
| banking-po | 31 analytical-reasoning-mains | 0 | 100 | 0 | 100 | 15/25/25/35 |

Final total: 800 active questions (400 Clerk + 400 PO).

## 2. Existing questions preserved

- 160 pre-existing active Clerk questions retained verbatim.
- Explanations/content changes to pre-existing questions: 0.
- Re-sectioned existing Clerk questions: 160.

## 3. New questions generated and imported

- Generated and inserted: 640.
- Generated dataset rows: 640.
- Clerk new: 240; PO new: 400.

## 4. Section-wise counts

Every chapter has 15 / 25 / 25 / 35 in both exams; see `section_distribution.md`.

## 5. Difficulty distribution

- Overall: `{'HARD': 619, 'MEDIUM': 181}`
- All four chapters are Mains-level; generated items contain no EASY label.

## 6. Source research and PDF inventory

- Research sources: 10 (access date 2026-11-30).
- PDF files: 4; pages: 56; page-attributed candidates: 40; all candidates NOT_USED.
- Chapters 28 and 31 used accessible pattern research; Chapters 29 and 30 used supplied PDFs as pattern evidence only.

## 7. PYQ vs original PYQ-style classification

- All generated questions are original PYQ-style practice. No official PYQ label, year, shift, source URL or answer key was invented.
- The optional official SBI PO Mains PDF extraction failed and was not used as a source.
- No PDF candidate was copied into a generated dataset.

## 8. Duplicate audit results

- Pre-import validation: PASS with 0 problems.
- Normal/Mains overlap pairs: 0.
- Post-import audit: PASS with 0 problems.
- Unresolved duplicates: 0.

## 9. Independent answer verification

- 640/640 generated items have independent keys matching the answer.
- Unique-solution flags: 640/640.

## 10. Pre-import and post-import validation

- Pre-import: PASS.
- Post-import DB verification: PASS.
- Final cross-chapter audit: PASS on 800 active questions.

## 11. Import and replay results

See `import_idempotency.md`; replay inserted zero additional questions.

## 12. Database preservation checks

- Reconciliation: PASS.
- Preservation: PASS (70 pre-existing attempts unchanged).
- Residual verification attempts: 0.
- Local PostgreSQL only; no Neon/production connection and no `backend/.env` edit.

## 13. API and frontend verification

- API sections: 32; availability failures: 0; invalid test checks: 0.
- Browser: PASS; chapters 8/8; console errors 0.
- Production build: PASS.

## 14. Backend test results and frontend build

- Backend: not available
- Backend failure scope: no unrelated failure detected
- Frontend build: PASS

## 15. Git status and changed files

- Branch/HEAD before: see `git_branch_before.txt` / `git_head_before.txt`.
- Only tracked change: `frontend/src/pages/BankingPage.tsx` (unstaged).
- No staging, commit or push was performed for Batch 6.

```
﻿ M frontend/src/pages/BankingPage.tsx
?? HEAD_test_service.py
?? OLD_test_service.py
?? add67.py
?? add_clerk5_config.py
?? add_test6_ids.py
?? addtests.py
?? analyze_existing.py
?? backend/import_banking_clerk_test6.py
?? backend/restore_filters.py
?? backend/seed_clerk_current_affairs_sections.py
?? backend/tmp_db.py
?? backups/
?? balance3.py
?? balance_secs.py
?? balance_secs2.py
?? batch10.py
?? batch11.py
?? batch12.py
?? batch8.py
?? batch9.py
?? build_report.py
?? check67.py
?? check_abort.py
?? check_history.py
?? chk.py
?? clerk_check.py
?? corrupt_test.py
?? data/banking_clerk_current_affairs_section_ids.json
?? data/banking_clerk_current_affairs_test5_questions.json
?? data/banking_clerk_current_affairs_test6_questions.json
?? dedupe_clerk5.py
?? export_clerk_backup.py
?? export_ids.py
?? export_test5.py
?? fix_card_style.py
?? fix_clerk_configs.py
?? fix_clerk_render.py
?? fix_encoding.py
?? fixcounts.py
?? fixcounts2.py
?? fixcounts3.py
?? fixcounts4.py
?? fixcounts5.py
?? fixcounts6.py
?? fixcounts_final.py
?? fixjsx.py
?? fixpo.py
?? fixpoconfig.py
?? gen_clerk5.py
?? inspect_a.py
?? inspect_attempts.py
?? inspect_ids.py
?? inspect_schema.py
?? inspect_sections.py
?? make_ledger.py
?? pagecount.py
?? reconcile.py
?? rename_importer.py
?? reports/clerk_test6_evidence_ledger.md
?? reports_review_data.json
?? restore_corrupt.py
?? restore_rotation.py
?? review_automated.py
?? review_count.py
?? review_datasets.py
?? review_dups.py
?? review_early.py
?? review_early2.py
?? review_json.py
?? review_times.py
?? show_block.py
?? split_test4.py
?? tmp_bp.py
?? tmp_bp2.py
?? tmp_check.py
?? tmp_empty.py
?? tmp_ids.py
?? tmp_ids2.py
?? tmp_ids3.py
?? tmp_keys.py
?? tmp_maths_chapters.py
?? tmp_maths_chapters2.py
?? tmp_maths_chapters3.py
?? tmp_maths_subjects.py
?? tmp_po.py
?? tmp_po2.py
?? tmp_po3.py
?? tmp_q.py
?? tmp_schema2.py
?? tmp_sec.py
?? tmp_subj_totals.py
?? tmp_tables.py
?? tmp_users.py
?? tmp_valid.py
?? used_pages.py
?? validate17.py
?? verify_clerk.py
?? verify_datasets.py
?? verify_secs.py
?? verify_temp_after.py
?? verify_temp_before.py

```

## 16. Limitations and unresolved issues

- The research sources are third-party platform/pattern discussions, not official item-level PYQs.
- PDF questions were not used; generated questions are pattern-inspired originals only.
- Ephemeral auth/session tables may grow from browser verification login; user attempts were preserved.
- No unresolved duplicate or answer-verification problems remain.

## Exact artifact locations

- Workspace: `C:\Users\shikh\AppData\Local\Temp\opencode\reasoning_batch6`
- Datasets: `generated_ch28.json`, `generated_ch29.json`, `generated_ch30.json`, `generated_ch31.json`, `final_dataset.json`
- Generators: `generate_ch28.py`, `generate_ch29.py`, `generate_ch30.py`, `generate_ch31.py`
- Self-checks: `selfcheck_ch28.json`, `selfcheck_ch29.json`, `selfcheck_ch30.json`, `selfcheck_ch31.json`
- Validators/importers: `validate_dataset.py`, `import_reasoning_batch.py`, `verify_db.py`, `final_cross_chapter_audit.py`, `reconciliation.py`
- Snapshots: `before_snapshot.json`, `after_snapshot.json`, `before_nonquestion_snapshot.json`, `after_nonquestion_snapshot.json`
- Evidence: `pdf_inventory_batch6.json`, `pdf_questions_batch6.json`, `pyq_sources_28_31.json`, `research_28_31.md`, `api_verification.json`, `frontend_browser_verification.json`, `backend_tests.log`, `frontend_build_pregit.log`
- Reports: `reports/FINAL_REPORT.md` and companion files in `reports/`
