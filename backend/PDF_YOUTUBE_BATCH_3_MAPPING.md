# Batch 3 — PDF + YouTube Source Mapping (before generation)

## Database baseline (verified live, SSC Maths → Arithmetic Maths, active non-PYQ)

| Public chapter | Stored slug(s) | EASY | MEDIUM | HARD | Total |
|---|---|---:|---:|---:|---:|
| Age | age | 30 | 30 | 30 | 90 |
| Mixture & Alligation | mixture + alligation | 30+30 | 30+30 | 30+30 | 180 |
| Time & Work | time-and-work | 30 | 30 | 30 | 90 |
| Pipe & Cistern | pipe-and-cistern | 30 | 30 | 30 | 90 |
| Speed, Time & Distance | speed-time-and-distance | 30 | 30 | 30 | 90 |

Mixture & Alligation is one student-facing chapter (`mixture_and_alligation`) backed by two stored
chapters (`mixture`, `alligation`) in `app/services/ssc_maths_practice.py`; section/mixed-test
availability pools both slugs. Deficits to reach 100 per difficulty per public chapter:

- Age: +70 / +70 / +70 = **210**
- Mixture: +20 / +20 / +20 = 60; Alligation: +20 / +20 / +20 = 60 → pooled **120**
- Time & Work: **210**; Pipe & Cistern: **210**; Speed, Time & Distance: **210**
- **Total to add: 960** (all `is_pyq=False`, original questions built from source patterns)

Before snapshot: `before_pdf_youtube_batch3.json` (session temp `ssc_sections` folder).
Existing stored taxonomy to respect: `mixture` = volumes/ratios/replacement/concentration;
`alligation` = price blending, mean price and uniform-weight averages. Speed questions will avoid
Train and Boat & Stream content (separate chapters); Time & Work will avoid pipe content (Pipe
chapter); Race content stays out of Speed.

## PDFs supplied (14, inventoried in `C:\Users\shikh\Downloads`, text extracted)

| File | Pages | Maps to |
|---|---:|---|
| AGE Best Qns SOL. PDF ( ASKED BY SSC IN 2024).pdf | 16 | Age |
| Mixture & Alligations SSC LEARNING POINT BY SINGH SIR.pdf | 4 | Mixture & Alligation |
| Mixture_&_Alligation_BEST_QNS_2025_PRINTABLE_PDF_BY_SINGH_SIR.pdf | 9 | Mixture & Alligation |
| Mixture & Alligation BEST QNS 2025 SOL. PDF BY SINGH SIR.pdf | 34 | Mixture & Alligation (solutions) |
| Mixture_&_Alligation_SSC_CGL_2023_T_1_Type_wise_RBE_compressed.pdf | 3 | Mixture & Alligation |
| TIME AND WORK  SSC LEARNING POINT BY SINGH SIR.pdf | 82 | Time & Work |
| TIME & WORK BEST QNS 2025 PRINTABLE PDF BY SINGH SIR.pdf | 5 | Time & Work |
| Time & Work BEST QNS 2025 SOL. PDF BY SINGH SIR.pdf | 18 | Time & Work (solutions) |
| TIME_AND_WORK_CGL_2023_TIER_1_selected_questions_RBE_compressed.pdf | 10 | Time & Work |
| Pipe & Cistern SSC LEARNING POINT BY SINGH SIR.pdf | 2 | Pipe & Cistern |
| TIME SPEED & DISTANCE SSC LEARNING POINT BY SINGH SIR.pdf | 28 | Speed, Time & Distance |
| Time_Speed_&_Distance_SSC_CGL_2023_T_1_Type_wise_RBE_compressed.pdf | 8 | Speed, Time & Distance |
| Time, Speed & Distance (E) SSC CPO 2024_RBE.pdf | 4 | Speed, Time & Distance |
| Time, Speed & Distance (H) SSC CPO 2024_RBE.pdf | 4 | Speed, Time & Distance (Hindi) |

