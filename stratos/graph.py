"""In-memory commercial knowledge graph with JSON loading and time slicing."""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Iterable, Iterator

from .schema import Edge, Evidence, EvidenceKind, Node, NodeType, Relation, Verification


class GraphError(ValueError):
    pass


class KnowledgeGraph:
    def __init__(self) -> None:
        self.nodes: dict[str, Node] = {}
        self._out: dict[str, list[Edge]] = defaultdict(list)
        self._in: dict[str, list[Edge]] = defaultdict(list)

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
        """The graph as it could have been known on ``when``."""
        g = KnowledgeGraph()
        for node in self.nodes.values():
            g.add_node(node)
        for edge in self.edges():
            cut = edge.as_of(when)
            if cut is not None:
                g.add_edge(cut)
        return g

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
        conditions=list(raw.get("conditions", [])),
        transmission=raw.get("transmission"),
        note=raw.get("note", ""),
    )


def merge(graphs: Iterable[KnowledgeGraph]) -> KnowledgeGraph:
    out = KnowledgeGraph()
    for g in graphs:
        for node in g.nodes.values():
            if node.id not in out.nodes:
                out.add_node(node)
        for edge in g.edges():
            out.add_edge(edge)
    return out
