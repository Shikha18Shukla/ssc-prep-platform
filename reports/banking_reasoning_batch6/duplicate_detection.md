# Duplicate Detection

Pre-import validation status: PASS
Pre-import problems: 0
Post-import cross-chapter audit: PASS (800 active questions, 0 problems)

Checks applied: exact normalized text, NFKC punctuation normalization, number masking, ask-aware setup/ask split, clue-signature structural comparison, rare-token inverted-index near-duplicate detection, intra-batch lexical comparison, term-invariant logic signatures, all local PostgreSQL questions, both Clerk/PO banks, prior batch datasets (reasoning_batch, reasoning_batch2, reasoning_batch4, reasoning_batch5), all supplied PDF candidates, and strict normal/Mains logic comparison for all four chapters.

Decisions: generated pairs sharing only shared chapter boilerplate but having distinct structure keys/logic signatures were accepted as different constraint problems. Pre-existing Clerk number-masked pairs were retained verbatim and recorded as exemptions.

Sample pre-import problems (first 30):

Sample post-import problems (first 30):
