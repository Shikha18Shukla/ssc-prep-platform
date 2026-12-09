# SSC GK / GS Interface and Catalogue Completion Report

Date: 2026-12-09. Local database only (`127.0.0.1:5432/ssc_prep`); process-level `DATABASE_URL` override; `.env` never edited; no commit/push.

## 1. Scope

Interface and catalogue only. **No questions were generated, imported, or assigned to sections in this task.** The existing 890 SSC GK/GS questions remain untouched in the database; all new sections are therefore honestly unavailable.

## 2. Seven subjects and chapter counts

| Subject (subcategory slug) | Chapters | Sections per chapter |
|---|---:|---:|
| Science (`science`) | 32 | 3 |
| Computer (`computer`) | 14 | 3 |
| Static GK (`static-gk`) | 20 | 3 |
| Geography (`geography`) | 11 | 3 |
| Economics (`economics`) | 19 | 3 |
| Polity (`polity`) | 23 | 3 |
| History (`history`) | 25 | 3 |
| **Total** | **144** | **432 section slots** |

Navigation: SSC → GK / GS → seven subjects → subject's chapter list → three fixed sections → test. The old intermediate category-selection screen is gone; no Introduction or PYQ chapter exists.

## 3. Complete chapter catalogue

### Science (32)

1. Cell
2. Digestive System
3. Circulatory System
4. Respiratory System
5. Brain & Nervous System
6. Excretory System
7. Nutrition
8. Disease
9. Glands
10. Skeleton System
11. Reproduction
12. Plant Kingdom
13. Animal Kingdom
14. Tissues
15. Matter & Atom
16. Metals & Non Metals
17. Acid Base & Salt
18. Carbon & Its Compound
19. Periodic Table
20. Chemical Reaction
21. Chemistry in Every Day Life
22. Motion & Force
23. Gravitation Work Energy
24. Optics & Human Eye
25. Sound
26. Electricity
27. Magnetic Effect & Heating
28. Force Pressure and Floatation
29. Genetics and Evolution
30. Ecology and Environment
31. Heat and Thermodynamics
32. Nuclear Physics and Space Science

### Computer (14)

1. Computer Basics
2. Generations
3. Types Of Computers
4. Computer Memory
5. Computer Threats and Security
6. MS Office and Word Processing
7. Input and Output Devices
8. Computer Terminology
9. Storage Devices
10. Operating Systems
11. Computer Networks and Internet
12. Database Management Systems
13. Programming Concepts and Languages
14. Computer Abbreviations

### Static GK (20)

1. Neighbouring Countries of India
2. Major Ramsar Sites
3. Major Awards
4. Classical Dance
5. Folk Dance
6. Biosphere Reserves of India
7. National Parks of India
8. International Organisations
9. Important Days
10. World Heritage Sites of India
11. Major Festivals and Fairs of India
12. Major Tribes
13. Census Reports
14. Forest Reports
15. Tiger Reserves
16. Books and Authors
17. Sports and Games
18. Currencies and Capitals
19. Indian Languages and Scripts
20. Important Airports and Ports

### Geography (11)

1. Himalayas
2. Plains of India
3. Plateau
4. Islands
5. Physical Geography
6. Mapping (World Geography)
7. Indian Rivers and Lakes
8. Climate and Monsoon
9. Agriculture in India
10. Minerals and Energy Resources
11. Continents and Oceans

### Economics (19)

1. Money
2. Banking
3. National Income
4. Economic Planning
5. Planning Commission NDC and NITI Aayog
6. Inflation and Deflation
7. Fiscal Policy and Deficit
8. FDI FPI and BOP
9. IMF WTO and World Bank
10. International Economic Organisations
11. National Economic Organisations
12. Market Structure
13. Monetary Policy
14. Poverty and Unemployment
15. Factors of Production
16. Law of Demand and Supply
17. Basic Concepts of Economics
18. Union Budget and Public Finance
19. Indian Economy Overview

### Polity (23)

1. Constitution
2. Preamble
3. Union and its Territories
4. Citizenship
5. Fundamental Rights
6. Directive Principles of State Policy
7. Fundamental Duties
8. President
9. Emergency Powers
10. Vice President and Prime Minister
11. Attorney and Advocate General
12. State
13. Lok Sabha and Rajya Sabha
14. State Legislature
15. Constitutional Bodies
16. Non Constitutional Bodies
17. Supreme Court and High Courts
18. Parts Schedules and Sources
19. Making of the Constitution
20. Historical Background
21. Constitutional Amendments
22. Elections and Election Commission
23. Panchayati Raj and Local Government

