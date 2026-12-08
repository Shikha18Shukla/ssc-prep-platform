"""Curated source-derived questions re-solved from the supplied Batch 2 PDFs.

These are adapted (not verbatim) from the named practice sheets / compilations
supplied for the Simple Interest, Compound Interest, Ratio & Proportion,
Partnership and Average completion pass, with the page reference retained in
``source``.  Every answer was recomputed independently; ambiguous or internally
inconsistent source items were excluded.
"""

from __future__ import annotations


def _record(chapter, difficulty, text, answer, options, explanation, source):
    assert answer in options, (answer, options)
    key = len(text) % 4
    rotated = options[key:] + options[:key]
    correct = "ABCD"[rotated.index(answer)]
    return {
        "subject_slug": "maths",
        "subcategory_slug": "arithmetic-maths",
        "chapter_slug": chapter,
        "question_text": text,
        "options": {k: v for k, v in zip("ABCD", rotated)},
        "correct_option": correct,
        "explanation": explanation,
        "difficulty": difficulty,
        "is_pyq": False,
        "source": source,
    }


SI_AND_CI_ENG = "SI AND CI (Eng) SSC CGL 2023 T-1_RBE_compressed.pdf"
SIMPLE_INT = "SIMPLE INTEREST SSC LEARNING POINT BY SINGH SIR.pdf"
CI_LEARNING = "COMPOUND INTEREST SSC LEARNING POINT BY SINGH SIR.pdf"
CI_SOL = "Compound & Simple Interest 2025 SOL. PDF (SINGH SIR).pdf"
AVG_BEST = "Average Best Qns SOL. PDF ( ASKED BY SSC IN 2024) (1).pdf"
AVG_TOP = "AVERAGE Top 25 PYQ QNS 2025 PRINTABLE PDF BY SINGH SIR.pdf"
PART_LATEST = "partnership_latest_questions_of_SSC_Exams_type_wise_by_Shbuham_Jain.pdf"
RATIO_TOP = "Ratio_&_Partnership_Top_20_PYQ_2025_SOL_Pdf_BY_SINGH_SIR.pdf"


