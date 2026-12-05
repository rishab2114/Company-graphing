"""Baselines that the graph engine has to beat.

The Cross Engine reverse-tracing experiment found that plain concept
similarity outperformed graph-path scoring on that task. So the cheapest
honest baseline is included here: rank candidate industries by the text
similarity between their description and the company's own description.
If the graph ranker cannot beat this, its extra machinery is not justified.

LLM baselines (GPT Deep Research, Claude Research, LLM + structured data)
are run outside this package. Their ranked outputs are imported into the
benchmark as plain lists (see ``benchmark.load_ranking``).
"""

from __future__ import annotations

import math
import re
from collections import Counter

from .discovery import served_industries
from .graph import KnowledgeGraph
from .schema import NodeType, Relation

_STOP = set(
    "a an and are as at be by for from has have in into is it its of on or "
    "that the their this to with without can which who".split()
)


def _tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in _STOP and len(t) > 2]


def _cosine(a: Counter, b: Counter) -> float:
    dot = sum(a[t] * b[t] for t in a.keys() & b.keys())
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


def company_text(graph: KnowledgeGraph, company: str) -> str:
    """The company's description plus those of its capabilities and products."""
    parts = [graph.nodes[company].name, graph.nodes[company].description]
    for e in graph.out_edges(company):
        if e.relation in (Relation.HAS_CAPABILITY, Relation.MAKES):
            n = graph.nodes[e.target]
            parts += [n.name, n.description]
    return " ".join(parts)


def similarity_ranking(
    graph: KnowledgeGraph, company: str, candidates: list[str] | None = None
) -> list[tuple[str, float]]:
    """Rank candidate industries by bag-of-words cosine similarity."""
    served = served_industries(graph, company)
    if candidates is None:
        candidates = [n.id for n in graph.of_type(NodeType.INDUSTRY) if n.id not in served]
    q = Counter(_tokens(company_text(graph, company)))
    scored = []
    for c in candidates:
        n = graph.nodes[c]
        scored.append((c, _cosine(q, Counter(_tokens(f"{n.name} {n.description}")))))
    scored.sort(key=lambda x: (-x[1], x[0]))
    return scored