Notes: files are Singh Sir / RBE type-wise collections and solution companions of actual SSC
questions. They are used as pattern evidence (methods: ratio-and-time age equations, alligation
cross, replacement formula, LCM/efficiency work rates, signed pipe rates, relative speed and
average-speed constructions). No question text is copied verbatim; every Batch 3 question is
rebuilt with a recomputed answer and passed exact / numeric-skeleton / semantic duplicate checks.
`TIME AND WORK ... LEARNING POINT` (82 pp.) is mostly image pages — extracted text is sparse
(≈11.8k chars); its printable/solution companions carry the usable text. No PYQ provenance is
claimed for generated questions (`is_pyq=False`).

## YouTube sources inspected

| Source | Title | Channel | Duration | Maps to |
|---|---|---|---:|---|
| video `9h4UKJs7Me8` | SSC CGL 2024 Maths practice \| Time, Speed & Distance SSC CGL 2023 Tier 1 All 87 Questions | RBE Revolution By Education | 4314 s (71m54s) | Speed, Time & Distance |
| video `ln_8M7oMbXI` | Age All Best Questions Till 2023 Asked by TCS \|\| Solved By Singh Sir | SSC LEARNING POINT BY SINGH SIR | 492 s (8m12s) | Age |
| playlist `PLW8ml9R4TLmOs2ST111yFd-f28TcgRb4d` | Pipe & Cistern Pinnacle Maths Book Solution | (Pinnacle series) | — | Pipe & Cistern |
| playlist `PLW8ml9R4TLmNA2UKuj2w1rTm-7kI4bpYL` | Time, Speed & Distance Pinnacle Maths Book Solution | (Pinnacle series) | — | Speed, Time & Distance |

Accessible playlist entries seen in the page data (titles verified by opening each watch page):

- Pipe & Cistern: `yoUZSp8Wk1E` "Pinnacle Maths Book Solution || Pipe & Cistern || नल और टंकी || PREVIOUS YEAR QUESTIONS" (1752 s);
  `8VAkHTPTvjo` "… PREVIOUS YEAR QUESTIONS (Part-2)" (2783 s).
- Time, Speed & Distance: `Y6kOAic17Gg` "… Time Speed & Distance || PREVIOUS YEAR QUESTIONS (Part - 1)" (3828 s);
  `ptgMV-tuo7A` "… (Part - 2)" (4846 s); `e1tyMXxL7yQ` "… (Part - 3)" (5541 s).

The full enumerated playlist contents load through YouTube continuation requests and were not
fully enumerable from this environment; only the entries above are claimed as inspected. Neither
playlist covers Age, Mixture or Time & Work, and the two individual videos each cover exactly one
target chapter (Speed; Age respectively) — coverage was not assumed beyond that.

Transcripts: both individual videos expose caption tracks in their page data (video `9h4UKJs7Me8`:
en-GB manual, en-US ASR, hi manual, hi ASR; video `ln_8M7oMbXI`: hi ASR). The signed caption
payloads returned empty responses from this environment, so no transcript text or timestamped
quotations are claimed; concepts/shortcuts are taken from the video titles, the companion PDFs
(the RBE Time & Speed PDF cites video `9h4UKJs7Me8` as its solution link, pp.1) and the standard
methods those sources teach. No large copyrighted transcript material is reproduced anywhere.

## Generation plan

Original pattern-based questions per chapter family (all answers recomputed in code with exact
`Fraction` arithmetic, clean-value filtering, four distinct options, answer-bearing explanation):

- **Age** — present/past/future ages, ratio-of-ages with time shift, sums/differences, parent-child
  multiples across time, three-person and family age systems.
- **Mixture** — component amounts from ratios, adding/removing one component, mixing vessels,
  single and repeated replacement, concentration after dilution.
- **Alligation** — cheaper/dearer price cross, mean price from quantities, quantity from mean
  price, three-ingredient weighted mean, profit-based mixture pricing.
- **Time & Work** — combined rates, efficiency ratios, men/women/child units, alternate-day work,
  workers joining/leaving, wage shares by work done.
- **Pipe & Cistern** — inlet/outlet signed rates, leaks, pipes opened/closed in stages,
  alternate-hour operation, capacities in litres.
- **Speed, Time & Distance** — direct distance–speed–time and unit conversion, average speed over
  stages, relative speed/meeting/chasing (road users only), late–early journey problems,
  stoppages and speed-change journey problems. No trains, boats or races.
