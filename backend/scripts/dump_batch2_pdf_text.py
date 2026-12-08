import fitz
from pathlib import Path

OUT = Path(r"C:\Users\shikh\AppData\Local\Temp\opencode\pdf_task_batch2")
OUT.mkdir(parents=True, exist_ok=True)

names = [
    "Average Best Qns SOL. PDF ( ASKED BY SSC IN 2024) (1).pdf",
    "AVERAGE Top 25 PYQ QNS 2025 PRINTABLE PDF BY SINGH SIR.pdf",
    "AVERAGE Top 25 PYQ sol. pdf BY SINGH SIR.pdf",
    "COMPOUND INTEREST SSC LEARNING POINT BY SINGH SIR.pdf",
    "COMPOUND_INTEREST_Qns_till_2023_asked_by_tcs_solution_by_singh_sir.pdf",
    "Compound & Simple Interest 2025 SOL. PDF (SINGH SIR).pdf",
    "PARTNERSHIP_Best_qns_Solution_ssc_learning_point_by_singh_siir (1).pdf",
    "PARTNERSHIP_Best_qns_Solution_ssc_learning_point_by_singh_siir.pdf",
    "PARTNERSHIP.pdf",
    "partnership_latest_questions_of_SSC_Exams_type_wise_by_Shbuham_Jain.pdf",
    "RATIO_&_PARTNERSHIP_Best_Qns_SOL_PDF_ASKED_BY_SCC_IN_2024.pdf",
    "Ratio_&_Partnership_Top_20_PYQ_2025_SOL_Pdf_BY_SINGH_SIR.pdf",
    "Ratio_&_Proportion_Qns_till_2023_asked_by_tcs_solution_by_singh.pdf",
    "Ratio_&_Proportion_SSC_CGL_2023_T_1_Type_wise_RBE_compressed.pdf",
    "SI AND CI (Eng) SSC CGL 2023 T-1_RBE_compressed.pdf",
    "SI AND CI hindi SSC CGL 2023 T-1_RBE_compressed.pdf",
    "SIMPLE INTEREST SSC LEARNING POINT BY SINGH SIR.pdf",
    "SIMPLE_&_COMPOUND_INTEREST_BEST_QNS_2025_PRINTABLE_PDF_BY_SINGH.pdf",
    "SIMPLE_INTEREST_Qns_till_2023_asked_by_tcs_solution_by_singh_sir.pdf",
]

for n in names:
    f = Path(r"C:\Users\shikh\Downloads") / n
    if not f.exists():
        print("MISSING", n)
        continue
    doc = fitz.open(str(f))
    txt = []
    for p in doc:
        t = p.get_text().strip()
        if t:
            txt.append(f"--- page {p.number + 1} ---\n{t}")
    (OUT / (f.stem + ".txt")).write_text("\n\n".join(txt), encoding="utf-8")
    print("wrote", f.stem, len("\n\n".join(txt)))
    doc.close()