### History (25)

1. Stone Age
2. Indus Valley Civilization
3. Vedic Culture
4. Mahajanapadas
5. Jainism
6. Buddhism
7. Magadh Empire
8. Mauryan Empire
9. Post Mauryan Empire
10. Gupta Era
11. Post Gupta Era
12. Southern Empire
13. Arab and Turkish Invasions
14. Delhi Sultanate
15. Vijayanagara and Bahmani Empires
16. Mughal Empire
17. Maratha Empire
18. Post Mughal Empire
19. European Companies
20. Expansion of British Power
21. Governors-General and Viceroys
22. The Revolt of 1857
23. Indian Independence Movement
24. Post-Independence India
25. World History Major Events

## 4. Section configuration

| Section | Questions | Duration | Timing |
|---|---:|---:|---:|
| Section 1 | 20 | 12 minutes | 720 s |
| Section 2 | 30 | 18 minutes | 1080 s |
| Section 3 | 40 | 24 minutes | 1440 s |
| Total | 90 | 54 minutes | 36 s/question |

Section names are `ssc_gk_<subject-slug>_<chapter-slug>_part_1..3`. Backend `test_service.py` now recognises `ssc_gk_` sections, enforces chapter/subject binding, rejects PYQ selection mode, returns a single fixed allowed count only when enough eligible active questions exist, and applies 36 s/question. Verified PYQs may be mixed into the same normal sections when imported (no separate PYQ UI); PYQ year/exam/source fields remain supported. Question selection uses a without-replacement sample, so no duplicate question can appear in a test.

Empty sections show **"Not available yet · Questions being added"** and the Start Test button is disabled; no arbitrary question-count selector is rendered.

## 5. Database changes and preservation

- Snapshots: `backend/data/gk_gs_completion/snapshot_before_seed.json` / `snapshot_after_seed.json`.
- Idempotent seed: 30 empty chapters renamed to clear SSC-friendly names (slugs updated), 1 question-bearing legacy `Physics Revision` chapter renamed to `Force Pressure and Floatation` (chapter id and its 30 questions unchanged), 4 empty chapters deactivated (Introduction in Geography/Economics/History and redundant `National Movement`), 27 curated chapters created. Also removed the Introduction entries from the source catalogue so reseeds do not recreate them.
- Before/after totals identical: 38,555 questions, 164,973 options, 71 attempts, 272 answers, 4 users, 4 rotations, 117 history rows. GK/GS active questions 890 (unchanged); GK questions assigned to any `ssc_gk_%` section = **0** (no placeholder questions).
- Active GK chapters: 144 (32 Science, 14 Computer, 20 Static GK, 11 Geography, 19 Economics, 23 Polity, 25 History); active Introduction chapters = 0. Maths, English, Reasoning and Banking data untouched.

## 6. API and browser verification

- Service-level check of **all 432 section slots** (144 chapters × 3): every one reports 0 eligible questions, `allowed_question_counts == []`, `can_satisfy_request == False` — honest unavailability, no fake counts.
- Live browser (production build on `:4173`, fresh backend on `:8000`): SSC → GK / GS showed exactly seven subject cards with no category or PYQ entry. Each subject opened its own chapter list with the counts above and no Introduction. Science → Cell showed exactly three cards (20/12, 30/18, 40/24 min), each "Not available yet · Questions being added" with a disabled button; no question-count selector and no PYQ option. Back returned Chapter list → Subjects at every level.
- Reasoning and English were rechecked after the change: both still open their test-type screens with Chapter-wise and Miscellaneous options and no PYQ entry.
- Focused backend suite: `test_ssc_gk_sections.py` (new), reasoning/English/Maths section tests, catalog, auth, production controls → **68 passed**; catalog hard-coded chapter total updated from 197 to 220 to match the curated catalogue.
- Frontend `npm run build` (tsc + vite) succeeded.

## 7. Limitations / next steps

- The 890 pre-existing Science questions are deliberately left unassigned to sections; all GK sections are empty until future imports populate `section` with the matching `ssc_gk_..._part_n` value.
- Question banks are **not complete**; no questions were generated or validated in this task. Future imports must supply provenance, independently verified answers, duplicate checks, and the correct section value to become eligible automatically.
- No incomplete verification checks for this interface/catalogue task.
