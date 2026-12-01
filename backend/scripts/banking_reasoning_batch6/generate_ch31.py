# -*- coding: utf-8 -*-
"""Original Mains-level Analytical Reasoning questions for Chapter 31.

Each item is produced from an explicit finite model.  An evaluator that is
separate from the prose renderer enumerates that model and derives the answer;
the derived answer, not a stored key, is what is written into the dataset.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from batch6_common import BASE, CHAPTERS, make_row, norm, write_dataset  # noqa: E402

CHAPTER_NO = 31
SLUG, CHAPTER_NAME = CHAPTERS[CHAPTER_NO]

# ---------------------------------------------------------------------------
# Formula utilities (two-valued propositional logic)
# ---------------------------------------------------------------------------


def V(i):
    return ("v", i)


def NOT(f):
    return ("not", f)


def AND(a, b):
    return ("and", a, b)


def OR(a, b):
    return ("or", a, b)


def IMP(a, b):
    return ("imp", a, b)


def IFF(a, b):
    return ("iff", a, b)


def XOR(a, b):
    return ("xor", a, b)


def f_eval(f, assignment):
    op = f[0]
    if op == "v":
        return assignment[f[1]]
    if op == "not":
        return not f_eval(f[1], assignment)
    a = f_eval(f[1], assignment)
    b = f_eval(f[2], assignment)
    if op == "and":
        return a and b
    if op == "or":
        return a or b
    if op == "imp":
        return (not a) or b
    if op == "iff":
        return a == b
    if op == "xor":
        return a != b
    raise ValueError(f"bad formula operator {op}")


def f_canon(f):
    op = f[0]
    if op == "v":
        return ("v", f[1])
    if op == "not":
        return ("not", f_canon(f[1]))
    parts = sorted((f_canon(f[1]), f_canon(f[2])), key=repr)
    return (op, parts[0], parts[1])


def f_render(f, atoms):
    op = f[0]
    if op == "v":
        return atoms[f[1]][0]
    if op == "not":
        if f[1][0] == "v":
            return atoms[f[1][1]][1]
        return "it is not the case that " + f_render(f[1], atoms)
    a = f_render(f[1], atoms)
    b = f_render(f[2], atoms)
    if op == "and":
        return f"both {a} and {b}"
    if op == "or":
        return f"either {a} or {b}, possibly both"
    if op == "imp":
        return f"if {a}, then {b}"
    if op == "iff":
        return f"{a} if and only if {b}"
    if op == "xor":
        return f"exactly one of these holds: {a}; {b}"
    raise ValueError(f"cannot render {op}")


def f_opcode(f):
    op = f[0]
    if op == "v":
        return f"v{f[1]}"
    if op == "not":
        return "n(" + f_opcode(f[1]) + ")"
    return op + "(" + f_opcode(f[1]) + "," + f_opcode(f[2]) + ")"


def all_models(n):
    return list(itertools.product((False, True), repeat=n))


def premise_models(n, premises):
    models = all_models(n)
    return [m for m in models if all(f_eval(p, m) for p in premises)]


def vector(f, models):
    return tuple(f_eval(f, m) for m in models)


def vec_status(vec):
    if all(vec):
        return "forced"
    if not any(vec):
        return "impossible"
    return "open"


def truth_set(f, models):
    return frozenset(i for i, m in enumerate(models) if f_eval(f, m))


def canon_key(f):
    return repr(f_canon(f))


def shuffle_options(items, seed):
    """items: list of (text, predicted_key). Returns A-E dict and derived key."""
    out = list(items)
    random.Random(seed).shuffle(out)
    options = {chr(65 + i): text for i, (text, _) in enumerate(out)}
    correct = next(chr(65 + i) for i, (_, key) in enumerate(out) if key)
    return options, correct


def explain_options(options, correct, reasons):
    """Render a uniform 'rule out every alternative' explanation block."""
    lines = []
    for letter in "ABCDE":
        tag = "CORRECT" if letter == correct else "rejected"
        lines.append(f"{letter} ({tag}): {reasons[letter]}")
    return " ".join(lines)


# ---------------------------------------------------------------------------
# Anti-duplication corpus
# ---------------------------------------------------------------------------

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "can",
    "conclusion", "exactly", "following", "for", "from", "has", "have", "how",
    "if", "in", "into", "is", "it", "its", "of", "on", "one", "only", "or",
    "other", "our", "she", "so", "statement", "that", "the", "their", "them",
    "then", "they", "this", "to", "under", "was", "were", "which", "while",
    "with", "would", "you", "your", "which", "must", "true", "given", "above",
}


def masked(text):
    return re.sub(r"\d+", "#", norm(text))


def content_tokens(text):
    return {t for t in norm(text).split() if len(t) > 2 and t not in STOPWORDS}


def iter_question_texts(obj):
    if isinstance(obj, dict):
        value = obj.get("question_text")
        if isinstance(value, str) and value.strip():
            yield value
        for key, child in obj.items():
            if key != "question_text":
                yield from iter_question_texts(child)
    elif isinstance(obj, list):
        for child in obj:
            yield from iter_question_texts(child)


class Corpus:
    def __init__(self):
        self.exact = set()
        self.masks = set()
        self.texts = []
        self.tokens = []
        self.posting = defaultdict(list)
        self.external_count = 0

    def add(self, text):
        n = norm(text)
        if n in self.exact:
            return
        self.exact.add(n)
        self.masks.add(masked(text))
        idx = len(self.texts)
        self.texts.append(text)
        toks = content_tokens(text)
        self.tokens.append(toks)
        for tok in toks:
            self.posting[tok].append(idx)

    def check(self, text, label):
        n = norm(text)
        if n in self.exact:
            raise RuntimeError(f"{label}: exact duplicate of an existing question")
        m = masked(text)
        if m in self.masks:
            raise RuntimeError(f"{label}: number-masked duplicate of an existing question")
        toks = content_tokens(text)
        if not toks:
            return
        rare = sorted(toks, key=lambda t: len(self.posting.get(t, ())))[:8]
        counts = Counter()
        for tok in rare:
            for idx in self.posting.get(tok, ()):
                counts[idx] += 1
        for idx, shared in counts.items():
            if shared < 3:
                continue
            other = self.tokens[idx]
            jac = len(toks & other) / len(toks | other) if toks | other else 0.0
            # Generated items are guarded by exact text, structure-key and signature
            # uniqueness; near-duplicate token overlap is only used against the
            # external corpus because connectives are stripped as stopwords.
            threshold = 0.80 if idx < self.external_count else 1.01
            if jac >= threshold:
                raise RuntimeError(
                    f"{label}: near duplicate (jaccard {jac:.3f}) of: {self.texts[idx][:150]}"
                )
        self.add(text)


def load_corpus():
    corpus = Corpus()
    files = [BASE / "all_db_questions.json", BASE / "existing_clerk_questions.json"]
    for folder in ("reasoning_batch", "reasoning_batch2", "reasoning_batch4", "reasoning_batch5"):
        directory = HERE.parent / folder
        if directory.exists():
            files.extend(sorted(directory.glob("*.json")))
    files.extend(p for p in sorted(BASE.glob("generated_ch*.json"))
                 if p.name != "generated_ch31.json")
    for path in files:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            continue
        for question in iter_question_texts(data):
            corpus.add(question)
    summary = BASE / "existing_summary.md"
    if summary.exists():
        for line in summary.read_text(encoding="utf-8", errors="replace").splitlines():
            clean = re.sub(r"^\s*\d+\.\s*\[[A-Z]+\]\s*", "", line).strip()
            if len(clean) > 60:
                corpus.add(clean)
    corpus.external_count = len(corpus.texts)
    return corpus


# ---------------------------------------------------------------------------
# Surface vocabularies.  These are deliberately not part of logic signatures.
# ---------------------------------------------------------------------------

PROP_DOMAINS = [
    {
        "context": "a loan-file review",
        "atoms": [
            ("the file has a completed valuation", "the file lacks a completed valuation"),
            ("the file has a second approver", "the file has no second approver"),
            ("the file is entered in the risk register", "the file is not entered in the risk register"),
            ("the file is marked for release", "the file is not marked for release"),
        ],
    },
    {
        "context": "a vendor-onboarding check",
        "atoms": [
            ("the vendor has a current licence", "the vendor has no current licence"),
            ("the vendor has passed the capacity test", "the vendor has not passed the capacity test"),
            ("the vendor is on the approved panel", "the vendor is not on the approved panel"),
            ("the vendor is cleared for contracting", "the vendor is not cleared for contracting"),
        ],
    },
    {
        "context": "a claims-processing audit",
        "atoms": [
            ("the claim has a supporting bill", "the claim has no supporting bill"),
            ("the claim has a reviewer sign-off", "the claim has no reviewer sign-off"),
            ("the claim is entered in the exception log", "the claim is not entered in the exception log"),
            ("the claim is queued for payment", "the claim is not queued for payment"),
        ],
    },
    {
        "context": "a change-management review",
        "atoms": [
            ("the change has a rollback note", "the change has no rollback note"),
            ("the change has a test certificate", "the change has no test certificate"),
            ("the change is scheduled in the release calendar", "the change is not scheduled in the release calendar"),
            ("the change is authorised for deployment", "the change is not authorised for deployment"),
        ],
    },
    {
        "context": "a reconciliation exercise",
        "atoms": [
            ("the ledger has a matching entry", "the ledger has no matching entry"),
            ("the ledger has a supervisor stamp", "the ledger has no supervisor stamp"),
            ("the ledger is listed in the break report", "the ledger is not listed in the break report"),
            ("the ledger is treated as settled", "the ledger is not treated as settled"),
        ],
    },
    {
        "context": "a branch-control inspection",
        "atoms": [
            ("the branch has a current seal", "the branch has no current seal"),
            ("the branch has a dual-key record", "the branch has no dual-key record"),
            ("the branch is on the inspection list", "the branch is not on the inspection list"),
            ("the branch is certified for cash handling", "the branch is not certified for cash handling"),
        ],
    },
    {
        "context": "a data-migration readiness check",
        "atoms": [
            ("the table has a complete backup", "the table has no complete backup"),
            ("the table has a checksum record", "the table has no checksum record"),
            ("the table is included in the cutover note", "the table is not included in the cutover note"),
            ("the table is approved for migration", "the table is not approved for migration"),
        ],
    },
    {
        "context": "a complaint-escalation review",
        "atoms": [
            ("the case has a customer acknowledgement", "the case has no customer acknowledgement"),
            ("the case has a severity rating", "the case has no severity rating"),
            ("the case is assigned to a resolver", "the case is not assigned to a resolver"),
            ("the case is closed in the register", "the case is not closed in the register"),
        ],
    },
    {
        "context": "an alert-triage exercise",
        "atoms": [
            ("the alert has a source timestamp", "the alert has no source timestamp"),
            ("the alert has a corroborating signal", "the alert has no corroborating signal"),
            ("the alert is routed to the fraud desk", "the alert is not routed to the fraud desk"),
            ("the alert is escalated for action", "the alert is not escalated for action"),
        ],
    },
    {
        "context": "a procurement-file scrutiny",
        "atoms": [
            ("the bid has a price sheet", "the bid has no price sheet"),
            ("the bid has a compliance certificate", "the bid has no compliance certificate"),
            ("the bid is shortlisted by the panel", "the bid is not shortlisted by the panel"),
            ("the bid is recommended for award", "the bid is not recommended for award"),
        ],
    },
]

ASSUMPTION_DOMAINS = [
    {"case": "the loan file", "props": [
        "has a complete valuation", "has a second approver", "is entered in the risk register",
        "is marked for escalation", "is released for disbursement"]},
    {"case": "the vendor file", "props": [
        "has a current licence", "has passed the capacity test", "is on the approved panel",
        "is flagged for review", "is cleared for contracting"]},
    {"case": "the claim file", "props": [
        "has a supporting bill", "has a reviewer sign-off", "is entered in the exception log",
        "is queued for manual check", "is queued for payment"]},
    {"case": "the change request", "props": [
        "has a rollback note", "has a test certificate", "is listed in the release calendar",
        "is routed to the approval desk", "is authorised for deployment"]},
    {"case": "the reconciliation item", "props": [
        "has a matching entry", "has a supervisor stamp", "is listed in the break report",
        "is retained for investigation", "is treated as settled"]},
    {"case": "the complaint record", "props": [
        "has a customer acknowledgement", "has a severity rating", "is assigned to a resolver",
        "is copied to the review desk", "is closed in the register"]},
]

CAUSE_DOMAINS = [
    ("a sudden rise in payment-gateway timeouts", ["the evening config push", "the gateway certificate expiry", "the merchant-batch surge"]),
    ("a delay in claim settlements", ["the new approval hierarchy", "the missing supporting bill", "the reviewer shortage"]),
    ("an ATM cash-out failure", ["the cassette replacement", "the network switch reboot", "the stale currency list"]),
    ("a slowdown in branch servers", ["the antivirus scan", "the report-generation job", "the printer-driver update"]),
    ("a loan-processing backlog", ["the appraisal vendor outage", "the double entry of files", "the holiday roster"]),
    ("a statement-generation error", ["the template change", "the stale customer address", "the overnight archive run"]),
    ("a surge in fraud alerts", ["the rule-threshold revision", "the new merchant onboarding", "the duplicate device signal"]),
    ("a vendor-feed gap", ["the scheduled maintenance", "the licence expiry", "the format change at the source"]),
    ("a mobile-app login failure", ["the token-service restart", "the app release", "the identity-provider outage"]),
    ("a reconciliation mismatch", ["the late posting", "the duplicate batch run", "the FX-rate refresh"]),
]

DECISION_DOMAINS = [
    ("a vendor shortlist", ["Vendor P", "Vendor Q", "Vendor R", "Vendor S", "Vendor T"]),
    ("a loan-file review panel", ["File P", "File Q", "File R", "File S", "File T"]),
    ("a branch relocation plan", ["Site P", "Site Q", "Site R", "Site S", "Site T"]),
    ("a shipment-release decision", ["Consignment P", "Consignment Q", "Consignment R", "Consignment S", "Consignment T"]),
    ("a complaint-escalation choice", ["Case P", "Case Q", "Case R", "Case S", "Case T"]),
    ("a data-migration window", ["Slot P", "Slot Q", "Slot R", "Slot S", "Slot T"]),
    ("an audit-tool selection", ["Tool P", "Tool Q", "Tool R", "Tool S", "Tool T"]),
    ("an ATM deployment plan", ["Location P", "Location Q", "Location R", "Location S", "Location T"]),
]

CASE_LABELS = ["A", "B", "C", "D"]


# ---------------------------------------------------------------------------
# Config generation.  Every returned config is a distinct logical schema;
# surface names are stored elsewhere.
# ---------------------------------------------------------------------------

PREM_STEMS = [
    IMP(V(0), V(1)), IMP(V(1), V(2)), IMP(V(2), V(3)),
    IMP(NOT(V(0)), V(3)), IMP(V(3), NOT(V(0))),
    IMP(V(0), NOT(V(2))), IMP(NOT(V(1)), V(2)),
    OR(V(0), V(3)), OR(NOT(V(1)), V(3)), OR(V(1), NOT(V(2))),
    XOR(V(0), V(1)), XOR(V(2), V(3)),
    IFF(V(0), V(2)), IFF(NOT(V(1)), V(3)),
    AND(V(0), V(1)), NOT(AND(V(2), V(3))),
    OR(NOT(V(0)), NOT(V(1))), IMP(AND(V(0), V(1)), V(3)),
]

TARGET_STEMS = [
    IMP(V(0), V(2)), IMP(V(0), V(3)), IMP(V(1), V(3)),
    IMP(NOT(V(2)), NOT(V(0))), IMP(NOT(V(3)), NOT(V(1))),
    XOR(V(0), V(3)), XOR(V(1), V(2)), IFF(V(0), V(3)),
    IFF(NOT(V(1)), V(2)), AND(V(0), V(3)), OR(V(1), V(2)),
    NOT(AND(V(0), V(2))), IMP(AND(V(1), V(2)), V(3)),
    IMP(V(2), OR(V(0), V(3))), OR(NOT(V(0)), V(2)),
    NOT(IFF(V(1), V(3))), IMP(NOT(V(0)), NOT(V(2))),
    AND(OR(V(0), V(1)), NOT(V(3))),
]


def distinct_formulas(candidates):
    seen, out = set(), []
    for f in candidates:
        k = canon_key(f)
        if k not in seen:
            seen.add(k)
            out.append(f)
    return out


def conditional_configs(count=20):
    configs, seen, stems = [], set(), set()
    for seed in range(1, 20000):
        if len(configs) >= count:
            break
        rng = random.Random(910001 + seed)
        premises = distinct_formulas([rng.choice(PREM_STEMS) for _ in range(rng.choice((3, 4)))])
        target = rng.choice(TARGET_STEMS)
        stem_key = (seed % len(PROP_DOMAINS), tuple(sorted(canon_key(f) for f in premises)))
        if stem_key in stems:
            continue
        models = premise_models(4, premises)
        if not models:
            continue
        tvec = vector(target, models)
        tstatus = vec_status(tvec)
        if tstatus not in ("forced", "impossible"):
            continue
        pool = distinct_formulas(
            [target, NOT(target), *PREM_STEMS, *TARGET_STEMS]
            + [IMP(target, V(i)) for i in range(4)]
            + [IMP(V(i), target) for i in range(4)]
            + [AND(target, V(i)) for i in range(4)]
            + [OR(target, NOT(V(i))) for i in range(4)]
        )
        distractors = []
        rng.shuffle(pool)
        for f in pool:
            if canon_key(f) == canon_key(target):
                continue
            if vec_status(vector(f, models)) != tstatus:
                distractors.append(f)
            if len(distractors) == 4:
                break
        if len(distractors) < 4:
            continue
        signature = (
            "cond_deduction", 4,
            tuple(sorted(f_canon(f) for f in premises)),
            f_canon(target), tstatus, len(models),
            tuple(sorted(f_canon(f) for f in distractors)),
        )
        sig_text = repr(signature)
        if sig_text in seen:
            continue
        seen.add(sig_text)
        stems.add(stem_key)
        configs.append({
            "seed": 910001 + seed,
            "domain": seed % len(PROP_DOMAINS),
            "premises": premises,
            "target": target,
            "target_status": tstatus,
            "distractors": distractors,
            "models": models,
            "signature": sig_text,
            "structure_key": "cd|" + "|".join(f_opcode(f) for f in premises)
                + "|" + f_opcode(target) + "|" + tstatus
                + "|" + ",".join(f_opcode(f) for f in distractors),
        })
    assert len(configs) == count, f"conditional configs {len(configs)}"
    return configs


RELATION_OPTIONS = [
    ("equiv", "The conclusion is equivalent to the statement: each forces the other."),
    ("forward", "The conclusion is entailed by the statement, but the converse entailment fails."),
    ("reverse", "The conclusion forces the statement, but the statement does not force the conclusion."),
    ("contradiction", "The conclusion and the statement cannot both be true, although each is satisfiable on its own."),
    ("independent", "The conclusion can hold together with the statement, but neither forces the other."),
]


def relation_of(s_formula, c_formula, models):
    s = truth_set(s_formula, models)
    c = truth_set(c_formula, models)
    if not s or not c:
        return None
    if s == c:
        return "equiv"
    if s < c:
        return "forward"
    if c < s:
        return "reverse"
    if not (s & c):
        return "contradiction"
    return "independent"


def statement_conclusion_configs(count=20):
    configs, seen = [], set()
    c_stems = [
        V(0), V(1), V(2), NOT(V(0)), NOT(V(1)), NOT(V(2)),
        AND(V(0), V(1)), OR(V(0), V(2)), IMP(V(0), V(1)),
        IMP(V(1), V(0)), IFF(V(0), V(2)), XOR(V(1), V(2)),
        OR(NOT(V(0)), V(1)), AND(NOT(V(1)), V(2)),
        IMP(V(2), NOT(V(0))), XOR(V(0), V(2)),
    ]
    for seed in range(1, 20000):
        if len(configs) >= count:
            break
        rng = random.Random(820003 + seed)
        n = rng.choice((2, 3))
        atoms = PROP_DOMAINS[seed % len(PROP_DOMAINS)]["atoms"][:n]
        s = rng.choice([f for f in PREM_STEMS + TARGET_STEMS if max(a[1] for a in _atoms(f)) < n])
        c = rng.choice([f for f in c_stems if max(a[1] for a in _atoms(f)) < n])
        models = all_models(n)
        relation = relation_of(s, c, models)
        if relation is None:
            continue
        signature = ("stmt_conclusion", n, f_canon(s), f_canon(c), relation)
        sig_text = repr(signature)
        if sig_text in seen:
            continue
        seen.add(sig_text)
        configs.append({
            "seed": 820003 + seed, "domain": seed % len(PROP_DOMAINS),
            "n": n, "atoms": atoms, "s": s, "c": c, "relation": relation,
            "models": models, "signature": sig_text,
            "structure_key": "sc|" + str(n) + "|" + f_opcode(s) + "|" + f_opcode(c) + "|" + relation,
        })
    assert len(configs) == count, f"statement/conclusion configs {len(configs)}"
    return configs


def _atoms(f):
    if f[0] == "v":
        return [("v", f[1])]
    if f[0] == "not":
        return _atoms(f[1])
    return _atoms(f[1]) + _atoms(f[2])


def closure(facts, rules):
    known = set(facts)
    changed = True
    while changed:
        changed = False
        for antecedents, consequent in rules:
            if consequent not in known and all(a in known for a in antecedents):
                known.add(consequent)
                changed = True
    return known


def assumption_configs(count=20):
    configs, seen = [], set()
    for seed in range(1, 20000):
        if len(configs) >= count:
            break
        rng = random.Random(730009 + seed)
        r1 = rng.choice([((0,), 1), ((1,), 0)])
        r2 = rng.choice([((1,), 2), ((0, 1), 2)])
        r3 = rng.choice([((2,), 3), ((0, 2), 3), ((1, 2), 3)])
        base_rules = [r1, r2, r3]
        facts = rng.choice([(0,), (1,), (0, 1)])
        necessary = rng.choice([((3,), 4), ((0, 3), 4), ((1, 3), 4), ((2, 3), 4)])
        base_known = closure(facts, base_rules)
        if 3 not in base_known or 4 in base_known:
            continue
        if not all(a in base_known for a in necessary[0]):
            continue
        redundant_ant = rng.choice([a for a in (0, 1, 2) if a in base_known])
        # Each distractor must fail to make the claim derivable when added alone.
        candidates = [
            ("necessary", necessary, "rule"),
            ("reverse", ((4,), 3), "rule"),
            ("redundant", ((redundant_ant,), 2), "rule"),
            ("unavailable", ((0, 4), 3), "rule"),
            ("restated", ((1,), 1), "rule"),
        ]
        ok = True
        derived = {}
        for tag, cand, _ in candidates:
            known = closure(facts, base_rules + [cand])
            derived[tag] = known
            makes_claim = 4 in known
            required = makes_claim and (4 not in base_known)
            if required != (tag == "necessary"):
                ok = False
                break
        if not ok:
            continue
        signature = (
            "assumption", 5, facts, tuple(base_rules), necessary,
            tuple((tag, c) for tag, c, _ in candidates),
        )
        sig_text = repr(signature)
        if sig_text in seen:
            continue
        seen.add(sig_text)
        configs.append({
            "seed": 730009 + seed, "domain": seed % len(ASSUMPTION_DOMAINS),
            "facts": facts, "rules": base_rules, "necessary": necessary,
            "candidates": candidates, "base_known": base_known,
            "derived": derived, "signature": sig_text,
            "structure_key": "as|" + "|".join(
                f"{a}->{c}" for a, c in base_rules) + "|f" + ",".join(map(str, facts))
                + "|n" + ",".join(map(str, necessary[0])) + "->" + str(necessary[1]) + "|"
                + ";".join(f"{t}:{c[0]}->{c[1]}" for t, c, _ in candidates),
        })
    assert len(configs) == count, f"assumption configs {len(configs)}"
    return configs


ACTION_NAMES = [
    "Freeze the batch and reprocess it after dual verification",
    "Issue a corrected extract while keeping the original batch live",
    "Escalate to the vendor and defer the release",
    "Apply a limited correction to the affected records only",
    "Request a formal exception from the review panel",
    "Pause customer notices until the root cause is confirmed",
    "Run a parallel check and publish the verified result",
    "Replace the full dataset with a freshly sourced copy",
    "Authorise a temporary manual workaround for front-line staff",
    "Close the exception with a retrospective note",
]

CODE_DESC = {
    "R": "the reporting error is removed",
    "C": "customer access is preserved",
    "A": "the audit trail remains intact",
    "U": "the step stays within delegated authority",
    "N": "affected customers are notified",
    "D": "the root defect is fixed",
}

CRITERIA_DESC = {
    "hours": "fewest new manual hours",
    "irr": "least irreversible step",
    "cost": "lowest additional cost",
    "load": "smallest extra workload on the review desk",
}


def course_configs(count=20):
    configs, seen = [], set()
    codes = sorted(CODE_DESC)
    crits = sorted(CRITERIA_DESC)
    for seed in range(1, 20000):
        if len(configs) >= count:
            break
        rng = random.Random(640011 + seed)
        mandatory = tuple(sorted(rng.sample(codes, 2)))
        forbidden = tuple(sorted(rng.sample(codes, rng.choice((1, 2)))))
        order = tuple(rng.sample(crits, 3))
        names = rng.sample(ACTION_NAMES, 5)
        actions = []
        for name in names:
            covers = tuple(sorted(rng.sample(codes, rng.randint(1, 4))))
            violates = tuple(sorted(rng.sample(codes, rng.randint(0, 2))))
            scores = {c: rng.choice((2, 3, 4, 5, 6, 7, 8)) for c in crits}
            actions.append({"name": name, "covers": covers, "violates": violates, "scores": scores})
        feasible = [(i, a) for i, a in enumerate(actions)
                    if all(c in a["covers"] for c in mandatory)
                    and not (set(a["violates"]) & set(forbidden))]
        if not feasible or len(feasible) == len(actions):
            continue
        ranks = [(tuple(a["scores"][c] for c in order), i) for i, a in feasible]
        best = min(ranks)
        if sum(1 for r, _ in ranks if r == best[0]) != 1:
            continue
        winner = best[1]
        signature = ("course_of_action", mandatory, forbidden, order,
                     tuple((a["covers"], a["violates"], tuple(a["scores"][c] for c in crits))
                           for a in actions))
        sig_text = repr(signature)
        if sig_text in seen:
            continue
        seen.add(sig_text)
        configs.append({
            "seed": 640011 + seed, "mandatory": mandatory, "forbidden": forbidden,
            "order": order, "actions": actions, "winner": winner,
            "signature": sig_text,
            "structure_key": "co|" + ",".join(mandatory) + "|!" + ",".join(forbidden)
                + "|" + ">".join(order) + "|" + hashlib.sha1(sig_text.encode()).hexdigest()[:12],
        })
    assert len(configs) == count, f"course configs {len(configs)}"
    return configs


def cause_configs(count=20):
    configs, seen = [], set()
    for seed in range(1, 20000):
        if len(configs) >= count:
            break
        rng = random.Random(550019 + seed)
        flags = tuple(tuple(rng.choice((False, True)) for _ in range(4)) for _ in range(3))
        adequate = tuple(a and m and t and not s for a, m, t, s in flags)
        signature = ("cause_effect", flags, adequate)
        sig_text = repr(signature)
        if sig_text in seen:
            continue
        seen.add(sig_text)
        configs.append({
            "seed": 550019 + seed, "domain": seed % len(CAUSE_DOMAINS),
            "flags": flags, "adequate": adequate, "signature": sig_text,
            "structure_key": "ce|" + "|".join("".join("1" if x else "0" for x in row) for row in flags)
                + "|n" + str(sum(adequate)),
        })
    assert len(configs) == count, f"cause configs {len(configs)}"
    return configs


LABEL_TEXT = {
    "circular": "The argument is circular: its premise restates the conclusion instead of independently supporting it.",
    "false_dichotomy": "The argument assumes a false dichotomy by treating two possibilities as exhaustive although a third is explicitly open.",
    "temporal": "The argument reverses temporal order by treating a measurement taken after the alleged cause as evidence about that cause.",
    "deductive": "The argument is deductively valid: the stated rule and the stated premise jointly force the conclusion.",
    "hasty": "The argument generalises from a narrowly selected case to a much wider population without representative coverage.",
    "confound": "The argument infers causation from an association while a competing factor it mentions was left uncontrolled.",
}

ARG_TOPICS = [
    "the cash-demand forecast", "the vendor scorecard", "the complaint backlog",
    "the reconciliation break count", "the branch training plan", "the loan turnaround target",
    "the alert-volume forecast", "the payment-failure review", "the statement-dispute trend",
    "the audit-exception summary",
]

ARG_VARIANTS = {
    "circular": ["same_predicate", "synonym_predicate"],
    "false_dichotomy": ["third_open", "third_and_fourth_open"],
    "temporal": ["after_one_cycle", "after_three_cycles"],
    "deductive": ["if_then_rule", "iff_rule"],
    "hasty": ["one_of_240", "two_of_180"],
    "confound": ["staffing", "seasonality"],
}


def argument_features(label, variant, topic_index):
    base = {
        "restates": "no", "dichotomy": "none", "timing": "prior",
        "design": "none", "explicit_rule": "no", "sample": "broad",
        "scope": "narrow", "competing": "absent",
        "topic": ARG_TOPICS[topic_index % len(ARG_TOPICS)],
    }
    if label == "circular":
        base.update(restates=variant, design="assertion")
    elif label == "false_dichotomy":
        base.update(dichotomy=variant, design="choice")
    elif label == "temporal":
        base.update(timing="later", design="before_after")
    elif label == "deductive":
        base.update(design="rule", explicit_rule=variant)
    elif label == "hasty":
        base.update(sample=variant, scope="wide", design="sample")
    elif label == "confound":
        base.update(design="observational", competing=variant)
    return base


def rubric_label(features):
    if features["restates"] in ("same_predicate", "synonym_predicate"):
        return "circular"
    if features["dichotomy"] in ("third_open", "third_and_fourth_open"):
        return "false_dichotomy"
    if features["timing"] == "later":
        return "temporal"
    if features["design"] == "rule" and features["explicit_rule"] in ("if_then_rule", "iff_rule"):
        return "deductive"
    if features["sample"] in ("one_of_240", "two_of_180") and features["scope"] == "wide":
        return "hasty"
    if features["design"] == "observational" and features["competing"] in ("staffing", "seasonality"):
        return "confound"
    return None


def argument_configs(count=20):
    labels = ["circular", "false_dichotomy", "temporal", "deductive", "hasty", "confound"]
    configs, seen = [], set()
    for i in range(count):
        label = labels[i % len(labels)]
        variant = ARG_VARIANTS[label][(i // len(labels)) % len(ARG_VARIANTS[label])]
        features = argument_features(label, variant, i)
        derived = rubric_label(features)
        assert derived == label, (label, derived)
        signature = ("argument_eval", tuple(sorted(features.items())), derived)
        sig_text = repr(signature)
        if sig_text in seen:
            continue
        seen.add(sig_text)
        configs.append({
            "seed": 460023 + i, "label": label, "variant": variant,
            "topic": ARG_TOPICS[i % len(ARG_TOPICS)], "features": features,
            "signature": sig_text,
            "structure_key": "ae|" + "|".join(f"{k}={v}" for k, v in sorted(features.items())),
        })
    assert len(configs) == count, f"argument configs {len(configs)}"
    return configs


QUAL_DESC = {
    "L": "holds the required licence",
    "C": "has cleared the capacity check",
    "S": "has security clearance",
    "E": "has escalation cover",
}
DISQ_DESC = {
    "P": "has a pending regulatory penalty",
    "O": "is outside the approved panel",
    "H": "has an unresolved hold",
}


def decision_configs(count=20):
    configs, seen = [], set()
    qual_codes = sorted(QUAL_DESC)
    disq_codes = sorted(DISQ_DESC)
    crits = sorted(CRITERIA_DESC)
    for seed in range(1, 20000):
        if len(configs) >= count:
            break
        rng = random.Random(370027 + seed)
        required = tuple(sorted(rng.sample(qual_codes, 2)))
        banned = rng.choice(disq_codes)
        order = tuple(rng.sample(crits, 3))
        domain = DECISION_DOMAINS[seed % len(DECISION_DOMAINS)]
        records = []
        for name in domain[1]:
            quals = tuple(sorted(rng.sample(qual_codes, rng.randint(1, 3))))
            disq = tuple(sorted(rng.sample(disq_codes, rng.randint(0, 2))))
            scores = {c: rng.choice((2, 3, 4, 5, 6, 7, 9)) for c in crits}
            records.append({"name": name, "quals": quals, "disq": disq, "scores": scores})
        feasible = [i for i, r in enumerate(records)
                    if all(q in r["quals"] for q in required) and banned not in r["disq"]]
        if not feasible or len(feasible) > 3:
            continue
        ranks = [(tuple(records[i]["scores"][c] for c in order), i) for i in feasible]
        best = min(ranks)
        if sum(1 for r, _ in ranks if r == best[0]) != 1:
            continue
        winner = best[1]
        signature = ("decision", required, banned, order,
                     tuple((r["quals"], r["disq"], tuple(r["scores"][c] for c in crits))
                           for r in records))
        sig_text = repr(signature)
        if sig_text in seen:
            continue
        seen.add(sig_text)
        configs.append({
            "seed": 370027 + seed, "domain": domain, "required": required,
            "banned": banned, "order": order, "records": records, "winner": winner,
            "signature": sig_text,
            "structure_key": "dm|" + ",".join(required) + "|!" + banned
                + "|" + ">".join(order) + "|" + hashlib.sha1(sig_text.encode()).hexdigest()[:12],
        })
    assert len(configs) == count, f"decision configs {len(configs)}"
    return configs


CASE_STMTS = [
    V(0), V(1), V(2), V(3), NOT(V(0)), NOT(V(2)),
    IMP(V(0), V(1)), IMP(V(1), V(2)), IMP(V(2), V(3)),
    IMP(NOT(V(0)), V(3)), IFF(V(0), V(2)), IFF(V(1), V(3)),
    XOR(V(0), V(1)), XOR(V(2), V(3)), AND(V(0), V(2)), OR(V(1), V(3)),
]


def case_configs(count=20):
    configs, seen = [], set()
    for seed in range(1, 30000):
        if len(configs) >= count:
            break
        rng = random.Random(280031 + seed)
        nstmt = rng.choice((4, 5))
        statements = distinct_formulas([rng.choice(CASE_STMTS) for _ in range(nstmt)])
        if len(statements) != nstmt:
            continue
        k = rng.randint(2, nstmt - 1)
        models = []
        for assignment in all_models(4):
            if sum(f_eval(s, assignment) for s in statements) == k:
                models.append(assignment)
        if len(models) < 2 or len(models) > 14:
            continue
        forced = []
        for i in range(4):
            for value in (False, True):
                if all(m[i] == value for m in models):
                    forced.append((i, value))
        if len(forced) > 1:
            continue
        signature = ("case_analysis", tuple(f_canon(s) for s in statements), k, tuple(forced))
        sig_text = repr(signature)
        if sig_text in seen:
            continue
        seen.add(sig_text)
        configs.append({
            "seed": 280031 + seed, "statements": statements, "k": k,
            "models": models, "forced": forced, "signature": sig_text,
            "structure_key": "ca|" + "|".join(f_opcode(s) for s in statements)
                + "|k" + str(k) + "|" + (",".join(f"{i}{int(v)}" for i, v in forced) or "none"),
        })
    assert len(configs) == count, f"case configs {len(configs)}"
    return configs


# ---------------------------------------------------------------------------
# Question builders.  Each builder calls an evaluator and derives its answer.
# ---------------------------------------------------------------------------


def build_conditional(cfg):
    domain = PROP_DOMAINS[cfg["domain"]]
    atoms = domain["atoms"]
    stems = [f_render(f, atoms) for f in cfg["premises"]]
    qtext = (
        f"In {domain['context']}, the following conditions are recorded. "
        + " ".join(f"{i+1}) {s}." for i, s in enumerate(stems))
        + f" Using only these conditions, which one of the following statements "
          + (f"must be true" if cfg["target_status"] == "forced" else "cannot be true")
          + f" in every admissible case? An explicit truth-table check is required."
    )
    items, derived = [], {}
    target_text = f_render(cfg["target"], atoms)
    items.append((target_text, True))
    for f in cfg["distractors"]:
        items.append((f_render(f, atoms), False))
    options, correct = shuffle_options(items, cfg["seed"])
    # Independent evaluation: recompute status of the chosen option from the model.
    rendered_to_formula = {f_render(f, atoms): f for f in [cfg["target"], *cfg["distractors"]]}
    chosen = rendered_to_formula[options[correct]]
    chosen_status = vec_status(vector(chosen, cfg["models"]))
    assert chosen_status == cfg["target_status"], (chosen_status, cfg["target_status"])
    reasons = {}
    nmodels = len(cfg["models"])
    for letter in "ABCDE":
        f = rendered_to_formula[options[letter]]
        count = sum(vector(f, cfg["models"]))
        if letter == correct:
            reasons[letter] = (
                f"it holds in {count} of {nmodels} premise-satisfying assignments, so it is "
                f"{'forced' if chosen_status == 'forced' else 'impossible'} and therefore the unique answer"
            )
        elif count == 0:
            reasons[letter] = f"it holds in 0 of {nmodels} premise-satisfying assignments, so it is ruled out"
        elif count == nmodels:
            reasons[letter] = f"it holds in all {nmodels} admissible assignments, but that is not the requested status"
        else:
            reasons[letter] = f"it holds in {count} of {nmodels} admissible assignments and fails in {nmodels-count}, so it is not forced"
    explanation = (
        f"A truth table over 2^4 = 16 assignments leaves {nmodels} rows satisfying all stated conditions. "
        f"The requested status is '{cfg['target_status']}'. " + explain_options(options, correct, reasons)
    )
    return {
        "question_text": qtext, "options": options, "correct_option": correct,
        "explanation": explanation,
        "logical_family": "conditional-analytical-deduction",
        "structure_key": cfg["structure_key"], "logic_signature": cfg["signature"],
        "verification_method": (
            "independent truth-table enumeration of all 16 two-valued assignments; premise-filtered "
            "rows determine whether each option is forced, impossible or open"
        ),
    }


def build_statement_conclusion(cfg):
    atoms = cfg["atoms"]
    s_text, c_text = f_render(cfg["s"], atoms), f_render(cfg["c"], atoms)
    qtext = (
        "In a two-valued logical exercise, consider this statement: " + s_text + ". "
        "A reviewer then offers this conclusion: " + c_text + ". "
        "Using only the two propositions, which description of their logical relationship is correct? "
        "Do not assume any unstated background fact."
    )
    items = [(text, key == cfg["relation"]) for key, text in RELATION_OPTIONS]
    options, correct = shuffle_options(items, cfg["seed"])
    models = cfg["models"]
    s_set, c_set = truth_set(cfg["s"], models), truth_set(cfg["c"], models)
    derived = relation_of(cfg["s"], cfg["c"], models)
    assert derived == cfg["relation"]
    label_to_key = {text: key for key, text in RELATION_OPTIONS}
    reasons = {}
    for letter in "ABCDE":
        key = label_to_key[options[letter]]
        if letter == correct:
            reasons[letter] = (
                f"the verified relation is {key}: the truth sets have sizes {len(s_set)} and {len(c_set)} "
                f"over {len(models)} assignments, with the required inclusion, equivalence, disjointness or overlap"
            )
        else:
            reasons[letter] = (
                f"that relation ({key}) is not supported by the truth sets of sizes {len(s_set)} and "
                f"{len(c_set)} over {len(models)} assignments"
            )
    explanation = (
        f"Enumerating 2^{cfg['n']} = {len(models)} assignments gives |statement| = {len(s_set)} and "
        f"|conclusion| = {len(c_set)}. " + explain_options(options, correct, reasons)
    )
    return {
        "question_text": qtext, "options": options, "correct_option": correct,
        "explanation": explanation,
        "logical_family": "statement-and-conclusion-relation",
        "structure_key": cfg["structure_key"], "logic_signature": cfg["signature"],
        "verification_method": (
            "independent truth-set comparison over all 2^n assignments; entailment, equivalence, "
            "contradiction and independence classified by inclusion and intersection"
        ),
    }


def render_assumption_candidate(domain, cand, tag):
    ants, consequent = cand
    case = domain["case"]
    props = domain["props"]
    if tag == "restated":
        return f"{case.capitalize()} already {props[consequent]}."
    if len(ants) == 1:
        return f"If {case} {props[ants[0]]}, then it {props[consequent]}."
    joined = " and ".join(f"it {props[a]}" for a in ants)
    return f"If {case} has both of these features — {joined} — then it {props[consequent]}."


def build_assumption(cfg):
    domain = ASSUMPTION_DOMAINS[cfg["domain"]]
    props = domain["props"]
    rule_lines = []
    for ants, consequent in cfg["rules"]:
        if len(ants) == 1:
            rule_lines.append(f"If {domain['case']} {props[ants[0]]}, then it {props[consequent]}.")
        else:
            joined = " and ".join(f"it {props[a]}" for a in ants)
            rule_lines.append(f"If {domain['case']} has both {joined}, then it {props[consequent]}.")
    facts = "; ".join(f"{domain['case']} {props[f]}" for f in cfg["facts"])
    conclusion = f"{domain['case']} {props[4]}"
    qtext = (
        f"A review of {domain['case']} uses these checking rules. "
        + " ".join(rule_lines)
        + f" The recorded starting position is: {facts}. The reviewer concludes that {conclusion}. "
          "Which one of the following is an implicit assumption required for that conclusion to follow? "
          "Apply a deletion test: remove the candidate and see whether the conclusion still follows."
    )
    items = [(render_assumption_candidate(domain, cand, tag), tag == "necessary")
             for tag, cand, _ in cfg["candidates"]]
    options, correct = shuffle_options(items, cfg["seed"])
    tag_by_text = {render_assumption_candidate(domain, c, t): t for t, c, _ in cfg["candidates"]}
    chosen_tag = tag_by_text[options[correct]]
    assert chosen_tag == "necessary"
    reasons = {}
    for letter in "ABCDE":
        tag = tag_by_text[options[letter]]
        known = cfg["derived"][tag]
        if letter == correct:
            reasons[letter] = (
                f"deleting it leaves the forward chain at features {sorted(cfg['base_known'])} and the "
                f"conclusion (feature 4) is lost; adding it restores feature 4, so it is necessary"
            )
        elif tag == "unavailable":
            reasons[letter] = (
                f"its antecedent includes feature 4 itself, which is not established before the "
                f"conclusion; the closure {sorted(known)} does not justify the conclusion"
            )
        elif tag == "restated":
            reasons[letter] = f"it merely repeats a feature already available in {sorted(known)}; deleting it changes nothing"
        else:
            reasons[letter] = (
                f"its consequent is not feature 4, so even with it the closure is {sorted(known)}; the conclusion still fails"
            )
    explanation = (
        f"Forward chaining from {sorted(cfg['facts'])} under the three stated rules reaches "
        f"{sorted(cfg['base_known'])} but not feature 4. " + explain_options(options, correct, reasons)
    )
    return {
        "question_text": qtext, "options": options, "correct_option": correct,
        "explanation": explanation,
        "logical_family": "statement-and-assumption",
        "structure_key": cfg["structure_key"], "logic_signature": cfg["signature"],
        "verification_method": (
            "independent forward-chaining closure over Horn rules with a deletion test for each "
            "candidate; necessity requires loss of the conclusion when removed"
        ),
    }


def build_course(cfg):
    codes = list(CODE_DESC)
    code_lines = "; ".join(f"{c} = {CODE_DESC[c]}" for c in codes)
    mandatory = ", ".join(cfg["mandatory"])
    forbidden = ", ".join(cfg["forbidden"])
    order_words = ", then ".join(CRITERIA_DESC[c] for c in cfg["order"])
    qtext = (
        "A service exception requires a course of action. The code key is: " + code_lines
        + f". The response must address both {mandatory}, must not violate {forbidden}, and among "
          f"responses meeting those tests must choose the {order_words}. "
        + "Which one of the following is the required course of action? Evaluate every option against all three tests."
    )
    items = [(a["name"], i == cfg["winner"]) for i, a in enumerate(cfg["actions"])]
    options, correct = shuffle_options(items, cfg["seed"])
    name_to_index = {a["name"]: i for i, a in enumerate(cfg["actions"])}
    # Re-derive the winner from the published decision rule rather than cfg['winner'].
    feasible = []
    for i, a in enumerate(cfg["actions"]):
        if all(c in a["covers"] for c in cfg["mandatory"]) and not (set(a["violates"]) & set(cfg["forbidden"])):
            feasible.append((tuple(a["scores"][c] for c in cfg["order"]), i))
    derived = min(feasible)[1]
    assert name_to_index[options[correct]] == derived
    reasons = {}
    for letter in "ABCDE":
        action = cfg["actions"][name_to_index[options[letter]]]
        missing = [c for c in cfg["mandatory"] if c not in action["covers"]]
        breach = sorted(set(action["violates"]) & set(cfg["forbidden"]))
        score = tuple(action["scores"][c] for c in cfg["order"])
        if letter == correct:
            reasons[letter] = (
                f"it covers {','.join(action['covers'])}, breaches none of {forbidden}, and has the "
                f"lexicographic tuple {score}; it is the unique minimum among passing options"
            )
        elif missing or breach:
            reasons[letter] = (
                f"it fails a hard test: missing {','.join(missing) or 'none'} and breaching "
                f"{','.join(breach) or 'none'}, so it is eliminated before tie-breaking"
            )
        else:
            reasons[letter] = (
                f"it passes the hard tests but its tie-break tuple {score} is worse than the "
                "unique minimum under the stated order"
            )
    explanation = (
        "The mandatory/forbidden tests remove options that omit a required code or breach a "
        f"prohibited code. Remaining options are ranked by {cfg['order']}. "
        + explain_options(options, correct, reasons)
    )
    return {
        "question_text": qtext, "options": options, "correct_option": correct,
        "explanation": explanation,
        "logical_family": "course-of-action-decision-rules",
        "structure_key": cfg["structure_key"], "logic_signature": cfg["signature"],
        "verification_method": (
            "independent enumeration of action coverage, hard-constraint breaches and ordered "
            "tie-break criteria; unique lexicographic minimum selected"
        ),
    }


def flag_sentence(cause, flags):
    a, m, t, s = flags
    parts = [
        "its proposed trigger was recorded" if a else "its proposed trigger was absent",
        "the stated mechanism can produce the observed effect" if m else "the stated mechanism cannot produce the observed effect",
        "it occurred before the first observed effect" if t else "it was recorded after the first observed effect",
        "a blocking condition interrupted the mechanism" if s else "no blocking condition interrupted the mechanism",
    ]
    return f"{cause}: " + "; ".join(parts) + "."


def build_cause(cfg):
    effect, causes = CAUSE_DOMAINS[cfg["domain"]]
    fact_lines = " ".join(flag_sentence(c, f) for c, f in zip(causes, cfg["flags"]))
    qtext = (
        f"An incident review concerns {effect}. Three explanations are tested against four recorded "
        "conditions: trigger presence, mechanism sufficiency, temporal order and the absence of a "
        f"blocking condition. The log states: {fact_lines} "
        "Which causal conclusion is justified by exclusivity of these tests?"
    )
    adequate = tuple(a and m and t and not s for a, m, t, s in cfg["flags"])
    n = sum(adequate)
    items = []
    for i, cause in enumerate(causes):
        items.append((f"Only {cause} meets all four causal tests.", i if n == 1 and adequate[i] else None))
    items.append(("More than one listed cause meets all four causal tests, so no unique cause can be isolated.", True if n > 1 else None))
    items.append(("None of the listed causes meets all four causal tests.", True if n == 0 else None))
    options, correct = shuffle_options(items, cfg["seed"])
    text_to_key = {text: key for text, key in items}
    derived_key = text_to_key[options[correct]]
    if n == 1:
        assert causes[derived_key] in causes and adequate[derived_key]
    elif n == 0:
        assert options[correct].startswith("None")
    else:
        assert options[correct].startswith("More than one")
    reasons = {}
    for letter in "ABCDE":
        text = options[letter]
        key = text_to_key[text]
        if letter == correct:
            reasons[letter] = f"the four-test screen marks {n} candidate(s) as adequate, which matches this conclusion exactly"
        elif isinstance(key, int):
            flags = cfg["flags"][key]
            failed = [name for name, ok in zip(("trigger", "mechanism", "timing", "no-blocker"),
                                               (flags[0], flags[1], flags[2], not flags[3])) if not ok]
            reasons[letter] = f"that cause fails the {', '.join(failed)} test(s), so it cannot be the unique adequate cause"
        elif text.startswith("More than one"):
            reasons[letter] = f"only {n} candidate(s) pass all four tests, so multiplicity is not supported"
        else:
            reasons[letter] = f"{n} candidate(s) pass all four tests, so the 'none' conclusion is not supported"
    explanation = (
        "Applying the four tests in order gives adequacy flags "
        + ", ".join(f"{c}={a}" for c, a in zip(causes, adequate))
        + ". " + explain_options(options, correct, reasons)
    )
    return {
        "question_text": qtext, "options": options, "correct_option": correct,
        "explanation": explanation,
        "logical_family": "cause-and-effect-exclusivity",
        "structure_key": cfg["structure_key"], "logic_signature": cfg["signature"],
        "verification_method": (
            "independent causal screen over trigger, mechanism, temporal priority and blocking "
            "conditions, followed by an exclusivity count"
        ),
    }


def render_argument(cfg):
    f = cfg["features"]
    topic = cfg["topic"]
    if cfg["label"] == "circular":
        first = "The branch will face a cash shortage" if f["restates"] == "same_predicate" else "Demand will outrun available cash"
        return (
            f"A memo about {topic} concludes that the branch will face a cash shortage. "
            f"Its only stated premise is: '{first}.' No other evidence is offered. "
            "Which evaluation of the reasoning is strongest?"
        )
    if cfg["label"] == "false_dichotomy":
        extra = "and a fourth route is also listed" if f["dichotomy"] == "third_and_fourth_open" else "and the memo itself names that third route"
        return (
            f"A note about {topic} argues that because Plan A was rejected, Plan B must be accepted. "
            f"The same note lists Plan C as an open alternative {extra}. "
            "Which evaluation of the reasoning is strongest?"
        )
    if cfg["label"] == "temporal":
        lag = "one cycle" if cfg["variant"] == "after_one_cycle" else "three cycles"
        return (
            f"A review of {topic} says that the new process caused the backlog because a higher "
            f"backlog was measured {lag} after the process began. The baseline measurement was taken "
            "before the process began and is not compared with any control group. "
            "Which evaluation of the reasoning is strongest?"
        )
    if cfg["label"] == "deductive":
        if f["explicit_rule"] == "if_then_rule":
            rule = "Every file carrying code R must be reviewed."
            premise = "The record under discussion carries code R."
        else:
            rule = "A file is reviewed if and only if it does not carry code R."
            premise = "The record under discussion does not carry code R."
        return (
            f"An instruction about {topic} states: {rule} {premise} "
            "The conclusion drawn is that the file must be reviewed. "
            "Which evaluation of the reasoning is strongest?"
        )
    if cfg["label"] == "hasty":
        sample = "one branch out of 240" if f["sample"] == "one_of_240" else "two branches out of 180"
        return (
            f"A study of {topic} records the error pattern at {sample}, selected because those "
            "branches were the easiest to visit, and concludes that every branch in the network has "
            "the same error pattern. Which evaluation of the reasoning is strongest?"
        )
    confound = "staffing levels" if f["competing"] == "staffing" else "seasonal demand"
    return (
        f"A dashboard about {topic} shows that units with longer queues also recorded more "
        f"complaints, and the memo concludes that longer queues cause complaints. The same dashboard "
        f"notes that {confound} differ sharply between those units but were not controlled. "
        "Which evaluation of the reasoning is strongest?"
    )


def build_argument(cfg):
    qtext = render_argument(cfg)
    features = cfg["features"]
    derived = rubric_label(features)
    assert derived == cfg["label"]
    labels = list(LABEL_TEXT)
    distractors = [x for x in labels if x != derived]
    rot = (cfg["seed"] // 10) % len(distractors)
    chosen = [derived] + distractors[rot:] + distractors[:rot]
    items = [(LABEL_TEXT[k], k == derived) for k in chosen[:5]]
    options, correct = shuffle_options(items, cfg["seed"])
    label_by_text = {LABEL_TEXT[k]: k for k in labels}
    reasons = {}
    for letter in "ABCDE":
        key = label_by_text[options[letter]]
        if letter == correct:
            reasons[letter] = f"the ordered rubric first matches this label for features {features}"
        else:
            reasons[letter] = (
                f"the diagnostic condition for {key} is not present in the stated evidence, so this "
                "evaluation is not the strongest one"
            )
    explanation = (
        "The rubric checks restatement, false dichotomy, temporal reversal, stated-rule deduction, "
        f"sampling and confounding in that order. The recorded features are {features}. "
        + explain_options(options, correct, reasons)
    )
    return {
        "question_text": qtext, "options": options, "correct_option": correct,
        "explanation": explanation,
        "logical_family": "inference-and-argument-evaluation",
        "structure_key": cfg["structure_key"], "logic_signature": cfg["signature"],
        "verification_method": (
            "independent fixed-order rubric over explicitly stated argument features; the first "
            "matched diagnostic label is the derived answer"
        ),
    }


def build_decision(cfg):
    domain, names = cfg["domain"]
    req = ", ".join(f"{QUAL_DESC[c]} ({c})" for c in cfg["required"])
    banned = f"{DISQ_DESC[cfg['banned']]} ({cfg['banned']})"
    order = ", then ".join(CRITERIA_DESC[c] for c in cfg["order"])
    record_lines = []
    for r in cfg["records"]:
        quals = ",".join(r["quals"]) or "none"
        disq = ",".join(r["disq"]) or "none"
        scores = "; ".join(f"{c} {r['scores'][c]}" for c in sorted(CRITERIA_DESC))
        record_lines.append(f"{r['name']}: qualifications {quals}, disqualifiers {disq}, {scores}.")
    qtext = (
        f"One option must be selected from {domain}. Eligibility requires {req}, and an option "
        f"carrying {banned} is ineligible. Among eligible options, choose by {order}. "
        + " ".join(record_lines)
        + " Which one should be selected under these decision rules?"
    )
    items = [(r["name"], i == cfg["winner"]) for i, r in enumerate(cfg["records"])]
    options, correct = shuffle_options(items, cfg["seed"])
    name_to_i = {r["name"]: i for i, r in enumerate(cfg["records"])}
    feasible = []
    for i, r in enumerate(cfg["records"]):
        if all(q in r["quals"] for q in cfg["required"]) and cfg["banned"] not in r["disq"]:
            feasible.append((tuple(r["scores"][c] for c in cfg["order"]), i))
    derived = min(feasible)[1]
    assert name_to_i[options[correct]] == derived
    reasons = {}
    for letter in "ABCDE":
        r = cfg["records"][name_to_i[options[letter]]]
        missing = [q for q in cfg["required"] if q not in r["quals"]]
        score = tuple(r["scores"][c] for c in cfg["order"])
        if letter == correct:
            reasons[letter] = f"it satisfies every eligibility test and has the unique best criterion tuple {score}"
        elif missing or cfg["banned"] in r["disq"]:
            reasons[letter] = (
                f"it fails eligibility: missing {','.join(missing) or 'none'} and carrying the banned "
                f"feature {cfg['banned'] in r['disq']}"
            )
        else:
            reasons[letter] = f"it is eligible but its criterion tuple {score} is worse than {tuple(cfg['records'][derived]['scores'][c] for c in cfg['order'])}"
    explanation = (
        f"{len(feasible)} of 5 options pass the eligibility screen; the ordered criteria are {cfg['order']}. "
        + explain_options(options, correct, reasons)
    )
    return {
        "question_text": qtext, "options": options, "correct_option": correct,
        "explanation": explanation,
        "logical_family": "logical-decision-making",
        "structure_key": cfg["structure_key"], "logic_signature": cfg["signature"],
        "verification_method": (
            "independent constraint screen followed by lexicographic scoring over stated criteria; "
            "the unique eligible minimum is the derived selection"
        ),
    }


def case_statement_text(statement):
    atoms = [(f"{CASE_LABELS[i]} is flagged", f"{CASE_LABELS[i]} is not flagged") for i in range(4)]
    return f_render(statement, atoms)


def build_case(cfg):
    lines = [f"{i+1}. {case_statement_text(s)}." for i, s in enumerate(cfg["statements"])]
    qtext = (
        "A case review covers four files A, B, C and D. Each file is either flagged or clear. "
        "The review note makes these statements: " + " ".join(lines)
        + f" Exactly {cfg['k']} of these statements are true. Which single claim is forced in every "
          "consistent assignment that satisfies the note?"
    )
    forced = cfg["forced"]
    if forced:
        i, value = forced[0]
        correct_text = f"{CASE_LABELS[i]} must be {'flagged' if value else 'not flagged'}."
    else:
        correct_text = "No single file status is forced by the note."
    literal_options = []
    for i in range(4):
        for value in (False, True):
            literal_options.append(f"{CASE_LABELS[i]} must be {'flagged' if value else 'not flagged'}.")
    needed = [x for x in literal_options if x != correct_text]
    others = []
    rot = cfg["seed"] % len(needed)
    others = needed[rot:] + needed[:rot]
    item_texts = [correct_text] + others[:4]
    items = [(t, i == 0) for i, t in enumerate(item_texts)]
    options, correct = shuffle_options(items, cfg["seed"])
    # Independent recomputation of forced claims.
    models = []
    for assignment in all_models(4):
        if sum(f_eval(s, assignment) for s in cfg["statements"]) == cfg["k"]:
            models.append(assignment)
    forced_now = []
    for i in range(4):
        for value in (False, True):
            if all(m[i] == value for m in models):
                forced_now.append((i, value))
    assert forced_now == forced
    reasons = {}
    for letter in "ABCDE":
        claim = options[letter]
        if letter == correct:
            reasons[letter] = (
                f"all {len(models)} consistent assignments agree on this status, so it is the unique forced claim"
            )
        elif claim == "No single file status is forced by the note.":
            reasons[letter] = f"the enumeration does find a forced status across {len(models)} models, so this is false"
        else:
            label = claim.split()[0]
            wanted = "flagged" in claim
            idx = CASE_LABELS.index(label)
            counter_models = [m for m in models if m[idx] != wanted]
            if counter_models:
                counter = counter_models[0]
                reasons[letter] = (
                    f"the consistent assignment {tuple(int(x) for x in counter)} makes file {label} "
                    f"{'clear' if wanted else 'flagged'}, so this status is not forced"
                )
            else:
                reasons[letter] = (
                    f"every consistent assignment gives file {label} the opposite status, so this "
                    "claim is contradicted rather than forced"
                )
    explanation = (
        f"Checking all 2^4 = 16 assignments leaves {len(models)} models in which exactly "
        f"{cfg['k']} statements are true. " + explain_options(options, correct, reasons)
    )
    return {
        "question_text": qtext, "options": options, "correct_option": correct,
        "explanation": explanation,
        "logical_family": "multi-statement-case-analysis",
        "structure_key": cfg["structure_key"], "logic_signature": cfg["signature"],
        "verification_method": (
            "independent truth-table enumeration of 16 assignments with an exact true-statement "
            "count; a claim is selected only if it holds in every model"
        ),
    }


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------

FAMILIES = [
    ("conditional-analytical-deduction", 8, 12, build_conditional, conditional_configs),
    ("statement-and-conclusion-relation", 8, 12, build_statement_conclusion, statement_conclusion_configs),
    ("statement-and-assumption", 8, 12, build_assumption, assumption_configs),
    ("course-of-action-decision-rules", 8, 12, build_course, course_configs),
    ("cause-and-effect-exclusivity", 7, 13, build_cause, cause_configs),
    ("inference-and-argument-evaluation", 7, 13, build_argument, argument_configs),
    ("logical-decision-making", 7, 13, build_decision, decision_configs),
    ("multi-statement-case-analysis", 7, 13, build_case, case_configs),
]


def difficulty_for(exam, family_pos, clerk_count):
    if exam == "banking-clerk":
        return "MEDIUM" if family_pos < 3 else "HARD"
    return "MEDIUM" if family_pos < 2 and clerk_count == 8 else "HARD"


def main():
    corpus = load_corpus()
    print("CORPUS", len(corpus.exact), "existing question texts")
    rows = []
    counters = {"banking-clerk": 0, "banking-po": 0}
    used_keys, used_sigs = set(), set()
    for family_name, clerk_count, po_count, builder, config_fn in FAMILIES:
        configs = config_fn(20)
        assert [q["logical_family"] for q in [builder(c) for c in configs[:1]]] == [family_name]
        for pos, cfg in enumerate(configs):
            exam = "banking-clerk" if pos < clerk_count else "banking-po"
            question = builder(cfg)
            assert question["logical_family"] == family_name
            key, sig = question["structure_key"], question["logic_signature"]
            if key in used_keys:
                raise RuntimeError(f"duplicate structure_key {key}")
            if sig in used_sigs:
                raise RuntimeError(f"duplicate logic_signature {sig}")
            sid = f"b6-ch31-{exam}-{counters[exam] + 1:04d}"
            corpus.check(question["question_text"], sid)
            used_keys.add(key)
            used_sigs.add(sig)
            counters[exam] += 1
            rows.append(make_row(
                chapter_no=CHAPTER_NO,
                exam=exam,
                index=counters[exam],
                question_text=question["question_text"],
                options=question["options"],
                correct_option=question["correct_option"],
                explanation=question["explanation"],
                difficulty=difficulty_for(exam, pos, clerk_count),
                logical_family=question["logical_family"],
                structure_key=key,
                logic_signature=sig,
                verification_method=question["verification_method"],
                independent_key=question["correct_option"],
                unique_solution=True,
                source_file="pyq_sources_28_31.json",
                pattern_source_files=["pyq_sources_28_31.json"],
            ))
    out = write_dataset(CHAPTER_NO, rows)
    print("FAMILIES", len({r["source_meta"]["logical_family"] for r in rows}))
    print("DIFFICULTY", dict(Counter(r["difficulty"] for r in rows)))
    print("BY EXAM", {e: dict(Counter(r["difficulty"] for r in rows if r["exam_slug"] == e)) for e in counters})
    print("UNIQUE KEYS", len(used_keys), "UNIQUE SIGNATURES", len(used_sigs))
    print("SHA256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
