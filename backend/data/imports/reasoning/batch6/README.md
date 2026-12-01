# Banking Reasoning Batch 6 canonical data (Chapters 28-31)

This directory preserves the verified question datasets for Banking Clerk and
Banking PO Mains chapters 28-31.  It is the canonical, version-controlled copy
of the data imported into the **local** database `127.0.0.1:5432/ssc_prep`.

## Files

- `generated_ch28.json` ... `generated_ch31.json`: 160 original PYQ-style rows
  per chapter (60 new Clerk + 100 PO).  Each row carries a deterministic UUID,
  five options A-E, a verified answer key, an independently derived key and a
  structure/logic signature.
- `final_dataset.json`: the assembled 800-row dataset (40 preserved Clerk rows
  per chapter + 120 generated rows per chapter), including 15/25/25/35 section
  assignments for each of the eight exam/chapter combinations.
- `pyq_sources_28_31.json`: pattern research sources for Chapters 28 and 31.
- `pdf_inventory_batch6.json` / `pdf_questions_batch6.json`: SHA-256 page
  inventory and page-attributed candidates for the four supplied PDFs.  Every
  candidate is `used: false` / `NOT_USED`; no PDF question was imported.

All generated questions are **original PYQ-style practice**.  No official PYQ
label, year, shift or answer key is asserted.  The PDFs and research sources
were used only to establish patterns.

## Reproducing the import

The importer is `backend/scripts/banking_reasoning_batch6/import_reasoning_batch.py`.
It reads `DATABASE_URL` from the process environment and **refuses any host other
than localhost and any database other than `ssc_prep`**.  It does not read
`backend/.env`.  Run it with a process-only override, for example:

```powershell
$env:DATABASE_URL = 'postgresql://postgres:<local-password>@127.0.0.1:5432/ssc_prep'
python backend/scripts/banking_reasoning_batch6/import_reasoning_batch.py --dry-run
python backend/scripts/banking_reasoning_batch6/import_reasoning_batch.py
```

Re-running is idempotent: deterministic question and option UUIDs mean replay
inserts zero additional questions.  Existing Clerk questions are preserved and
only re-sectioned; user accounts, attempts, answers, history and progress are
never touched.
