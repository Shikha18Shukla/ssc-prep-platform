# PDF → Chapter Mapping Report — Arithmetic Maths Batch 2

**Date:** 2026-12-08
**Batch:** Batch 2 — Simple Interest, Compound Interest, Ratio & Proportion, Partnership, Average
**Report phase:** before generation

## 1. Inventory of supplied PDFs (Batch 2)

| # | Filename | Pages | Extracted chars | Text status | Mapped chapter(s) |
|---|----------|------:|----------------:|-------------|-------------------|
| 1 | Average Best Qns SOL. PDF ( ASKED BY SSC IN 2024) (1).pdf | 33 | 17,602 | Full text | Average |
| 2 | Average Best Qns SOL. PDF ( ASKED BY SSC IN 2024).pdf | 33 | 17,602 | Full text | Average (duplicate of #1) |
| 3 | AVERAGE Top 25 PYQ QNS 2025 PRINTABLE PDF BY SINGH SIR.pdf | 7 | 14,209 | Mostly full text | Average |
| 4 | AVERAGE Top 25 PYQ sol. pdf BY SINGH SIR.pdf | 29 | 15,181 | Mostly full text | Average |
| 5 | Compound & Simple Interest 2025 SOL. PDF (SINGH SIR).pdf | 35 | 17,376 | Mostly full text | Simple Interest / Compound Interest |
| 6 | COMPOUND INTEREST SSC LEARNING POINT BY SINGH SIR.pdf | 16 | 43,420 | Full text | Compound Interest |
| 7 | COMPOUND_INTEREST_Qns_till_2023_asked_by_tcs_solution_by_singh_sir.pdf | 89 | 10,945 | Full text | Compound Interest |
| 8 | Indian_Constitution_Temporal_RAG_105_Questions_and_Q033-Q042.pdf | 8 | 20,807 | Full text | Out of scope (Constitution RAG) |
| 9 | MATHS CHAPTER-WISE COMPILATION OF SSC EXAMS 2025.pdf | 501 | 1,589,411 | Full text | All Maths chapters (compilation) |
| 10 | MATHS CHAPTERWISE-CGL 2026-EN.pdf | 266 | 622,104 | Full text | All Maths chapters (CGL 2026) |
| 11 | PARTENERSHIP_Best_qns_Solution_ssc_learning_point_by_singh_siir (1).pdf | 113 | 15,631 | Full text | Partnership |
| 12 | PARTNERSHIP_Best_qns_Solution_ssc_learning_point_by_singh_siir.pdf | 113 | 15,631 | Full text | Partnership (duplicate of #11) |
| 13 | PARTNERSHIP.pdf | 2 | 202 | Low text | Partnership |
| 14 | partnership_latest_questions_of_SSC_Exams_type_wise_by_Shbuham_Jain.pdf | 16 | 3,831 | Mostly full text | Partnership |
| 15 | RATIO_&_PARTNERSHIP_Best_Qns_SOL_PDF_ASKED_BY_SCC_IN_2024.pdf | 25 | 13,077 | Full text | Ratio & Proportion / Partnership |
| 16 | Ratio_&_Partnership_Top_20_PYQ_2025_SOL_Pdf_BY_SINGH_SIR.pdf | 22 | 11,664 | Mostly full text | Ratio & Partnership |
| 17 | Ratio_&_Proportion_Qns_till_2023_asked_by_tcs_solution_by_singh.pdf | 71 | 8,331 | Full text | Ratio & Proportion |
| 18 | Ratio_&_Proportion_SSC_CGL_2023_T_1_Type_wise_RBE_compressed.pdf | 7 | 17,010 | Mostly full text | Ratio & Proportion |
| 19 | SI AND CI (Eng) SSC CGL 2023 T-1_RBE_compressed.pdf | 4 | 11,311 | Mostly full text | Simple Interest / Compound Interest |
| 20 | SI AND CI hindi SSC CGL 2023 T-1_RBE_compressed.pdf | 4 | 10,714 | Mostly full text | Simple Interest / Compound Interest |
| 21 | SIMPLE INTEREST SSC LEARNING POINT BY SINGH SIR.pdf | 13 | 37,829 | Full text | Simple Interest |
| 22 | SIMPLE_&_COMPOUND_INTEREST_BEST_QNS_2025_PRINTABLE_PDF_BY_SINGH.pdf | 7 | 16,791 | Mostly full text | Simple Interest / Compound Interest |
| 23 | SIMPLE_INTEREST_Qns_till_2023_asked_by_tcs_solution_by_singh_sir.pdf | 77 | 10,130 | Full text | Simple Interest |
| 24 | Syllabus.pdf | 4 | 7,926 | Mostly full text | Out of scope (syllabus) |

## 2. Chapter mapping summary

| Target chapter (Batch 2) | Mapped PDFs | Notes |
|---|---|---|
| Simple Interest | #5, #19, #20, #21, #22, #23 | SI & CI PDFs split across SI/CI; SI-specific sources: SIMPLE INTEREST SSC LEARNING POINT, SIMPLE_INTEREST_Qns_till_2023, SIMPLE_&_COMPOUND_INTEREST_BEST_QNS_2025, Compound & Simple Interest 2025 SOL |
| Compound Interest | #5, #6, #7, #19, #20, #22, #23 | CI-specific sources: COMPOUND INTEREST SSC LEARNING POINT, COMPOUND_INTEREST_Qns_till_2023, Compound & Simple Interest 2025 SOL |
| Ratio & Proportion | #15, #16, #17, #18 | RATIO_&_PARTNERSHIP (mixed), Ratio_&_Partnership_Top_20, Ratio_&_Proportion_Qns_till_2023, Ratio_&_Proportion_SSC_CGL_2023 |
| Partnership | #11, #12, #13, #14, #15, #16 | Partnership Best Qns, PARTNERSHIP.pdf, partnership_latest..., RATIO_&_PARTNERSHIP, Ratio_&_Partnership_Top_20 |
| Average | #1, #2, #3, #4 | Average Best Qns, AVERAGE Top 25 PYQ QNS, AVERAGE Top 25 PYQ sol |

Compilation PDFs (#9, #10) may contain questions for several of the five target chapters and will be
treated as supplementary source material during generation.

## 3. Exclusion notes

- `Indian_Constitution_Temporal_RAG_105_Questions_and_Q033-Q042.pdf` → not an Arithmetic chapter; excluded.
- `Syllabus.pdf` → syllabus document, not a question source; excluded from question generation.

## 4. Next steps (this batch)

1. Take a fresh before-import snapshot of the live local database.
2. Query existing unique counts for the five target chapters.
3. Compute missing questions per difficulty.
4. Generate Batch 2 batch (target 70 new/difficulty per chapter → final 100 each, following Batch 1 pattern).
5. Structural / semantic / answer validation, dry-run import, apply, reconcile.
6. Write `backend/PDF_COMPLETION_BATCH_2_REPORT.md`.
