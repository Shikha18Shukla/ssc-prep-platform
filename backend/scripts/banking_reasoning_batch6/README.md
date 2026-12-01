# Banking Reasoning Batch 6 scripts

Generators, validator and importer used for Chapters 28-31.  Paths default to
`backend/data/imports/reasoning/batch6`.  The generator scripts re-derive every
answer from the published question text with an independent solver and refuse to
emit an item unless the independently derived key matches the declared key.

The validator additionally compares against the local DB dump, supplied PDF
candidates, earlier batch datasets, and normal/Mains counterparts; it fails on
exact, number-masked, near-duplicate, structural, logical or answer-verification
problems.  Prior-batch corpora live outside this repository; the validator
skips missing optional corpora rather than fabricating them.
