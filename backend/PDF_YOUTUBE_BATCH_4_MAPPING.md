# Batch 4 — YouTube + PDF Source Mapping (before generation)

## Database baseline (verified live, SSC Maths → Arithmetic Maths, active non-PYQ)

| Chapter (slug) | EASY | MEDIUM | HARD | Total | To add |
|---|---:|---:|---:|---:|---:|
| Train (`train`) | 30 | 30 | 30 | 90 | 70/difficulty = 210 |
| Boat & Stream (`boat-and-stream`) | 30 | 30 | 30 | 90 | 70/difficulty = 210 |
| Data Interpretation (`data-interpretation`) | 30 | 30 | 30 | 90 | 70/difficulty = 210 |
| Race (`race`) | 30 | 30 | **31** | 91 | 70 / 70 / 69 = 209 |
| **Total to add** | | | | | **839** |

Race HARD already holds 31 verified questions (surplus preserved; only 69 added). No other
difficulty exceeds 30. Before snapshot: `before_pdf_youtube_batch4.json` (session temp
`ssc_sections`). Existing-question registry refreshed to 4,264 Arithmetic texts.

## YouTube inventory (9 supplied videos, all opened and titled)

| Video | Title | Channel | Duration | Chapter |
|---|---|---|---:|---|
| `LCgL-bqbXy4` | Time, speed and distance practice with SSC CHSL 2024 T-1 Questions \| Race, train, boat & stream | RBE Revolution By Education | 2092 s | Train + Boat + Race |
| `a52iyBC6PtU` | GQ Series Part-24 \| Time Speed & Distance \| Train Accident वाला सवाल \| SSC CGL Maths | SSC LEARNING POINT BY SINGH SIR | 133 s | Train |
| `2mUMjh8nCvM` | SSC CHSL/MTS/GD 2026 \| CHSL, MTS & GD Maths Classes \| Train MCQs \| Maths By Hariom Sir | Adda247 SSC Exams | 2078 s | Train |
| `h_Rb9WSznU4` | SSC CHSL/MTS/GD 2026 \| CHSL, MTS & GD Maths Classes \| Boat & Stream MCQs \| Maths By Hariom Sir | Adda247 SSC Exams | 1037 s | Boat & Stream |
| `aL5M73f0KFA` | BOAT AND STREAM Pinnacle Railway Maths 6200 Book Solution By Singh Sir | SSC LEARNING POINT BY SINGH SIR | 1365 s | Boat & Stream |
| `GkIigVOKAhg` | Boat & Stream (नाव और धारा) all Questions of SSC CGL 2023 Tier-1 \| SSC Exams 2024 practice | RBE Revolution By Education | 2159 s | Boat & Stream |
| `sEDtpqZZm5g` | Data Interpretation Best Questions CGL Pre 2024 \|\| CGL PRE 2024 ALL SETS SOLUTION | SSC LEARNING POINT BY SINGH SIR | 3643 s | Data Interpretation |
| `inNT_p4Rj6w` | DATA INTERPRETATION \| SSC CGL 2018 MAINS (TIER 2) #5, ALL QUESTIONS (11,12 and 13 september) | RBE Revolution By Education | 1860 s | Data Interpretation |
| `jAXPAeTJBcI` | SSC CGL 2023 Tier-1 Race Linear and circular all questions with concept \| Exam based Approach | RBE Revolution By Education | 4382 s | **Race** (see note) |

Note on `jAXPAeTJBcI`: it was listed under the Data Interpretation heading in the brief, but its
verified title is a **Race** (linear + circular) video, and the supplied RBE Race PDF cites
`https://youtu.be/jAXPAeTJBcI` as its solution link. It is therefore mapped to Race, not DI.

Captions: every video exposes caption tracks in its page data (mostly hi ASR; `GkIigVOKAhg` has an
en-GB manual track; `a52iyBC6PtU` has bn/en-US/hi ASR; `inNT_p4Rj6w` en ASR). As in Batch 3, the
signed caption payloads return empty from this environment, so no transcript quotations or
timestamped claims are made; concepts/patterns are taken from titles, durations, chapter
coverage and the companion PDFs. The two `/live/` links are now ordinary VODs.

## PDFs supplied (6, inventoried in `C:\Users\shikh\Downloads`)

| File | Pages | Maps to |
|---|---:|---|
| Boat & Stream SSC CGL 2023 T-1 Type-wise_RBE_compressed.pdf | 4 | Boat & Stream (13 CGL 2023 T-1 questions; cites video `GkIigVOKAhg`) |
| Complete_Race_linear_+_circular_by_Shubham_sir_RBE_compressed.pdf | 11 | Race (55 type-wise questions) |
| Race SSC CGL 2023 T-1 Type-wise_RBE_compressed.pdf | 6 | Race (22 CGL 2023 questions; cites video `jAXPAeTJBcI`) |
| RACE SSC LEARNING POINT BY SINGH SIR.pdf | 4 | Race (23 best TCS questions, bilingual) |
| RACE BEST Qns  asked by tcs solution by singh sir.pdf | 25 | Race (solution companion) |
| Data_Interpretation_Type_wise_2010_2020_By_Shubham_Jain_RBE.pdf | 192 | Data Interpretation (type-wise 2010–2020; mostly image pages, ≈17.7k extractable chars over 192 pp.) |

There is **no Train PDF**; Train patterns come from the Train videos above plus verified SSC
syllabus methods (pole/platform crossing, relative speed of two trains). PDF items are actual
SSC questions in RBE/Singh type-wise collections: used as pattern evidence only, never copied
verbatim, and no PYQ provenance is transferred (`is_pyq=False` for every generated question).
Race PDF patterns used: beats-by-distance/time chains, head starts and dead heats, circular
meeting/LCM/distinct-points problems. Boat PDF patterns: effective speeds, up/down time ratios,
two-condition effective-speed systems, round trips.

## Generation plan (all answers recomputed in code, exact Fraction arithmetic)

- **Train** — pole/platform/bridge crossing, length & speed from crossing times (incl. the
  two-condition pole+platform solve), two trains opposite/same direction, man-crossing relative
  speed in both directions, unit conversions in context, multi-stage crossings.
- **Boat & Stream** — still/stream from effective speeds and from equal-distance times,
  boat:stream ratios from time ratios, round trips, time-difference distance problems,
  percentage-of-still-speed conditions, two-statement effective-speed systems.
- **Data Interpretation** — self-contained embedded datasets in the existing text format
  (no schema change): year/month tables for two entities, single-series bar values, line-graph
  points, pie-chart percentage distributions with totals, income–expenditure tables, missing-cell
  tables and short caselets. Easy = direct reads/totals/averages; Medium = percentage change,
  shares, ratios of totals, profit %; Hard = multi-step comparisons, missing pie share,
  subset-vs-total percentages, growth comparisons. Datasets, domains (production, sales,
  enrolment, deposits, crops, patients, transport…) and phrasings are varied per question so
  no two accepted questions share a dataset template with only relabelled values.
- **Race** — linear margins (distance/time), head starts/dead heats, three-runner chains,
  circular meetings in both directions, starting-point LCM meetings, distinct crossing points,
  last-meeting and pass-count problems, pace/speed conversions. Train-crossing and boat
  content kept out; ordinary relative-speed wording kept chapter-distinct.

Provenance classification for the report: all 839 will be **original pattern-based questions**
(PDF/video-informed methods, recomputed answers); **0 verbatim copies, 0 PYQ-classified**.
