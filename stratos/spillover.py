"""Trickle-down (economic spillover) propagation from an external event.

An event (for example a construction-automation subsidy) TRIGGERS first-order
effects. Those spread through the industrial ecosystem:

  * X INDUCES Y          -> demand for Y rises with X
  * X COMPLEMENTS Y      -> demand for Y rises with X
  * A SUPPLIES X         -> more X means more demand for its supplier A
  * X SUBSTITUTES Y      -> more X means less Y (negative effect)

Each hop multiplies the effect by the edge's transmission (or a default for
its relation) and by the edge's confidence. Every output is a hypothesis about
a direction of effect and its order, not a forecast of magnitude. The defaults
below are placeholders until they are calibrated against input-output tables
or observed outcomes.
"""

from __future__ import annotations

from dataclasses import dataclass

from .graph import KnowledgeGraph
from .schema import Edge, NodeType, Relation

DEFAULT_TRANSMISSION = {
    Relation.TRIGGERS: 1.0,
    Relation.INDUCES: 0.5,
    Relation.COMPLEMENTS: 0.4,
    Relation.SUPPLIES: 0.6,
    Relation.SUBSTITUTES: 0.4,
}


@dataclass
class Effect:
    node: str
    name: str
    order: int          # 1 = first-order effect of the event
    impact: float       # signed; relative to the event's initial impulse of 1.0
    path: list[Edge]

    @property
    def direction(self) -> str:
        return "gain" if self.impact > 0 else "loss"


def _moves(graph: KnowledgeGraph, node: str):
    """(edge, next node, sign) for every way an effect on ``node`` spreads."""
    for e in graph.out_edges(node):
        if e.relation in (Relation.TRIGGERS, Relation.INDUCES, Relation.COMPLEMENTS):
            yield e, e.target, 1.0
        elif e.relation == Relation.SUBSTITUTES:
            yield e, e.target, -1.0
    for e in graph.in_edges(node):
        if e.relation == Relation.SUPPLIES:          # upstream demand
            yield e, e.source, 1.0
        elif e.relation == Relation.COMPLEMENTS:
            yield e, e.source, 1.0
        elif e.relation == Relation.SUBSTITUTES:
            yield e, e.source, -1.0


def propagate(
    graph: KnowledgeGraph,
    event: str,
    max_order: int = 3,
    threshold: float = 0.02,
) -> list[Effect]:
    """Strongest effect of ``event`` on every node it reaches.

    For each reached node, keep the path with the largest absolute impact.
    """
    if graph.nodes[event].type != NodeType.EVENT:
        raise ValueError(f"{event} is not an event node")
    best: dict[str, Effect] = {}
    frontier: list[tuple[str, float, list[Edge]]] = [(event, 1.0, [])]
    for order in range(1, max_order + 1):
        nxt: list[tuple[str, float, list[Edge]]] = []
        for node, impact, path in frontier:
            for edge, other, sign in _moves(graph, node):
                if other == event or any(other in (p.source, p.target) for p in path):
                    continue
                t = edge.transmission
                if t is None:
                    t = DEFAULT_TRANSMISSION[edge.relation]
                new = impact * sign * t * edge.confidence()
                if abs(new) < threshold:
                    continue
                current = best.get(other)
                if current is None or abs(new) > abs(current.impact):
                    best[other] = Effect(
                        other, graph.nodes[other].name, order, new, path + [edge]
                    )
                    nxt.append((other, new, path + [edge]))
        frontier = nxt
    return sorted(best.values(), key=lambda e: (e.order, -abs(e.impact)))
