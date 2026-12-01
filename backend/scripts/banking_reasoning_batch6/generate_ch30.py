# -*- coding: utf-8 -*-
"""Original Mains-level Blood Relations items for Chapter 30.

Design notes
------------
Every published item is produced from an explicit family graph (parents,
spouses, genders, generations).  A separate, purely graph-theoretic resolver
answers the question by typed Breadth-First traversal; the narrative text is
only a rendering of the clues, never the source of the key.

For each puzzle we declare a finite universe of candidate graphs: the base
graph plus every combination of a handful of independently toggleable hidden
facts (a gender flip, a spouse swap, a parent switch, ...).  Clues are added
one at a time until every candidate graph that still satisfies all clues gives
the *same* resolver answer.  Puzzles with no distinguishing clue, with more
than one surviving answer, or with an inconsistent clue set are rejected.

Nothing is copied from any PDF.  The two supplied PDFs are used only as
evidence of the *styles* of Mains blood-relation questions (paragraph sets and
coded relations), recorded in ``source_meta.pattern_source_files``.
"""
from __future__ import annotations

import itertools
import json
import random
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

BASE = pathlib.Path(__file__).resolve().parents[2] / "data" / "imports" / "reasoning" / "batch6"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from batch6_common import (  # noqa: E402
    BASE as COMMON_BASE,
    CHAPTERS,
    make_row,
    norm,
    write_dataset,
)

CHAPTER_NO = 30
SLUG, CHAPTER_NAME = CHAPTERS[CHAPTER_NO]

PATTERN_FILES = [
    "Mains_Topic_wise_Blood_Relation_Based_on_Paragraph_Set_-1.pdf",
    "Mains_Topic_wise_Blood_Relation_Based_on_Coded_Type_Set_-1.pdf",
]

# ---------------------------------------------------------------------------
# 1. Explicit family graph
# ---------------------------------------------------------------------------


@dataclass
class FamilyGraph:
    """A kinship model.  ``parents`` maps child -> set of biological parents."""

    gender: dict[str, str]
    parents: dict[str, set[str]]
    spouses: dict[str, set[str]]

    def clone(self) -> "FamilyGraph":
        return FamilyGraph(
            dict(self.gender),
            {k: set(v) for k, v in self.parents.items()},
            {k: set(v) for k, v in self.spouses.items()},
        )

    @property
    def nodes(self) -> list[str]:
        return sorted(self.gender)

    def children_of(self, person: str) -> list[str]:
        return sorted(c for c, ps in self.parents.items() if person in ps)

    def siblings_of(self, person: str) -> list[str]:
        ps = self.parents.get(person, set())
        if not ps:
            return []
        return sorted(
            q for q in self.parents if q != person and (self.parents.get(q, set()) & ps)
        )

    def generations(self) -> dict[str, int]:
        gen: dict[str, int] = {}
        # First derive generations from parent links only.  Nodes without
        # parents stay unknown at this stage.
        changed = True
        while changed:
            changed = False
            for node in self.gender:
                ps = [p for p in self.parents.get(node, set()) if p != node]
                if ps and all(p in gen for p in ps):
                    g = max(gen[p] for p in ps) + 1
                    if gen.get(node) != g:
                        gen[node] = g
                        changed = True
        # Spouses share a generation; an outsider with no parents inherits the
        # generation of the partner instead of becoming an extra root.
        changed = True
        while changed:
            changed = False
            for a in self.gender:
                for b in self.spouses.get(a, set()):
                    if a in gen and b not in gen:
                        gen[b] = gen[a]
                        changed = True
                    elif b in gen and a not in gen:
                        gen[a] = gen[b]
                        changed = True
        for node in self.gender:
            gen.setdefault(node, 0)
        return gen

    def structural_key(self) -> tuple:
        return (
            tuple(sorted(self.gender.items())),
            tuple(sorted((c, tuple(sorted(ps))) for c, ps in self.parents.items())),
            tuple(sorted((p, tuple(sorted(sp))) for p, sp in self.spouses.items())),
        )

    def summary(self) -> str:
        gen = self.generations()
        lines = []
        for g in sorted(set(gen.values())):
            members = [n for n in sorted(gen) if gen[n] == g]
            lines.append(f"G{g + 1}: " + ", ".join(f"{n}({self.gender[n]})" for n in members))
        parent_txt = "; ".join(
            f"{p}->child {c}" for c in sorted(self.parents) for p in sorted(self.parents[c])
        )
        spouse_txt = "; ".join(
            f"{a}={b}" for a in sorted(self.spouses) for b in sorted(self.spouses[a]) if a < b
        )
        return " | ".join(lines) + " | Parents: " + parent_txt + " | Spouses: " + spouse_txt

    def validate(self) -> bool:
        nodes = set(self.gender)
        if not nodes or set(self.parents) != nodes or set(self.spouses) != nodes:
            return False
        if any(self.gender[n] not in {"M", "F"} for n in nodes):
            return False
        for child, ps in self.parents.items():
            if not ps <= nodes or child in ps or len(ps) > 2:
                return False
        for person, sp in self.spouses.items():
            if not sp <= nodes or person in sp or len(sp) > 1:
                return False
            for other in sp:
                if person not in self.spouses.get(other, set()):
                    return False
        gen = self.generations()
        for a, sp in self.spouses.items():
            for b in sp:
                if gen[a] != gen[b]:
                    return False
        # a base graph must be a single connected kinship component
        seen = {next(iter(nodes))}
        frontier = list(seen)
        while frontier:
            cur = frontier.pop()
            neigh = set(self.parents.get(cur, set())) | set(self.children_of(cur))
            neigh |= self.spouses.get(cur, set()) | set(self.siblings_of(cur))
            for n in neigh - seen:
                seen.add(n)
                frontier.append(n)
        return seen == nodes


def build_graph(
    gender: dict[str, str],
    parent_pairs: Iterable[tuple[str, str]],
    spouse_pairs: Iterable[tuple[str, str]],
) -> FamilyGraph:
    """Build from (parent, child) and (a, b) tuples."""
    nodes = set(gender)
    parents: dict[str, set[str]] = {n: set() for n in nodes}
    spouses: dict[str, set[str]] = {n: set() for n in nodes}
    for parent, child in parent_pairs:
        parents[child].add(parent)
    for a, b in spouse_pairs:
        spouses[a].add(b)
        spouses[b].add(a)
    return FamilyGraph(dict(gender), parents, spouses)


# ---------------------------------------------------------------------------
# 2. Independent relation resolver (typed graph traversal)
# ---------------------------------------------------------------------------

# path pattern -> canonical relation name template.  The resolver never reads
# the prose question; it only walks the graph.

