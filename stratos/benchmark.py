"""Historical (reverse) benchmark harness.

Each case is a past decision: a company, the date it decided, the candidate
industries it could have entered, and what actually happened to each one
("success", "failure", or "not_attempted"). Failed expansions are part of the
ground truth on purpose. Without them, a ranker that recommends everything
fashionable looks good (survivorship bias).

Leakage rules:
  * Every internal ranker sees only ``graph.as_of(decision_date)``. That cut
    leaves out undated hypotheses (counted in ``undated_edges_dropped``).
    Node descriptions are not versioned, so the text-similarity baseline
    still sees today's descriptions: a known, unfixed source of hindsight.
  * An external (LLM) ranking declares its model's knowledge cutoff. Any case
    decided before that cutoff is *contaminated*: the model may simply
    remember what happened. Contaminated cases are reported separately and
    never mixed into the clean score. For LLM baselines, only decisions made
    after the model's cutoff, or prospective tests, give a clean comparison.
    Limitation: models that browse the web know facts up to the day they run,
    not just their training cutoff. For those, set ``knowledge_cutoff`` to the
    run date. Outcome dates are not yet recorded per case.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Callable

from .baselines import similarity_ranking
from .discovery import discover
from .graph import KnowledgeGraph

Ranker = Callable[["Case", KnowledgeGraph], list[str]]


@dataclass
class Case:
    id: str
    company: str
    decision_date: date
    candidates: list[str]
    outcomes: dict[str, str]  # candidate -> success | failure | not_attempted

    @property
    def successes(self) -> set[str]:
        return {c for c, o in self.outcomes.items() if o == "success"}

    @property
    def failures(self) -> set[str]:
        return {c for c, o in self.outcomes.items() if o == "failure"}


@dataclass
class ExternalRanking:
    name: str
    knowledge_cutoff: date | None
    rankings: dict[str, list[str]]  # case id -> ranked candidate ids


@dataclass
class Scores:
    ranker: str
    k: int
    cases: int = 0
    # Metrics are None when no case could be scored, so "no clean data" is
    # never mistaken for "scored zero".
    precision_at_k: float | None = None  # share of top-k that were successes
    failure_at_k: float | None = None    # share of top-k that were failed expansions
    hit_at_k: float | None = None        # share of cases with a success in the top k
    mrr: float | None = None             # mean reciprocal rank of the first success
    contaminated_cases: list[str] = field(default_factory=list)
    skipped_cases: list[str] = field(default_factory=list)
    dropped_ids: int = 0                 # duplicate / non-candidate ids removed
    undated_edges_dropped: int = 0       # undated hypotheses left out of cuts
    case_set: str = "all"                # which cases these scores cover

    def as_dict(self) -> dict:
        return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in self.__dict__.items()}


class _Cuts:
    """One time-sliced graph per decision date, shared by every ranker."""

    def __init__(self, graph: KnowledgeGraph) -> None:
        self.graph = graph
        self._cache: dict = {}

    def __call__(self, when):
        if when not in self._cache:
            self._cache[when] = self.graph.as_of(when)
        return self._cache[when]


def graph_ranker(case: Case, graph: KnowledgeGraph) -> list[str]:
    """Candidates the graph reaches, best first. Unreached candidates are
    left out, so they count as misses rather than earning credit."""
    allowed = set(case.candidates)
    return [o.target for o in discover(graph, case.company) if o.target in allowed]


def similarity_ranker(case: Case, graph: KnowledgeGraph) -> list[str]:
    return [c for c, _ in similarity_ranking(graph, case.company, case.candidates)]


def clean_ranking(ranked: list[str], case: Case) -> tuple[list[str], int]:
    """Keep the first occurrence of each candidate id; drop everything else."""
    allowed, seen, out = set(case.candidates), set(), []
    for c in ranked:
        if c in allowed and c not in seen:
            seen.add(c)
            out.append(c)
    return out, len(ranked) - len(out)


def _score_one(ranked: list[str], case: Case, k: int) -> tuple[float, float, float, float]:
    top = ranked[:k]
    succ, fail = case.successes, case.failures
    precision = sum(c in succ for c in top) / k
    failure = sum(c in fail for c in top) / k
    hit = 1.0 if any(c in succ for c in top) else 0.0
    rr = 0.0
    for i, c in enumerate(ranked, 1):
        if c in succ:
            rr = 1.0 / i
            break
    return precision, failure, hit, rr


def _case_problem(case: Case, graph: KnowledgeGraph) -> str | None:
    if case.company not in graph.nodes:
        return f"company {case.company} not in graph"
    missing = [c for c in case.candidates if c not in graph.nodes]
    if missing:
        return f"candidates not in graph: {missing}"
    stray = set(case.outcomes) - set(case.candidates)
    if stray:
        return f"outcomes for non-candidates: {sorted(stray)}"
    return None


def evaluate(
    cases: list[Case],
    graph: KnowledgeGraph,
    rankers: dict[str, Ranker],
    external: list[ExternalRanking] = (),
    k: int = 3,
) -> list[Scores]:
    """Score every ranker. For each external ranker, the internal rankers are
    also scored on exactly that ranker's clean cases, so the comparison is
    paired (same cases, same candidates)."""
    if k < 1:
        raise ValueError("k must be at least 1")
    cuts = _Cuts(graph)
    valid, invalid = [], []
    for c in cases:
        (invalid if _case_problem(c, graph) else valid).append(c)
    undated = sum({cuts(c.decision_date).dropped_undated for c in valid} or {0})

    def run_internal(subset, label):
        out = []
        for name, ranker in rankers.items():
            pairs = [(c, ranker(c, cuts(c.decision_date))) for c in subset]
            s = _aggregate(name, k, pairs, [])
            s.skipped_cases = [c.id for c in invalid]
            s.undated_edges_dropped = undated
            s.case_set = label
            out.append(s)
        return out

    results = run_internal(valid, "all")
    for ext in external:
        pairs, contaminated, skipped, dropped = [], [], [c.id for c in invalid], 0
        for c in valid:
            if c.id not in ext.rankings:
                skipped.append(c.id)
                continue
            if ext.knowledge_cutoff is None or c.decision_date <= ext.knowledge_cutoff:
                contaminated.append(c.id)
                continue
            ranked, n = clean_ranking(ext.rankings[c.id], c)
            dropped += n
            pairs.append((c, ranked))
        s = _aggregate(ext.name, k, pairs, contaminated)
        s.skipped_cases, s.dropped_ids, s.case_set = skipped, dropped, f"clean for {ext.name}"
        results.append(s)
        clean = [c for c, _ in pairs]
        for paired in run_internal(clean, f"clean for {ext.name}"):
            paired.ranker = f"{paired.ranker} (paired with {ext.name})"
            results.append(paired)
    return results


def _aggregate(name: str, k: int, pairs, contaminated) -> Scores:
    s = Scores(ranker=name, k=k, contaminated_cases=list(contaminated))
    if not pairs:
        return s
    totals = [0.0, 0.0, 0.0, 0.0]
    for case, ranked in pairs:
        for i, v in enumerate(_score_one(ranked, case, k)):
            totals[i] += v
    s.cases = len(pairs)
    s.precision_at_k, s.failure_at_k, s.hit_at_k, s.mrr = (t / s.cases for t in totals)
    return s


DEFAULT_RANKERS: dict[str, Ranker] = {
    "graph": graph_ranker,
    "similarity": similarity_ranker,
}


def load_cases(path: str | Path) -> list[Case]:
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    return [
        Case(
            id=c["id"],
            company=c["company"],
            decision_date=date.fromisoformat(c["decision_date"]),
            candidates=c["candidates"],
            outcomes=c["outcomes"],
        )
        for c in raw["cases"]
    ]


def load_ranking(path: str | Path) -> ExternalRanking:
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    cutoff = raw.get("knowledge_cutoff")
    return ExternalRanking(
        name=raw["name"],
        knowledge_cutoff=date.fromisoformat(cutoff) if cutoff else None,
        rankings=raw["rankings"],
    )
