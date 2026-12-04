"""Cross-industry opportunity and threat discovery.

Starting from a company, walk the graph along its capabilities, products and
the industries it already serves, and collect the industries it does not yet
serve. Each opportunity is labelled with the economic relationship that
connects it (substitute, complement, upstream, downstream, adjacent, induced,
capability transfer). Each one keeps the paths that produced it, the policies
and organisations that could help it, and every link that is still only a
hypothesis.

Scoring is deliberately simple and transparent. The confidence of a path is
the product of the confidences of its edges. Paths to the same target are
combined with a noisy-OR over *edge-disjoint* paths only (chosen greedily,
best first): paths that share an edge are not independent, so counting them
again would reward densely drawn parts of the graph instead of evidence.
Paths with fewer hypothesis edges always rank first. This is a ranking
heuristic built on placeholder weights, not a probability of commercial
success. It has not been calibrated on outcomes.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .graph import KnowledgeGraph
from .schema import Edge, NodeType, Relation, Verification

# Relations that can be walked in either direction when exploring: if A
# substitutes for B, B is also a substitute for A, and so on.
_SYMMETRIC = {Relation.SUBSTITUTES, Relation.COMPLEMENTS, Relation.ADJACENT_TO}
# Relations that may be walked backwards to find upstream opportunities.
_REVERSIBLE = _SYMMETRIC | {Relation.SUPPLIES}
# Relations never walked while looking for opportunities.
_SKIP = {Relation.TRIGGERS, Relation.ELIGIBLE_FOR, Relation.CANDIDATE_PARTNER}


@dataclass(frozen=True)
class Step:
    edge: Edge
    forward: bool  # False if the edge was walked from target to source

    @property
    def to_node(self) -> str:
        return self.edge.target if self.forward else self.edge.source


@dataclass
class Path:
    start: str
    steps: list[Step]

    @property
    def end(self) -> str:
        return self.steps[-1].to_node if self.steps else self.start

    def confidence(self) -> float:
        p = 1.0
        for s in self.steps:
            p *= s.edge.confidence()
        return p

    def hypotheses(self) -> list[Edge]:
        return [s.edge for s in self.steps if s.edge.verification == Verification.HYPOTHESIS]

    def describe(self, graph: KnowledgeGraph) -> str:
        parts = [graph.nodes[self.start].name]
        for s in self.steps:
            rel = s.edge.relation.value if s.forward else f"{s.edge.relation.value} (reverse)"
            parts.append(f"--{rel}--> {graph.nodes[s.to_node].name}")
        return " ".join(parts)


@dataclass
class Opportunity:
    target: str
    name: str
    kind: str
    score: float
    paths: list[Path]
    enablers: list[Edge] = field(default_factory=list)
    evidence_gaps: list[Edge] = field(default_factory=list)

    @property
    def actionable(self) -> bool:
        """True if some path rests on no hypothesis edges (paths are sorted
        so that such a path comes first)."""
        return not self.paths[0].hypotheses()


@dataclass
class Threat:
    source: str
    name: str
    threatened: str
    edge: Edge


def classify(path: Path) -> str:
    """Name the kind of expansion a path represents.

    The first economic relationship on the path decides. A path that only
    goes capability -> problem -> industry is a capability transfer.
    """
    for step in path.steps:
        rel = step.edge.relation
        if rel == Relation.SUPPLIES:
            # served --supplies--> X : X is a customer industry (downstream).
            # Walking it backwards reaches a supplier (upstream).
            return "downstream" if step.forward else "upstream"
        if rel == Relation.ADJACENT_TO:
            return "adjacent"
        if rel == Relation.COMPLEMENTS:
            return "complement"
        if rel == Relation.SUBSTITUTES:
            return "substitute"
        if rel == Relation.INDUCES:
            return "induced"
    if any(s.edge.relation == Relation.SOLVES for s in path.steps):
        return "capability_transfer"
    return "other"


def _neighbours(graph: KnowledgeGraph, node_id: str):
    for e in graph.out_edges(node_id):
        if e.relation not in _SKIP:
            yield Step(e, True)
    for e in graph.in_edges(node_id):
        if e.relation in _REVERSIBLE:
            yield Step(e, False)


MAX_DEPTH = 6
MAX_PATHS = 200_000


class SearchLimitError(RuntimeError):
    pass


def enumerate_paths(
    graph: KnowledgeGraph, start: str, max_depth: int = 4, max_paths: int = MAX_PATHS
) -> list[Path]:
    """All simple paths from ``start`` up to ``max_depth`` hops.

    Paths do not pass through other companies or events: those are separate
    actors, not routes for the company's own capabilities.
    """
    if not 1 <= max_depth <= MAX_DEPTH:
        raise ValueError(f"max_depth must be between 1 and {MAX_DEPTH}")
    out: list[Path] = []

    def walk(node: str, steps: list[Step], seen: set[str]) -> None:
        if steps:
            out.append(Path(start, list(steps)))
            if len(out) > max_paths:
                raise SearchLimitError(
                    f"more than {max_paths} paths from {start}; lower max_depth "
                    "or narrow the graph (exhaustive search does not scale)"
                )
        if len(steps) == max_depth:
            return
        for step in _neighbours(graph, node):
            nxt = step.to_node
            if nxt in seen:
                continue
            if graph.nodes[nxt].type in (NodeType.COMPANY, NodeType.EVENT):
                continue
            steps.append(step)
            seen.add(nxt)
            walk(nxt, steps, seen)
            seen.discard(nxt)
            steps.pop()

    walk(start, [], {start})
    return out


def served_industries(graph: KnowledgeGraph, company: str) -> set[str]:
    """Industries the company already sells to or is itself part of, including
    the industries its products belong to."""
    own = {company} | {
        e.target for e in graph.out_edges(company) if e.relation == Relation.MAKES
    }
    return {
        e.target
        for node in own
        for e in graph.out_edges(node)
        if e.relation in (Relation.SERVES, Relation.BELONGS_TO)
    }


def discover(
    graph: KnowledgeGraph,
    company: str,
    max_depth: int = 4,
) -> list[Opportunity]:
    """Rank the industries the company does not serve yet."""
    if company not in graph.nodes:
        raise KeyError(company)
    served = served_industries(graph, company)
    by_target: dict[str, list[Path]] = {}
    for path in enumerate_paths(graph, company, max_depth):
        end = path.end
        if graph.nodes[end].type != NodeType.INDUSTRY or end in served:
            continue
        # A path whose first step is SERVES only reaches the new industry
        # through an existing market, which is fine. A path made only of
        # SERVES edges ends at a served industry and was excluded above.
        by_target.setdefault(end, []).append(path)

    results: list[Opportunity] = []
    for target, paths in by_target.items():
        paths.sort(key=lambda p: (len(p.hypotheses()), -p.confidence(), len(p.steps)))
        score = _disjoint_noisy_or(paths)
        gaps: dict[str, Edge] = {}
        for e in paths[0].hypotheses():
            gaps[e.key] = e
        results.append(
            Opportunity(
                target=target,
                name=graph.nodes[target].name,
                kind=classify(paths[0]),
                score=score,
                paths=paths,
                enablers=_enablers(graph, company, target),
                evidence_gaps=list(gaps.values()),
            )
        )
    results.sort(key=lambda o: (-o.actionable, -o.score, o.name))
    return results


def _disjoint_noisy_or(paths: list[Path]) -> float:
    """Noisy-OR over a greedy set of edge-disjoint paths, best first."""
    used: set[int] = set()
    miss = 1.0
    for p in sorted(paths, key=lambda p: -p.confidence()):
        ids = {id(s.edge) for s in p.steps}
        if ids & used:
            continue
        used |= ids
        miss *= 1.0 - p.confidence()
    return 1.0 - miss


def _enablers(graph: KnowledgeGraph, company: str, industry: str) -> list[Edge]:
    """Policies and organisations attached to an industry, plus the company's
    own eligibility for those policies where known."""
    found: list[Edge] = []
    policies = set()
    for e in graph.in_edges(industry):
        src_type = graph.nodes[e.source].type
        if e.relation == Relation.SUPPORTS and src_type == NodeType.POLICY:
            found.append(e)
            policies.add(e.source)
        elif src_type == NodeType.ORGANISATION:
            found.append(e)
    for e in graph.out_edges(company):
        if e.relation == Relation.ELIGIBLE_FOR and e.target in policies:
            found.append(e)
    return found


def threats(graph: KnowledgeGraph, company: str) -> list[Threat]:
    """Things that can replace what the company makes or the industries it
    sells to. Direction matters: only "X substitutes <exposed>" is a threat.
    If the company's own product substitutes something, that is the
    company's opportunity, not a threat to it."""
    exposed = served_industries(graph, company) | {
        e.target for e in graph.out_edges(company) if e.relation == Relation.MAKES
    }
    found = []
    seen: set[tuple[str, str]] = set()
    for node in exposed:
        for e in graph.in_edges(node):
            if e.relation != Relation.SUBSTITUTES or e.source in exposed:
                continue
            if (e.source, node) in seen:
                continue
            seen.add((e.source, node))
            found.append(Threat(e.source, graph.nodes[e.source].name, node, e))
    found.sort(key=lambda t: -t.edge.confidence())
    return found
