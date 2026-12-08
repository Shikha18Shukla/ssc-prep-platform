import fitz
from pathlib import Path
OUT=Path(r"C:\Users\shikh\AppData\Local\Temp\opencode\pdf_task_batch3"); OUT.mkdir(parents=True, exist_ok=True)
files=sorted(Path(r"C:\Users\shikh\Downloads").glob("*.pdf"))
for f in files:
    doc=fitz.open(str(f)); txt=[]
    for p in doc:
        t=p.get_text().strip()
        if t: txt.append(f"--- page {p.number+1} ---\n{t}")
    joined="\n\n".join(txt)
    (OUT/(f.stem+".txt")).write_text(joined,encoding="utf-8")
    first=joined.replace("\n"," ")[:300]
    print(f.name,"| pages",doc.page_count,"| chars",len(joined),"| head:",first[:220])
    doc.close()