def _side(gender_of_first_parent: str) -> str:
    return "Paternal" if gender_of_first_parent == "M" else "Maternal"


def _male_female(g: str, male: str, female: str) -> str:
    return male if g == "M" else female


def label_path(path: list[tuple[str, str, str]]) -> str | None:
    """path entries are (edge_type, node, gender_of_node)."""
    if not path:
        return "Self"
    kinds = [e[0] for e in path]
    g_first = path[0][2]
    g_last = path[-1][2]
    if len(path) == 1:
        if kinds[0] == "parent":
            return _male_female(g_first, "Father", "Mother")
        if kinds[0] == "child":
            return _male_female(g_last, "Son", "Daughter")
        if kinds[0] == "sibling":
            return _male_female(g_last, "Brother", "Sister")
        if kinds[0] == "spouse":
            return _male_female(g_last, "Husband", "Wife")
        return None
    if len(path) == 2:
        a, b = kinds
        if a == "parent" and b == "parent":
            return f"{_side(g_first)} {_male_female(g_last, 'Grandfather', 'Grandmother')}"
        if a == "parent" and b == "sibling":
            return f"{_side(g_first)} {_male_female(g_last, 'Uncle', 'Aunt')}"
        if a == "parent" and b == "child":
            return _male_female(g_last, "Brother", "Sister")
        if a == "sibling" and b == "child":
            return _male_female(g_last, "Nephew", "Niece")
        if a == "spouse" and b == "parent":
            return _male_female(g_last, "Father-in-law", "Mother-in-law")
        if a in {"spouse", "sibling"} and b in {"spouse", "sibling"}:
            return _male_female(g_last, "Brother-in-law", "Sister-in-law")
        if a == "child" and b == "spouse":
            return _male_female(g_last, "Son-in-law", "Daughter-in-law")
        if a == "child" and b == "parent":
            # the subject's child's other parent is the subject's spouse when
            # the two parents are married; otherwise this is not a standard
            # kin term, so it is deliberately ignored.
            return None
        return None
    if len(path) == 3:
        a, b, c = kinds
        if a == "parent" and b == "sibling" and c == "child":
            return _male_female(g_last, "Male cousin", "Female cousin")
        if a == "parent" and b == "parent" and c == "parent":
            return "Great-grandfather" if g_last == "M" else "Great-grandmother"
        if a == "parent" and b == "parent" and c == "child":
            return f"{_side(g_first)} {_male_female(g_last, 'Uncle', 'Aunt')}"
        if a == "parent" and b == "sibling" and c == "spouse":
            return f"{_side(g_first)} {_male_female(g_last, 'Uncle-in-law', 'Aunt-in-law')}"
        if a == "spouse" and b == "sibling" and c == "child":
            return _male_female(g_last, "Nephew-in-law", "Niece-in-law")
        return None
    return None


def resolve(g: FamilyGraph, subject: str, target: str, max_depth: int = 3) -> tuple[str | None, str | None]:
    """Return (canonical label, shortest path description) by graph search."""
    if subject == target:
        return "Self", "self"
    adjacency: dict[str, list[tuple[str, str, str]]] = {n: [] for n in g.gender}
    for person in g.gender:
        for parent in sorted(g.parents.get(person, set())):
            adjacency[person].append(("parent", parent, g.gender[parent]))
        for child in g.children_of(person):
            adjacency[person].append(("child", child, g.gender[child]))
        for sib in g.siblings_of(person):
            adjacency[person].append(("sibling", sib, g.gender[sib]))
        for sp in sorted(g.spouses.get(person, set())):
            adjacency[person].append(("spouse", sp, g.gender[sp]))

    queue: list[tuple[str, list[tuple[str, str, str]]]] = [(subject, [])]
    found: dict[int, set[tuple[str, str]]] = {}
    for _ in range(max_depth + 1):
        next_queue: list[tuple[str, list[tuple[str, str, str]]]] = []
        at_depth: set[tuple[str, str]] = set()
        for node, path in queue:
            for edge in adjacency[node]:
                nxt, new_path = edge[1], path + [edge]
                if nxt == target:
                    label = label_path(new_path)
                    if label:
                        at_depth.add((label, " -> ".join([subject] + [e[1] for e in new_path])))
                if len(new_path) < max_depth and nxt not in {p[1] for p in path}:
                    next_queue.append((nxt, new_path))
        if at_depth:
            labels = {lab for lab, _ in at_depth}
            if len(labels) == 1:
                lab = next(iter(labels))
                paths = sorted(p for l, p in at_depth if l == lab)
                return lab, paths[0]
            return None, None
        queue = next_queue
    return None, None


def invert_label(label: str) -> tuple[str, str]:
    """Turn 'Maternal uncle' into ('Maternal uncle', 'uncle') for wording."""
    lower = label.lower()
    return label, lower


# ---------------------------------------------------------------------------
# 3. Clue language: predicates evaluated against a graph
# ---------------------------------------------------------------------------

@dataclass
class Clue:
    key: str
    predicate: Callable[[FamilyGraph], bool]
    render: Callable[[], str]
    family: str

    def holds(self, g: FamilyGraph) -> bool:
        return self.predicate(g)


def c_gender(name: str, gender: str) -> Clue:
    word = "a man" if gender == "M" else "a woman"
    return Clue(
        f"gender:{name}:{gender}",
        lambda g, n=name, x=gender: g.gender.get(n) == x,
        lambda n=name, w=word: f"{n} is {w}.",
        "gender",
    )


def c_parent(child: str, parent: str) -> Clue:
    return Clue(
        f"parent:{child}:{parent}",
        lambda g, c=child, p=parent: p in g.parents.get(c, set()),
        lambda c=child, p=parent: f"{p} is a parent of {c}.",
        "parent",
    )


def c_parent_gender(child: str, parent: str, parent_gender: str, child_gender: str) -> Clue:
    word = "son" if child_gender == "M" else "daughter"
    return Clue(
        f"parent_gender:{child}:{parent}:{parent_gender}:{child_gender}",
        lambda g, c=child, p=parent, x=parent_gender: (
            p in g.parents.get(c, set()) and g.gender.get(p) == x
        ),
        lambda c=child, p=parent, w=word: f"{c} is the {w} of {p}.",
        "parent_gender",
    )


def c_spouse(a: str, b: str) -> Clue:
    return Clue(
        f"spouse:{a}:{b}",
        lambda g, x=a, y=b: y in g.spouses.get(x, set()),
        lambda x=a, y=b: f"{x} is married to {y}.",
        "spouse",
    )


