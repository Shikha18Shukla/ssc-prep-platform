import fitz
from pathlib import Path

files = sorted(Path(r"C:\Users\shikh\Downloads").glob("*.pdf"))
for f in files:
    try:
        doc = fitz.open(str(f))
        n = doc.page_count
        total = 0
        nonempty = 0
        for p in doc:
            t = p.get_text().strip()
            total += len(t)
            if t:
                nonempty += 1
        print(f"{f.name} | pages={n} | chars={total} | nonempty_pages={nonempty}")
        doc.close()
    except Exception as e:
        print(f"{f.name} | ERROR {e}")