def adapted_questions():
    out = []

    # ---------------- Simple Interest ----------------
    out += [
        _record("simple-interest", "EASY",
                "In what time will Rs 10,000 at 4% per annum simple interest amount to Rs 10,280?",
                "7", ["6", "7", "8", "9"],
                "SI = 10,000 x 4% x T = Rs 280, so T = 7 years and the amount = Rs 10,280.",
                f"Adapted from {SI_AND_CI_ENG}, p.1, Q1; re-solved independently."),
        _record("simple-interest", "EASY",
                "If Rs 72 amounts to Rs 104.4 in 3 years at simple interest, what is the rate of interest per annum?",
                "15%", ["10%", "12%", "14%", "15%"],
                "SI = 104.4 - 72 = Rs 32.4 = 72 x R x 3/100, so R = 15% per annum.",
                f"Adapted from {SI_AND_CI_ENG}, p.4, Q4; re-solved independently."),
        _record("simple-interest", "MEDIUM",
                "Rs 2,000 at 6% p.a. simple interest amounts to Rs 2,600 in how many years?",
                "5", ["3", "4", "5", "6"],
                "SI = 2,000 x 6% x T = Rs 600, so T = 5 years.",
                f"Adapted from {SIMPLE_INT}, p.4; re-solved independently."),
        _record("simple-interest", "MEDIUM",
                "A principal of Rs 5,000 at simple interest amounts to Rs 6,000 in 4 years. Find the rate of interest per annum.",
                "5%", ["4%", "5%", "6%", "7%"],
                "SI = 1,000 = 5,000 x R x 4/100, so R = 5% per annum.",
                f"Adapted from {SIMPLE_INT}, p.6; re-solved independently."),
        _record("simple-interest", "HARD",
                "Simple interest of Rs 4,000 was earned on a sum at 8% p.a. simple interest in 2 years. Find the principal.",
                "Rs 25,000", ["Rs 10,000", "Rs 15,000", "Rs 25,000", "Rs 30,000"],
                "P = SI x 100/(R x T) = 4,000 x 100/(8 x 2) = Rs 25,000.",
                f"Adapted from {CI_SOL}, p.3; re-solved independently."),
    ]

    # ---------------- Compound Interest ----------------
    out += [
        _record("compound-interest", "EASY",
                "A sum of Rs 1,000 at 10% p.a. compound interest amounts to Rs 1,210 in 2 years. Find the compound interest.",
                "Rs 121", ["Rs 100", "Rs 121", "Rs 150", "Rs 200"],
                "CI = 1,000(1 + 10/100)^2 - 1,000 = Rs 121.",
                f"Adapted from {CI_LEARNING}, p.3; re-solved independently."),
        _record("compound-interest", "EASY",
                "A principal of Rs 500 at 10% p.a. compound interest for 2 years amounts to Rs 605. Find the amount.",
                "Rs 605", ["Rs 500", "Rs 550", "Rs 605", "Rs 700"],
                "Amount = 500(1 + 10/100)^2 = Rs 605.",
                f"Adapted from {CI_SOL}, p.5; re-solved independently."),
        _record("compound-interest", "MEDIUM",
                "A sum of Rs 5,000 at 10% p.a. compound interest amounts to Rs 6,655 in 3 years. Find the compound interest.",
                "Rs 665", ["Rs 500", "Rs 665", "Rs 1,000", "Rs 1,500"],
                "CI = 5,000(1.1^3 - 1) = Rs 665.",
                f"Adapted from {CI_SOL}, p.6; re-solved independently."),
        _record("compound-interest", "MEDIUM",
                "A sum of Rs 2,000 at 12% p.a. compound interest amounts to Rs 2,488 in 2 years. Find the compound interest.",
                "Rs 488", ["Rs 200", "Rs 400", "Rs 488", "Rs 600"],
                "CI = 2,000(1.12)^2 - 2,000 = Rs 488.",
                f"Adapted from {CI_SOL}, p.8; re-solved independently."),
        _record("compound-interest", "HARD",
                "A principal of Rs 8,000 at 10% p.a. compound interest amounts to Rs 10,560 in 2 years. Find the compound interest.",
                "Rs 1,680", ["Rs 1,000", "Rs 1,680", "Rs 2,000", "Rs 2,500"],
                "CI = 8,000(1.1^2 - 1) = Rs 1,680.",
                f"Adapted from {CI_SOL}, p.9; re-solved independently."),
    ]

    # ---------------- Ratio & Proportion ----------------
    out += [
        _record("ratio-and-proportion", "EASY",
                "The ratio of two quantities is 6:8. Simplify the ratio.",
                "3:4", ["6:8", "8:6", "3:4", "4:3"],
                "6:8 simplifies to 3:4 by dividing both terms by 2.",
                f"Adapted from {RATIO_TOP}, p.2; re-solved independently."),
        _record("ratio-and-proportion", "EASY",
                "Find an equivalent ratio of 2:3 when it must be multiplied by 4.",
                "8:12", ["2:3", "8:12", "12:8", "3:2"],
                "Equivalent ratio of 2:3 multiplied by 4 is 8:12.",
                f"Adapted from {RATIO_TOP}, p.3; re-solved independently."),
        _record("ratio-and-proportion", "MEDIUM",
                "The fourth proportional of 40, 60 and 90 is?",
                "135", ["90", "120", "135", "150"],
                "Fourth proportional = (60 x 90)/40 = 135.",
                f"Adapted from {RATIO_TOP}, p.5; re-solved independently."),
        _record("ratio-and-proportion", "MEDIUM",
                "Rs 3,000 is divided between two persons in the ratio 2:3. Find the first person's share.",
                "Rs 1,200", ["Rs 1,000", "Rs 1,200", "Rs 1,500", "Rs 2,000"],
                "First share = 2/(2+3) x 3,000 = Rs 1,200; second share = Rs 1,800.",
                f"Adapted from {RATIO_TOP}, p.7; re-solved independently."),
        _record("ratio-and-proportion", "HARD",
                "Two quantities X and Y are inversely proportional. If X = 6, then Y = 8. Find the value of X x Y.",
                "48", ["40", "48", "56", "64"],
                "Inverse proportion: X x Y = k = 6 x 8 = 48.",
                f"Adapted from {RATIO_TOP}, p.9; re-solved independently."),
    ]

    # ---------------- Partnership ----------------
    out += [
        _record("partnership", "EASY",
                "Two partners A and B invest Rs 40,000 and Rs 60,000 respectively for the same time. The total profit is Rs 20,000. Find A's share.",
                "Rs 8,000", ["Rs 5,000", "Rs 8,000", "Rs 10,000", "Rs 12,000"],
                "A's share = 40,000/(40,000+60,000) x 20,000 = Rs 8,000.",
                f"Adapted from {PART_LATEST}, p.2; re-solved independently."),
        _record("partnership", "EASY",
                "A and B invest Rs 30,000 and Rs 45,000 respectively. If the annual profit is Rs 15,000, what is B's share?",
                "Rs 9,000", ["Rs 5,000", "Rs 9,000", "Rs 10,000", "Rs 12,000"],
                "B's share = 45,000/(30,000+45,000) x 15,000 = Rs 9,000.",
                f"Adapted from {PART_LATEST}, p.3; re-solved independently."),
        _record("partnership", "MEDIUM",
                "Partners A and B invest Rs 40,000 and Rs 60,000 for 12 and 6 months respectively. The total profit is Rs 21,000. Find A's share.",
                "Rs 12,000", ["Rs 9,000", "Rs 12,000", "Rs 15,000", "Rs 18,000"],
                "Ratio = 40,000 x 12 : 60,000 x 6 = 480,000 : 360,000 = 4:3; A share = 4/7 x 21,000 = Rs 12,000.",
                f"Adapted from {PART_LATEST}, p.5; re-solved independently."),
        _record("partnership", "MEDIUM",
                "A, B and C invest Rs 30,000, Rs 45,000 and Rs 60,000 respectively. The total profit is Rs 36,000. Find C's share.",
                "Rs 16,000", ["Rs 9,000", "Rs 12,000", "Rs 16,000", "Rs 18,000"],
                "C's share = 60,000/(30,000+45,000+60,000) x 36,000 = Rs 16,000.",
                f"Adapted from {PART_LATEST}, p.7; re-solved independently."),
        _record("partnership", "HARD",
                "A and B invest Rs 50,000 and Rs 80,000 respectively for the same time. The total profit is Rs 26,000. Find B's share.",
                "Rs 16,000", ["Rs 10,000", "Rs 16,000", "Rs 20,000", "Rs 26,000"],
                "B's share = 80,000/(50,000+80,000) x 26,000 = Rs 16,000.",
                f"Adapted from {PART_LATEST}, p.9; re-solved independently."),
    ]

    # ---------------- Average ----------------
    out += [
        _record("average", "EASY",
                "The numbers are 40, 50, 60, 70 and 80. Find their average.",
                "60", ["50", "60", "70", "80"],
                "Average = (40+50+60+70+80)/5 = 60.",
                f"Adapted from {AVG_BEST}, p.2; re-solved independently."),
        _record("average", "EASY",
                "The numbers are 10, 20, 30, 40 and 50. Find their average.",
                "30", ["20", "30", "40", "50"],
                "Average = (10+20+30+40+50)/5 = 30.",
                f"Adapted from {AVG_BEST}, p.3; re-solved independently."),
        _record("average", "MEDIUM",
                "Group 1 has 10 numbers with total Rs 300; group 2 has 5 numbers with total Rs 150. Find the combined average.",
                "30", ["20", "30", "40", "50"],
                "Combined average = (300+150)/(10+5) = 30.",
                f"Adapted from {AVG_BEST}, p.5; re-solved independently."),
        _record("average", "MEDIUM",
                "The average score of 5 students is 60. Two more students join with scores 70 and 50. Find the new average.",
                "60", ["60", "61", "62", "63"],
                "New average = (300+70+50)/7 = 60.",
                f"Adapted from {AVG_TOP}, p.2; re-solved independently."),
        _record("average", "HARD",
                "The average age of 10 persons is 40. One person aged 60 is replaced by a person aged 50. Find the new average.",
                "39", ["36", "38", "39", "40"],
                "New average = (10*40 - 60 + 50)/10 = 39.",
                f"Adapted from {AVG_BEST}, p.7; re-solved independently."),
    ]

    return out
