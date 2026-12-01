# -*- coding: utf-8 -*-
"""Normalize provenance metadata in generated Batch 6 chapter datasets."""
from __future__ import annotations

import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parents[2] / "data" / "imports" / "reasoning" / "batch6"
SOURCES = json.loads((BASE / "pyq_sources_28_31.json").read_text(encoding="utf-8"))

PDF_FILES = {
    29: [
        "Mains_Topic_wise_Alphabet_Series_With_Fillup_Type_Set_-1 (1).pdf",
        "Mains_Topic_wise_Four_Letter_Based_On_Alphabet_Series_Set_-1.pdf",
    ],
    30: [
        "Mains_Topic_wise_Blood_Relation_Based_on_Paragraph_Set_-1.pdf",
        "Mains_Topic_wise_Blood_Relation_Based_on_Coded_Type_Set_-1.pdf",
    ],
}
SLUGS = {
    28: "order-and-ranking-mains",
    29: "alphabets-mains",
    30: "blood-relations-mains",
    31: "analytical-reasoning-mains",
}

for number, slug in SLUGS.items():
    path = BASE / f"generated_ch{number}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    urls = []
    for record in SOURCES.get("sources", []):
        if slug in (record.get("chapters") or []) and record.get("url") not in urls:
            urls.append(record["url"])
    for row in data["questions"]:
        meta = row.setdefault("source_meta", {})
        if number in (28, 31):
            row["source"] = (
                "Original PYQ-style practice; patterns inferred from freely accessible "
                "bank-exam practice/PYQ-style sources and published pattern analyses "
                "(access date 2026-11-30)"
            )
            meta["source_classification"] = "original_pyq_style_practice"
            meta["access_date"] = "2026-11-30"
            if urls:
                meta["source_urls"] = urls[:6]
        else:
            row["source"] = (
                "Original PYQ-style practice; patterns inferred from supplied topic PDFs "
                "and freely accessible bank-exam practice material (access date 2026-11-30)"
            )
            meta["source_classification"] = "original_pyq_style_practice"
            meta["access_date"] = "2026-11-30"
            if not meta.get("pattern_source_files"):
                meta["pattern_source_files"] = PDF_FILES[number]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("PATCHED", path, len(data["questions"]), "urls", len(urls))
