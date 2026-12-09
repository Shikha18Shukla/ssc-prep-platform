"""Refresh import payloads from the FINAL generated datasets (post stem-fixes + difficulty assignment)."""
import json
from pathlib import Path
B = Path(r"C:\Users\shikh\Desktop\ssc-prep-platform\backend\data\english_completion")
for src, dst in (("generated_eng.json", "import_payload_eng.json"), ("generated_vocab.json", "import_payload_vocab.json")):
    rows = json.loads((B / src).read_text(encoding="utf-8"))
    payload = []
    for r in rows:
        o = r["options"]
        payload.append({
            "exam_slug": "ssc", "subject_slug": "english", "subcategory_slug": "",
            "chapter_slug": r["chapter_slug"], "question_text": r["question_text"],
            "option_a": o["A"], "option_b": o["B"], "option_c": o["C"], "option_d": o["D"],
            "correct_option": r["correct_option"], "explanation": r["explanation"],
            "difficulty": r["difficulty"], "is_pyq": False, "source": r.get("source"),
            "section": r["section"],
        })
    (B / dst).write_text(json.dumps({"questions": payload}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(dst, len(payload))