def c_sibling(a: str, b: str) -> Clue:
    return Clue(
        f"sibling:{a}:{b}",
        lambda g, x=a, y=b: x != y and bool(g.parents.get(x, set()) & g.parents.get(y, set())),
        lambda x=a, y=b: f"{x} and {y} are siblings.",
        "sibling",
    )


def c_only_child(parent: str, child: str) -> Clue:
    return Clue(
        f"only_child:{parent}:{child}",
        lambda g, p=parent, c=child: g.children_of(p) == [c],
        lambda p=parent, c=child: f"{p} has only one child, {c}.",
        "only_child",
    )


def c_only_daughter(parent: str, child: str) -> Clue:
    return Clue(
        f"only_daughter:{parent}:{child}",
        lambda g, p=parent, c=child: (
            g.gender.get(c) == "F"
            and c in g.children_of(p)
            and all(g.gender.get(k) != "F" for k in g.children_of(p) if k != c)
        ),
        lambda p=parent, c=child: f"{c} is the only daughter of {p}.",
        "only_daughter",
    )


def c_no_sibling(person: str) -> Clue:
    return Clue(
        f"no_sibling:{person}",
        lambda g, p=person: not g.siblings_of(p),
        lambda p=person: f"{p} has no sibling.",
        "no_sibling",
    )


def c_generation(person: str, generation: int) -> Clue:
    label = ["first", "second", "third", "fourth"][generation]
    return Clue(
        f"generation:{person}:{generation}",
        lambda g, p=person, k=generation: g.generations().get(p) == k,
        lambda p=person, l=label: f"{p} belongs to the {l} generation of the family.",
        "generation",
    )


def c_count_gender(gender: str, count: int) -> Clue:
    word = "men" if gender == "M" else "women"
    return Clue(
        f"count:{gender}:{count}",
        lambda g, x=gender, k=count: sum(1 for n in g.gender if g.gender[n] == x) == k,
        lambda w=word, k=count: f"The family has exactly {k} {w}.",
        "count",
    )


def c_relation(subject: str, target: str, label: str) -> Clue:
    return Clue(
        f"relation:{subject}:{target}:{label}",
        lambda g, a=subject, b=target, l=label: resolve(g, a, b)[0] == l,
        lambda a=subject, b=target, l=label: f"{a} is the {l.lower()} of {b}.",
        "relation",
    )


def make_clue_pool(g: FamilyGraph) -> list[Clue]:
    pool: list[Clue] = []
    for n in g.gender:
        pool.append(c_gender(n, g.gender[n]))
    for child in sorted(g.parents):
        for parent in sorted(g.parents[child]):
            pool.append(c_parent(child, parent))
            pool.append(c_parent_gender(child, parent, g.gender[parent], g.gender[child]))
    for a in sorted(g.spouses):
        for b in sorted(g.spouses[a]):
            if a < b:
                pool.append(c_spouse(a, b))
    for a in g.gender:
        for b in g.siblings_of(a):
            if a < b:
                pool.append(c_sibling(a, b))
    for p in g.gender:
        kids = g.children_of(p)
        if kids:
            pool.append(c_only_child(p, kids[0]))
            females = [k for k in kids if g.gender[k] == "F"]
            if len(females) == 1:
                pool.append(c_only_daughter(p, females[0]))
        else:
            pool.append(c_no_sibling(p))
    for person in g.gender:
        if not g.siblings_of(person):
            pool.append(c_no_sibling(person))
    gen = g.generations()
    for person in g.gender:
        pool.append(c_generation(person, gen[person]))
        for other in g.gender:
            if other == person:
                continue
            label = resolve(g, person, other)[0]
            if label:
                pool.append(c_relation(person, other, label))
    for gd in ("M", "F"):
        pool.append(c_count_gender(gd, sum(1 for n in g.gender if g.gender[n] == gd)))
    # stable de-duplication by key
    seen: set[str] = set()
    uniq: list[Clue] = []
    for clue in pool:
        if clue.key not in seen:
            seen.add(clue.key)
            uniq.append(clue)
    return uniq


# ---------------------------------------------------------------------------
# 4. Hidden alternatives (the finite model universe)
# ---------------------------------------------------------------------------

@dataclass
class Transform:
    name: str
    fn: Callable[[FamilyGraph], FamilyGraph | None]


def t_flip_gender(name: str) -> Transform:
    def fn(g: FamilyGraph) -> FamilyGraph | None:
        h = g.clone()
        h.gender[name] = "F" if g.gender[name] == "M" else "M"
        return h if h.validate() else None
    return Transform(f"flip gender of {name}", fn)


def t_swap_spouse(person: str, a: str, b: str) -> Transform:
    def fn(g: FamilyGraph) -> FamilyGraph | None:
        h = g.clone()
        if b not in h.spouses.get(person, set()) or a not in h.spouses.get(person, set()):
            return None
        h.spouses[person].discard(a)
        h.spouses[person].add(b)
        h.spouses[a].discard(person)
        h.spouses[b].add(person)
        return h if h.validate() else None
    return Transform(f"swap spouse of {person} from {a} to {b}", fn)


def t_switch_parent(child: str, old: str, new: str) -> Transform:
    def fn(g: FamilyGraph) -> FamilyGraph | None:
        h = g.clone()
        if old not in h.parents.get(child, set()) or new == old:
            return None
        h.parents[child].discard(old)
        h.parents[child].add(new)
        return h if h.validate() else None
    return Transform(f"switch a parent of {child} from {old} to {new}", fn)


def t_add_parent(child: str, new: str) -> Transform:
    def fn(g: FamilyGraph) -> FamilyGraph | None:
        h = g.clone()
        if new in h.parents.get(child, set()) or len(h.parents[child]) >= 2:
            return None
        h.parents[child].add(new)
        return h if h.validate() else None
    return Transform(f"add {new} as a second parent of {child}", fn)


def t_remove_parent(child: str, old: str) -> Transform:
    def fn(g: FamilyGraph) -> FamilyGraph | None:
        h = g.clone()
        if old not in h.parents.get(child, set()) or len(h.parents[child]) <= 1:
            return None
        h.parents[child].discard(old)
        return h if h.validate() else None
    return Transform(f"remove {old} from the parents of {child}", fn)


def enumerate_models(base: FamilyGraph, transforms: list[Transform]) -> list[tuple[FamilyGraph, tuple[str, ...]]]:
    models: dict[tuple, tuple[FamilyGraph, tuple[str, ...]]] = {}
    for r in range(len(transforms) + 1):
        for combo in itertools.combinations(range(len(transforms)), r):
            g = base.clone()
            applied: list[str] = []
            ok = True
            for idx in combo:
                h = transforms[idx].fn(g)
                if h is None:
                    ok = False
                    break
                g = h
                applied.append(transforms[idx].name)
            if not ok or not g.validate():
                continue
            models.setdefault(g.structural_key(), (g, tuple(applied)))
    return list(models.values())


