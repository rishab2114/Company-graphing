"""In-memory commercial knowledge graph with JSON loading and time slicing."""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Iterator

from .schema import Edge, Evidence, EvidenceKind, Node, NodeType, Relation, Verification


class GraphError(ValueError):
    pass


class KnowledgeGraph:
    def __init__(self) -> None:
        self.nodes: dict[str, Node] = {}
        self._out: dict[str, list[Edge]] = defaultdict(list)
        self._in: dict[str, list[Edge]] = defaultdict(list)
        self._keys: set[str] = set()
        # Set by as_of(): undated hypotheses left out of the cut.
        self.dropped_undated = 0

    # -- building ---------------------------------------------------------
    def add_node(self, node: Node) -> None:
        if node.id in self.nodes:
            raise GraphError(f"duplicate node id: {node.id}")
        self.nodes[node.id] = node

    def add_edge(self, edge: Edge) -> None:
        for end in (edge.source, edge.target):
            if end not in self.nodes:
                raise GraphError(f"edge {edge.key} refers to unknown node {end}")
        problems = edge.validate()
        if problems:
            raise GraphError("; ".join(problems))
        if edge.key in self._keys:
            raise GraphError(
                f"duplicate edge {edge.key}: merge its evidence into one edge instead"
            )
        self._keys.add(edge.key)
        self._out[edge.source].append(edge)
        self._in[edge.target].append(edge)

    # -- reading ----------------------------------------------------------
    def edges(self) -> Iterator[Edge]:
        for edges in self._out.values():
            yield from edges

    def out_edges(self, node_id: str) -> list[Edge]:
        return self._out.get(node_id, [])

    def in_edges(self, node_id: str) -> list[Edge]:
        return self._in.get(node_id, [])

    def of_type(self, node_type: NodeType) -> list[Node]:
        return [n for n in self.nodes.values() if n.type == node_type]

    def as_of(self, when: date) -> "KnowledgeGraph":
        """The graph as it could have been known on ``when``.

        Nodes asserted after ``when`` are removed with their edges. Undated
        nodes are kept, but their descriptions are today's text: a known
        source of hindsight for text-based rankers (see benchmark notes).
        """
        g = KnowledgeGraph()
        for node in self.nodes.values():
            if node.asserted_on is None or node.asserted_on <= when:
                g.add_node(node)
        for edge in self.edges():
            if edge.source not in g.nodes or edge.target not in g.nodes:
                continue
            cut = edge.as_of(when)
            if cut is not None:
                g.add_edge(cut)
            elif edge.asserted_on is None and not edge.evidence:
                g.dropped_undated += 1
        return g

    def undated_nodes(self) -> int:
        return sum(1 for n in self.nodes.values() if n.asserted_on is None)

    def stats(self) -> dict:
        by_status: dict[str, int] = defaultdict(int)
        for e in self.edges():
            by_status[e.verification.value] += 1
        return {
            "nodes": len(self.nodes),
            "edges": sum(by_status.values()),
            "edges_by_verification": dict(by_status),
        }

    # -- serialisation ----------------------------------------------------
    @classmethod
    def from_dict(cls, data: dict) -> "KnowledgeGraph":
        g = cls()
        for raw in data.get("nodes", []):
            g.add_node(
                Node(
                    id=raw["id"],
                    type=NodeType(raw["type"]),
                    name=raw.get("name", raw["id"]),
                    description=raw.get("description", ""),
                    attributes=raw.get("attributes", {}),
                    asserted_on=_date(raw.get("asserted_on")),
                )
            )
        for raw in data.get("edges", []):
            g.add_edge(_edge_from_dict(raw))
        return g

    @classmethod
    def load(cls, path: str | Path) -> "KnowledgeGraph":
        with open(path, encoding="utf-8") as fh:
            return cls.from_dict(json.load(fh))


def _date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def _edge_from_dict(raw: dict) -> Edge:
    for key in ("source", "target", "relation"):
        if key not in raw:
            raise GraphError(f"edge is missing '{key}': {raw}")
    conditions = raw.get("conditions", [])
    if not isinstance(conditions, list):
        raise GraphError(f"edge {raw['source']}->{raw['target']}: conditions must be a list")
    evidence = [
        Evidence(
            source=e["source"],
            kind=EvidenceKind(e["kind"]),
            retrieved=date.fromisoformat(e["retrieved"]),
            published=_date(e.get("published")),
            excerpt=e.get("excerpt", ""),
        )
        for e in raw.get("evidence", [])
    ]
    return Edge(
        source=raw["source"],
        target=raw["target"],
        relation=Relation(raw["relation"]),
        verification=Verification(raw.get("verification", "hypothesis")),
        evidence=evidence,
        jurisdiction=raw.get("jurisdiction"),
        valid_from=_date(raw.get("valid_from")),
        valid_to=_date(raw.get("valid_to")),
        conditions=list(conditions),
        transmission=raw.get("transmission"),
        note=raw.get("note", ""),
        asserted_on=_date(raw.get("asserted_on")),
        verified_on=_date(raw.get("verified_on")),
    )
