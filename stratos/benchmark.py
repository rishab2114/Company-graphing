"""Historical (reverse) benchmark harness.

Each case is a past decision: a company, the date it decided, the candidate
industries it could have entered, and what actually happened to each one
("success", "failure", or "not_attempted"). Failed expansions are part of the
ground truth on purpose. Without them, a ranker that recommends everything
fashionable looks good (survivorship bias).

Leakage rules:
  * The graph ranker sees only ``graph.as_of(decision_date)``.
  * An external (LLM) ranking declares its model's knowledge cutoff. Any case
    decided before that cutoff is *contaminated*: the model may simply
    remember what happened. Contaminated cases are reported separately and
    never mixed into the clean score. For LLM baselines, only decisions made
    after the model's cutoff, or prospective tests, give a clean comparison.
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
    precision_at_k: float = 0.0      # share of top-k that were successes
    failure_at_k: float = 0.0        # share of top-k that were failed expansions
    hit_at_k: float = 0.0            # share of cases with a success in the top k
    mrr: float = 0.0                 # mean reciprocal rank of the first success
    contaminated_cases: list[str] = field(default_factory=list)
    skipped_cases: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in self.__dict__.items()}


def graph_ranker(case: Case, graph: KnowledgeGraph) -> list[str]:
    cut = graph.as_of(case.decision_date)
    allowed = set(case.candidates)
    ranked = [o.target for o in discover(cut, case.company) if o.target in allowed]
    # Candidates the graph cannot reach at all go last, in a stable order.
    return ranked + sorted(allowed - set(ranked))


def similarity_ranker(case: Case, graph: KnowledgeGraph) -> list[str]:
    cut = graph.as_of(case.decision_date)
    return [c for c, _ in similarity_ranking(cut, case.company, case.candidates)]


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


def evaluate(
    cases: list[Case],
    graph: KnowledgeGraph,
    rankers: dict[str, Ranker],
    external: list[ExternalRanking] = (),
    k: int = 3,
) -> list[Scores]:
    results = []
    for name, ranker in rankers.items():
        results.append(_aggregate(name, k, [(c, ranker(c, graph)) for c in cases], []))
    for ext in external:
        pairs, contaminated, skipped = [], [], []
        for c in cases:
            if c.id not in ext.rankings:
                skipped.append(c.id)
                continue
            if ext.knowledge_cutoff is None or c.decision_date <= ext.knowledge_cutoff:
                contaminated.append(c.id)
                continue
            pairs.append((c, ext.rankings[c.id]))
        s = _aggregate(ext.name, k, pairs, contaminated)
        s.skipped_cases = skipped
        results.append(s)
    return results


def _aggregate(name: str, k: int, pairs, contaminated) -> Scores:
    s = Scores(ranker=name, k=k, contaminated_cases=list(contaminated))
    for case, ranked in pairs:
        p, f, h, rr = _score_one(ranked, case, k)
        s.precision_at_k += p
        s.failure_at_k += f
        s.hit_at_k += h
        s.mrr += rr
        s.cases += 1
    if s.cases:
        s.precision_at_k /= s.cases
        s.failure_at_k /= s.cases
        s.hit_at_k /= s.cases
        s.mrr /= s.cases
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