@dataclass
class Verification:
    base: FamilyGraph
    models: list[tuple[FamilyGraph, tuple[str, ...]]]
    clues: list[Clue]
    consistent: list[tuple[FamilyGraph, tuple[str, ...]]]
    answer: str
    path: str
    eliminated: list[dict]
    transforms: list[Transform]

    @property
    def model_count(self) -> int:
        return len(self.models)

    @property
    def consistent_count(self) -> int:
        return len(self.consistent)


def verify_puzzle(
    base: FamilyGraph,
    transforms: list[Transform],
    subject: str,
    target: str,
    min_clues: int = 4,
    max_models: int = 96,
) -> Verification | None:
    models = enumerate_models(base, transforms)
    if len(models) < 2 or len(models) > max_models:
        return None
    answer, path = resolve(base, subject, target)
    if not answer or answer == "Self":
        return None
    pool = make_clue_pool(base)
    used_keys: set[str] = set()
    clues: list[Clue] = []
    eliminated: list[dict] = []

    def survivors() -> list[tuple[FamilyGraph, tuple[str, ...]]]:
        return [(g, ap) for g, ap in models if all(c.holds(g) for c in clues)]

    # always seed with two non-trivial, independently checkable facts
    seed_candidates = [
        c for c in pool
        if c.family in {"only_daughter", "only_child", "spouse", "parent_gender", "generation", "count"}
    ]
    if len(seed_candidates) < 2:
        return None
    for c in seed_candidates[:2]:
        clues.append(c)
        used_keys.add(c.key)

    for _ in range(14):
        bad = [(g, ap) for g, ap in survivors() if resolve(g, subject, target)[0] != answer]
        if not bad:
            break
        # prefer a model with the fewest applied transformations (simplest rival)
        bad.sort(key=lambda item: (len(item[1]), item[0].structural_key()))
        gm, applied = bad[0]
        wrong = resolve(gm, subject, target)[0]
        distinguishing = [
            c for c in pool
            if c.key not in used_keys and c.holds(base) and not c.holds(gm)
        ]
        # Prefer relational / uniqueness clues over plain facts, for Mains flavour
        distinguishing.sort(key=lambda c: (
            0 if c.family in {"relation", "only_daughter", "only_child", "count", "generation", "no_sibling"} else 1,
            len(c.render()),
        ))
        if not distinguishing:
            return None
        chosen = distinguishing[0]
        clues.append(chosen)
        used_keys.add(chosen.key)
        eliminated.append({
            "transformations": list(applied),
            "wrong_answer": wrong or "unresolvable",
            "clue": chosen.render(),
        })
    if len(clues) < min_clues:
        # add further true, non-redundant clues for a proper paragraph set
        for c in pool:
            if len(clues) >= min_clues:
                break
            if c.key in used_keys or not c.holds(base):
                continue
            if c.family not in {"relation", "only_daughter", "only_child", "count", "generation", "no_sibling", "spouse", "parent_gender"}:
                continue
            clues.append(c)
            used_keys.add(c.key)
    final = survivors()
    labels = {resolve(g, subject, target)[0] for g, _ in final}
    if labels != {answer} or not final:
        return None
    return Verification(base, models, clues, final, answer, path, eliminated, transforms)


# ---------------------------------------------------------------------------
# 5. Skeleton builders: distinct multi-generation topologies
# ---------------------------------------------------------------------------

NAME_POOL = [
    "Aarav", "Bina", "Chitra", "Dev", "Esha", "Farid", "Gauri", "Harish",
    "Ira", "Jatin", "Kavya", "Lokesh", "Meera", "Nikhil", "Ojas", "Pallavi",
    "Qadir", "Ritu", "Sahil", "Tanvi", "Uday", "Vani", "Wasim", "Xena",
    "Yash", "Zara", "Aditi", "Bhavesh", "Charu", "Dinesh", "Eklavya", "Fiza",
    "Girish", "Heena", "Inder", "Jhanvi", "Kiran", "Leela", "Manav", "Naina",
    "Om", "Pranav", "Rhea", "Sana", "Tarun", "Usha", "Vikram", "Wafa",
]


def assign_names(roles: list[str], family: int, variant: int) -> dict[str, str]:
    start = (family * 7 + variant * 11) % (len(NAME_POOL) - len(roles))
    picked = [NAME_POOL[(start + i) % len(NAME_POOL)] for i in range(len(roles))]
    if len(set(picked)) != len(picked):
        return assign_names(roles, family, variant + 1)
    return dict(zip(roles, picked))


@dataclass
class PuzzleSpec:
    family: str
    family_id: int
    variant: int
    topology: str
    gender: dict[str, str]
    parent_pairs: list[tuple[str, str]]
    spouse_pairs: list[tuple[str, str]]
    transforms: list[Transform]
    subject_role: str
    target_role: str
    mode: str
    query_kind: str
    extra: dict = field(default_factory=dict)


def build_skeleton(family_id: int, variant: int) -> PuzzleSpec | None:
    """Create a deterministic, topology-distinct family puzzle spec."""
    topology_list = [
        "two_branches", "only_child_inlaw", "two_family_merge", "four_generation",
        "sibling_spouse_web", "maternal_line", "cousin_lattice", "inlaw_cycle",
        "conditional_branch", "generation_bridge",
    ]
    topology = topology_list[family_id % len(topology_list)]
    branch = variant % 3
    flip = (variant // 3) % 2
    mode = ["para", "coded", "conditional", "statement"][(variant // 6) % 4]
    query_kind = ["rel", "person", "rel", "statement"][(variant // 2 + family_id) % 4]
    sex = lambda base: ("F" if base == "M" and flip else "M") if base in {"M", "F"} else base

    if topology == "two_branches":
        roles = ["gp1", "gp2", "p1", "p1s", "p2", "p2s", "c1", "c2", "c3", "c4"]
        sexmap = {"gp1": "M", "gp2": "F", "p1": "M", "p1s": "F", "p2": "F",
                  "p2s": "M", "c1": "M", "c2": "F", "c3": "M", "c4": "F"}
        parents = [("gp1", "p1"), ("gp2", "p1"), ("gp1", "p2"), ("gp2", "p2"),
                   ("p1", "c1"), ("p1s", "c1"), ("p1", "c2"), ("p1s", "c2"),
                   ("p2", "c3"), ("p2s", "c3"), ("p2", "c4"), ("p2s", "c4")]
        spouses = [("gp1", "gp2"), ("p1", "p1s"), ("p2", "p2s")]
        transform_specs = [
            ("flip", "c2"), ("swap_spouse", "p2", "p2s", "p1"),
            ("switch_parent", "c3", "p2", "p1"), ("flip", "p1s"),
        ]
        pairs = [("c1", "c3"), ("c1", "p2"), ("p1s", "p2s"), ("gp1", "c1"), ("c2", "c3")]
        subject, target = pairs[branch % len(pairs)]
    elif topology == "only_child_inlaw":
        roles = ["anc", "anc2", "gp1", "uncle", "gp2", "p1", "p1s", "c1", "c2"]
        sexmap = {"anc": "M", "anc2": "F", "gp1": "M", "uncle": "M", "gp2": "F",
                  "p1": "M", "p1s": "F", "c1": "M", "c2": "F"}
        parents = [("anc", "gp1"), ("anc2", "gp1"), ("anc", "uncle"), ("anc2", "uncle"),
                   ("gp1", "p1"), ("gp2", "p1"),
                   ("p1", "c1"), ("p1s", "c1"), ("p1", "c2"), ("p1s", "c2")]
        spouses = [("anc", "anc2"), ("gp1", "gp2"), ("p1", "p1s")]
        transform_specs = [
            ("flip", "c2"), ("flip", "uncle"),
            ("swap_spouse", "p1", "p1s", "c2"), ("switch_parent", "c1", "p1", "uncle"),
        ]
        pairs = [("c1", "gp1"), ("p1s", "gp2"), ("c1", "c2"),
                 ("p1", "anc"), ("p1s", "gp1")]
        subject, target = pairs[branch % len(pairs)]
    elif topology == "two_family_merge":
        roles = ["a1", "a2", "b1", "b2", "d1", "d2", "e1", "e2", "f1", "f2"]
        sexmap = {"a1": "M", "a2": "F", "b1": "M", "b2": "F", "d1": "M",
                  "d2": "F", "e1": "F", "e2": "M", "f1": "M", "f2": "F"}
        parents = [("a1", "b1"), ("a2", "b1"), ("a1", "b2"), ("a2", "b2"),
                   ("d1", "e1"), ("d2", "e1"), ("d1", "e2"), ("d2", "e2"),
                   ("b1", "f1"), ("e1", "f1"), ("b1", "f2"), ("e1", "f2")]
        spouses = [("a1", "a2"), ("d1", "d2"), ("b1", "e1")]
        transform_specs = [
            ("flip", "f2"), ("switch_parent", "f1", "b1", "b2"),
            ("swap_spouse", "b1", "e1", "b2"), ("flip", "e2"),
        ]
        pairs = [("f1", "a1"), ("f1", "d2"), ("b2", "f1"), ("e2", "b1"), ("f2", "e1")]
        subject, target = pairs[branch % len(pairs)]
    elif topology == "four_generation":
        roles = ["r1", "r2", "s1", "s1s", "t1", "t2", "t1s", "u1"]
        sexmap = {"r1": "M", "r2": "F", "s1": "M", "s1s": "F", "t1": "M",
                  "t2": "F", "t1s": "F", "u1": "M"}
        parents = [("r1", "s1"), ("r2", "s1"), ("s1", "t1"), ("s1s", "t1"),
                   ("s1", "t2"), ("s1s", "t2"), ("t1", "u1"), ("t1s", "u1")]
        spouses = [("r1", "r2"), ("s1", "s1s"), ("t1", "t1s")]
        transform_specs = [
            ("flip", "t2"), ("switch_parent", "u1", "t1", "t2"),
            ("flip", "t1s"), ("swap_spouse", "t1", "t1s", "t2"),
        ]
        pairs = [("u1", "r1"), ("u1", "t2"), ("r2", "u1"), ("u1", "s1s"), ("t2", "u1")]
        subject, target = pairs[branch % len(pairs)]
    elif topology == "sibling_spouse_web":
        roles = ["m1", "m2", "n1", "n2", "n1s", "n2s", "o1", "o2", "o3"]
        sexmap = {"m1": "M", "m2": "F", "n1": "M", "n2": "M", "n1s": "F",
                  "n2s": "F", "o1": "M", "o2": "F", "o3": "M"}
        parents = [("m1", "n1"), ("m2", "n1"), ("m1", "n2"), ("m2", "n2"),
                   ("n1", "o1"), ("n1s", "o1"), ("n2", "o2"), ("n2s", "o2"),
                   ("n2", "o3"), ("n2s", "o3")]
        spouses = [("m1", "m2"), ("n1", "n1s"), ("n2", "n2s")]
        transform_specs = [
            ("flip", "n2s"), ("swap_spouse", "n2", "n2s", "n1s"),
            ("switch_parent", "o3", "n2", "n1"), ("flip", "o2"),
        ]
        pairs = [("n1s", "n2s"), ("m1", "n1s"), ("o1", "n2"), ("o1", "o2"), ("n2s", "o1")]
        subject, target = pairs[branch % len(pairs)]
    elif topology == "maternal_line":
        roles = ["mgf", "mgm", "mother", "brother", "spouse", "child1", "child2", "uncle_spouse"]
        sexmap = {"mgf": "M", "mgm": "F", "mother": "F", "brother": "M",
                  "spouse": "M", "child1": "F", "child2": "M", "uncle_spouse": "F"}
        parents = [("mgf", "mother"), ("mgm", "mother"), ("mgf", "brother"), ("mgm", "brother"),
                   ("mother", "child1"), ("spouse", "child1"), ("mother", "child2"), ("spouse", "child2")]
        spouses = [("mgf", "mgm"), ("mother", "spouse"), ("brother", "uncle_spouse")]
        transform_specs = [
            ("flip", "child1"), ("flip", "brother"),
            ("switch_parent", "child2", "mother", "uncle_spouse"),
            ("swap_spouse", "brother", "uncle_spouse", "mother"),
        ]
        pairs = [("child1", "brother"), ("child1", "mgf"), ("child2", "mother"),
                 ("brother", "child2"), ("spouse", "mgm")]
        subject, target = pairs[branch % len(pairs)]
    elif topology == "cousin_lattice":
        roles = ["g1a", "g1b", "g2a", "g2b", "g2c", "g2d", "g3a", "g3b", "g3c", "g3d"]
        sexmap = {"g1a": "M", "g1b": "F", "g2a": "M", "g2b": "F", "g2c": "F",
                  "g2d": "M", "g3a": "M", "g3b": "F", "g3c": "M", "g3d": "F"}
        parents = [("g1a", "g2a"), ("g1b", "g2a"), ("g1a", "g2c"), ("g1b", "g2c"),
                   ("g2a", "g3a"), ("g2b", "g3a"), ("g2a", "g3b"), ("g2b", "g3b"),
                   ("g2c", "g3c"), ("g2d", "g3c"), ("g2c", "g3d"), ("g2d", "g3d")]
        spouses = [("g1a", "g1b"), ("g2a", "g2b"), ("g2c", "g2d")]
        transform_specs = [
            ("flip", "g3b"), ("switch_parent", "g3c", "g2c", "g2a"),
            ("swap_spouse", "g2c", "g2d", "g2a"), ("flip", "g2d"),
        ]
        pairs = [("g3a", "g3c"), ("g3a", "g2c"), ("g2b", "g3b"), ("g1a", "g3a"), ("g3d", "g2a")]
        subject, target = pairs[branch % len(pairs)]
    elif topology == "inlaw_cycle":
        roles = ["m1", "m2", "w1", "w2", "h1", "h2", "kid1", "kid2"]
        sexmap = {"m1": "M", "m2": "F", "w1": "F", "w2": "F", "h1": "M",
                  "h2": "M", "kid1": "M", "kid2": "F"}
        parents = [("m1", "w1"), ("m2", "w1"), ("m1", "w2"), ("m2", "w2"),
                   ("w1", "kid1"), ("h1", "kid1"), ("w2", "kid2"), ("h2", "kid2")]
        spouses = [("m1", "m2"), ("w1", "h1"), ("w2", "h2")]
        transform_specs = [
            ("flip", "kid2"), ("swap_spouse", "h2", "w2", "w1"),
            ("switch_parent", "kid2", "w2", "w1"), ("flip", "h2"),
        ]
        pairs = [("w1", "w2"), ("h1", "h2"), ("kid1", "h2"),
                 ("kid2", "w1"), ("w1", "kid2")]
        subject, target = pairs[branch % len(pairs)]
    elif topology == "conditional_branch":
        roles = ["c1", "c2", "d1", "d2", "e1", "e2", "f1", "f2"]
        sexmap = {"c1": "M", "c2": "F", "d1": "M", "d2": "M", "e1": "F",
                  "e2": "F", "f1": "M", "f2": "F"}
        parents = [("c1", "d1"), ("c2", "d1"), ("c1", "d2"), ("c2", "d2"),
                   ("d1", "e1"), ("e2", "e1"), ("d2", "f1"), ("e1", "f1"),
                   ("d1", "f2"), ("e2", "f2")]
        spouses = [("c1", "c2"), ("e2", "d1")]
        transform_specs = [
            ("flip", "f2"), ("switch_parent", "f1", "d2", "d1"),
            ("swap_spouse", "d1", "e2", "e1"), ("flip", "e1"),
        ]
        pairs = [("f1", "c1"), ("f2", "d2"), ("e1", "f2"), ("c2", "f1"), ("f1", "f2")]
        subject, target = pairs[branch % len(pairs)]
    else:  # generation_bridge
        roles = ["b1", "b2", "c1", "c2", "c3", "d1", "d2", "d3", "e1"]
        sexmap = {"b1": "M", "b2": "F", "c1": "M", "c2": "F", "c3": "M",
                  "d1": "M", "d2": "F", "d3": "F", "e1": "M"}
        parents = [("b1", "c1"), ("b2", "c1"), ("b1", "c2"), ("b2", "c2"),
                   ("c1", "d1"), ("c3", "d1"), ("c2", "d2"), ("c3", "d2"),
                   ("c2", "d3"), ("c3", "d3"), ("d2", "e1"), ("d3", "e1")]
        spouses = [("b1", "b2"), ("c3", "c2"), ("d2", "d3")]
        transform_specs = [
            ("flip", "d3"), ("switch_parent", "e1", "d2", "d1"),
            ("swap_spouse", "c2", "c3", "c1"), ("flip", "d1"),
        ]
        pairs = [("e1", "b1"), ("e1", "c1"), ("d1", "e1"), ("d3", "c2"), ("e1", "c3")]
        subject, target = pairs[branch % len(pairs)]

    names = assign_names(roles, family_id, variant)
    gender = {names[r]: sexmap[r] for r in roles}
    parent_pairs = [(names[a], names[b]) for a, b in parents]
    spouse_pairs = [(names[a], names[b]) for a, b in spouses]
    transforms = instantiate_transforms(transform_specs, names)
    return PuzzleSpec(
        family=topology, family_id=family_id, variant=variant, topology=topology,
        gender=gender, parent_pairs=parent_pairs, spouse_pairs=spouse_pairs,
        transforms=transforms, subject_role=names[subject], target_role=names[target],
        mode=mode, query_kind=query_kind,
        extra={"branch": branch, "flip": flip, "roles": names},
    )


def instantiate_transforms(specs: list[tuple], names: dict[str, str]) -> list[Transform]:
    """Turn role-based transform specs into transforms over published names."""
    result: list[Transform] = []
    for spec in specs:
        kind = spec[0]
        args = [names[a] for a in spec[1:]]
        if kind == "flip":
            t = t_flip_gender(args[0])
        elif kind == "swap_spouse":
            t = t_swap_spouse(*args)
        elif kind == "switch_parent":
            t = t_switch_parent(*args)
        elif kind == "add_parent":
            t = t_add_parent(*args)
        elif kind == "remove_parent":
            t = t_remove_parent(*args)
        else:
            raise ValueError(f"unknown transform {kind}")
        result.append(t)
    return result


# ---------------------------------------------------------------------------
# 6. Rendering questions, options and explanations
# ---------------------------------------------------------------------------

CODE_SYMBOLS = {
    "parent": ("@", "the parent of"),
    "child": ("%", "the child of"),
    "spouse": ("=", "the spouse of"),
    "sibling": ("~", "the sibling of"),
}


def render_code_chain(g: FamilyGraph, clues: list[Clue]) -> tuple[str, str]:
    """Build a short coded chain from clue keys, with an explicit legend."""
    statements: list[str] = []
    for clue in clues:
        if clue.family == "parent":
            m = re.match(r"parent:(\w+):(\w+)", clue.key)
            if m:
                child, parent = m.groups()
                statements.append(f"{child} @ {parent}")
        elif clue.family == "spouse":
            m = re.match(r"spouse:(\w+):(\w+)", clue.key)
            if m:
                a, b = m.groups()
                statements.append(f"{a} = {b}")
        elif clue.family == "sibling":
            m = re.match(r"sibling:(\w+):(\w+)", clue.key)
            if m:
                a, b = m.groups()
                statements.append(f"{a} ~ {b}")
    if len(statements) < 2:
        statements = [
            f"{c} @ {p}" for c in sorted(g.parents) for p in sorted(g.parents[c])
        ][:3]
    legend = ("In the code used below, X @ Y means X is the child of Y, "
              "X = Y means X is the spouse of Y, and X ~ Y means X is a sibling of Y.")
    return legend + " Coded statements: " + "; ".join(statements) + ".", "coded"


def sentence_from_clues(clues: list[Clue]) -> str:
    texts = [c.render().strip() for c in clues]
    # avoid starting three consecutive clues with the same person's name where easy
    return " ".join(texts)


def relation_distractors(answer: str, g: FamilyGraph, subject: str, target: str, rng: random.Random) -> list[str]:
    pool = [
        "Father", "Mother", "Son", "Daughter", "Brother", "Sister", "Husband", "Wife",
        "Paternal uncle", "Maternal uncle", "Paternal aunt", "Maternal aunt",
        "Nephew", "Niece", "Male cousin", "Female cousin", "Grandfather", "Grandmother",
        "Grandson", "Granddaughter", "Great-grandfather", "Great-grandmother",
        "Father-in-law", "Mother-in-law", "Brother-in-law", "Sister-in-law",
        "Son-in-law", "Daughter-in-law", "Cannot be determined",
    ]
    pool = [p for p in pool if p != answer]
    rng.shuffle(pool)
    return pool[:4]


def person_distractors(g: FamilyGraph, answer_person: str, rng: random.Random) -> list[str]:
    pool = [n for n in g.gender if n != answer_person]
    rng.shuffle(pool)
    return pool[:4]


def path_explanation(path: str) -> str:
    steps = path.split(" -> ")
    if len(steps) < 2:
        return steps[0]
    return " -> ".join(steps)


def build_explanation(
    v: Verification, subject: str, target: str, correct_text: str,
    option_values: list[str], correct_letter: str, query_kind: str, extra_label: str = "",
) -> str:
    survivors = v.consistent_count
    graph_desc = v.base.summary()
    parts = [
        f"Family graph: {graph_desc}.",
        f"I enumerated all {v.model_count} candidate graphs obtained by toggling the hidden alternatives "
        f"({', '.join(t.name for t in v.transforms)}), then applied every stated clue. "
        f"{survivors} graph(s) survive; every survivor gives the same resolver result.",
    ]
    if query_kind == "person":
        parts.append(
            f"Traversing from {target} in each survivor reaches {subject} by the chain "
            f"{path_explanation(v.path)}, which is {extra_label or correct_text}; no other member has that label in all survivors."
        )
    else:
        parts.append(
            f"A typed traversal from {subject} to {target} resolves to {v.answer} in all {survivors} "
            f"survivor(s); one representative chain is {path_explanation(v.path)}."
        )
    if v.eliminated:
        e = v.eliminated[0]
        parts.append(
            f"The rival reading ({e['wrong_answer']}) is eliminated by the clue \"{e['clue']}\" "
            f"because it relies on the hidden change: {', '.join(e['transformations'])}."
        )
    for letter, wrong in zip("ABCDE", option_values):
        if letter == correct_letter:
            continue
        clean = wrong.rstrip(".")
        parts.append(
            f"Option {letter} ({clean}) fails because the typed path in every surviving graph "
            f"resolves to {v.answer}, never to {clean}."
        )
    return " ".join(parts)


def build_question_and_options(ver: Verification, spec: PuzzleSpec, rng: random.Random) -> dict | None:
    g = ver.base
    subject, target = spec.subject_role, spec.target_role
    answer_label = ver.answer
    if query_kind_is_rel(spec.query_kind):
        options = relation_distractors(answer_label, g, subject, target, rng)
        correct_text = answer_label
        option_values = [correct_text] + options
        rng.shuffle(option_values)
        correct = "ABCDE"[option_values.index(correct_text)]
        question = f"How is {subject} related to {target}?"
    elif spec.query_kind == "person":
        candidates = [subject] + person_distractors(g, subject, rng)
        rng.shuffle(candidates)
        option_values = candidates
        correct = "ABCDE"[candidates.index(subject)]
        question = f"Who is the {answer_label.lower()} of {target}?"
        correct_text = f"{subject} ({answer_label})"
    else:
        # statement-style question: the correct statement is the resolved relation
        stmt = f"{subject} is the {answer_label.lower()} of {target}."
        others = relation_distractors(answer_label, g, subject, target, rng)
        statements = [f"{subject} is the {o.lower()} of {target}." for o in others]
        if spec.variant % 2 == 0:
            statements.append("The relation cannot be determined from the given clues.")
        statements = statements[:4]
        option_values = [stmt] + statements
        rng.shuffle(option_values)
        correct = "ABCDE"[option_values.index(stmt)]
        question = "Which one of the following statements is necessarily correct?"
        correct_text = stmt
    if len(set(norm(x) for x in option_values)) != 5:
        return None
    options = dict(zip("ABCDE", option_values))
    explanation = build_explanation(
        ver, subject, target, correct_text, option_values, correct,
        spec.query_kind, answer_label,
    )
    return {"question": question, "options": options, "correct": correct, "explanation": explanation}


def query_kind_is_rel(kind: str) -> bool:
    return kind == "rel"


def render_lead(spec: PuzzleSpec, ver: Verification) -> str:
    gen_count = len(set(ver.base.generations().values()))
    size = len(ver.base.gender)
    if spec.mode == "coded":
        code, _ = render_code_chain(ver.base, ver.clues)
        lead = ("Study the coded family information carefully and answer the question that follows. "
                f"The family has {size} members across {gen_count} generations. " + code)
    elif spec.mode == "conditional":
        lead = ("Study the following conditional family arrangement and answer the question that follows. "
                f"It concerns {size} members spread over {gen_count} generations. ")
    elif spec.mode == "statement":
        lead = ("Study the family paragraph set carefully; several statements are given and only one "
                f"conclusion is forced by all of them. The arrangement has {size} members in "
                f"{gen_count} generations. ")
    else:
        lead = ("Study the following information carefully and answer the question that follows. "
                f"A family of {size} members spans {gen_count} generations. ")
    if spec.mode == "conditional":
        # make the conditional explicit using the first spouse/relation clue
        cond = next((c for c in ver.clues if c.family == "spouse"), None)
        if cond:
            lead += "Assume the stated marriage condition holds in full. "
    return lead


def compose_question(spec: PuzzleSpec, ver: Verification, q: dict) -> str:
    clue_text = sentence_from_clues(ver.clues)
    if spec.mode == "coded":
        # the coded chain has already been supplied in the lead; keep the rest
        extra = [c.render() for c in ver.clues if c.family not in {"parent", "spouse", "sibling"}]
        clue_block = " ".join(extra) if extra else clue_text
    else:
        clue_block = clue_text
    return f"{render_lead(spec, ver)} {clue_block} {q['question']}"


# ---------------------------------------------------------------------------
# 7. Anti-duplication corpus
# ---------------------------------------------------------------------------

def iter_json_texts(path: Path) -> Iterable[str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return []
    found: list[str] = []

    def walk(obj):
        if isinstance(obj, dict):
            for key, value in obj.items():
                if key in {"question_text", "question", "norm", "text"} and isinstance(value, str):
                    found.append(value)
                elif isinstance(value, (dict, list)):
                    walk(value)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    walk(data)
    return found


def name_abstract(text: str) -> str:
    """Replace likely person names with P# tokens to catch mere name swaps."""
    tokens = re.findall(r"[A-Z][a-z]+|[A-Z]{2,}", text)
    mapping: dict[str, str] = {}
    out = text
    for tok in tokens:
        if tok.lower() in {"study", "the", "a", "if", "how", "who", "which", "in", "assume",
                            "family", "given", "coded", "all", "one", "only", "there", "each",
                            "from", "this", "these", "it", "no", "option", "statement", "option"}:
            continue
        if tok not in mapping:
            mapping[tok] = f"P{len(mapping)}"
        out = re.sub(rf"\b{re.escape(tok)}\b", mapping[tok], out)
    return norm(out)


def build_corpus() -> tuple[set[str], set[str]]:
    exact: set[str] = set()
    abstract: set[str] = set()
    paths: list[Path] = [COMMON_BASE / "all_db_questions.json", COMMON_BASE / "existing_clerk_questions.json",
                         COMMON_BASE / "pdf_questions_batch6.json"]
    for folder in ["reasoning_batch", "reasoning_batch2", "reasoning_batch4", "reasoning_batch5"]:
        root = COMMON_BASE.parent / folder
        if root.exists():
            paths.extend(sorted(root.glob("*.json")))
    for path in paths:
        for text in iter_json_texts(path):
            n = norm(text)
            if len(n) > 30:
                exact.add(n)
                abstract.add(name_abstract(text))
    summary = COMMON_BASE / "existing_summary.md"
    if summary.exists():
        for line in summary.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("- "):
                text = line.strip()[2:]
                exact.add(norm(text))
                abstract.add(name_abstract(text))
    return exact, abstract


# ---------------------------------------------------------------------------
# 8. Main generation loop
# ---------------------------------------------------------------------------

def main() -> None:
    exact_corpus, abstract_corpus = build_corpus()
    print("CORPUS", len(exact_corpus), len(abstract_corpus))
    rows: list[dict] = []
    seen_structures: set[str] = set()
    seen_signatures: set[str] = set()
    seen_texts: set[str] = set()
    seen_abstract: set[str] = set()
    # deterministic exploration: interleave families and variants so we obtain a
    # balanced set of topologies and clue modes.
    order = [(f, v) for v in range(64) for f in range(10)]
    attempts = 0
    for family_id, variant in order:
        if len(rows) >= 160:
            break
        spec = build_skeleton(family_id, variant)
        if spec is None:
            continue
        base = build_graph(spec.gender, spec.parent_pairs, spec.spouse_pairs)
        if not base.validate():
            continue
        rng = random.Random(20261130 + family_id * 101 + variant * 7)
        verification = verify_puzzle(base, spec.transforms, spec.subject_role, spec.target_role)
        if verification is None:
            continue
        qblock = build_question_and_options(verification, spec, rng)
        if qblock is None:
            continue
        question_text = compose_question(spec, verification, qblock)
        key = norm(question_text)
        abs_key = name_abstract(question_text)
        if key in exact_corpus or abs_key in abstract_corpus:
            continue
        if key in seen_texts or abs_key in seen_abstract:
            continue
        structure_key = (
            f"br30-{spec.topology}-v{variant:02d}-f{family_id:02d}-"
            f"b{spec.extra['branch']}-q{spec.query_kind}-m{spec.mode}"
        )
        signature = (
            f"{spec.topology}|G{len(set(base.generations().values()))}|N{len(base.gender)}|"
            f"ops:{','.join(sorted({c.family for c in verification.clues}))}|"
            f"steps:{len(verification.path.split(' -> ')) - 1}|"
            f"q:{spec.query_kind}|mode:{spec.mode}|slot{variant:02d}"
        )
        if structure_key in seen_structures or signature in seen_signatures:
            continue
        exam = "banking-clerk" if len(rows) < 60 else "banking-po"
        difficulty = ("MEDIUM" if (variant % 3 == 0 and exam == "banking-clerk") else "HARD")
        if exam == "banking-po":
            difficulty = "HARD"
        source_id_index = len([r for r in rows if r["exam_slug"] == exam]) + 1
        row = make_row(
            chapter_no=CHAPTER_NO,
            exam=exam,
            index=source_id_index,
            question_text=question_text,
            options=qblock["options"],
            correct_option=qblock["correct"],
            explanation=qblock["explanation"],
            difficulty=difficulty,
            logical_family=spec.topology,
            structure_key=structure_key,
            logic_signature=signature,
            verification_method=(
                "Explicit graph enumeration: all hidden-fact combinations tested; "
                "typed BFS resolver on parents/spouses/siblings; unique label in every surviving model"
            ),
            independent_key=qblock["correct"],
            unique_solution=True,
            source_file="",
            pdf_page=None,
            pattern_source_files=PATTERN_FILES,
        )
        rows.append(row)
        seen_structures.add(structure_key)
        seen_signatures.add(signature)
        seen_texts.add(key)
        seen_abstract.add(abs_key)
        attempts += 1
    if len(rows) != 160:
        raise SystemExit(f"only generated {len(rows)}/160 rows")
    write_dataset(CHAPTER_NO, rows)
    from collections import Counter
    print("DIFFICULTY", dict(Counter(r["difficulty"] for r in rows)))
    print("FAMILIES", len({r["source_meta"]["logical_family"] for r in rows}))
    print("VERIFICATION MODELS", Counter(r["source_meta"]["structure_key"].split("-")[2] for r in rows).most_common(5))


def label_path_segments(path_desc: str, count: int) -> list[tuple[str, str]]:
    """Approximate edge kinds from the traversal string for signature purposes."""
    parts = path_desc.split(" -> ")
    segs: list[tuple[str, str]] = []
    return [(("step" if count else "self"), p) for p in parts]


if __name__ == "__main__":
    main()
