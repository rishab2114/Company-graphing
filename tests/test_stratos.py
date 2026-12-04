from datetime import date
from pathlib import Path

import pytest

from stratos import benchmark as bm
from stratos.baselines import similarity_ranking
from stratos.discovery import discover, threats
from stratos.graph import GraphError, KnowledgeGraph
from stratos.schema import Edge, Evidence, EvidenceKind, Relation, Verification
from stratos.spillover import propagate

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "fabrica_seed.json"


def ev(kind=EvidenceKind.OFFICIAL_SOURCE, published="2024-01-01"):
    return {"source": "https://example.org/doc", "kind": kind.value,
            "retrieved": "2026-01-01", "published": published}


def small_graph(extra_edges=()):
    """A tiny synthetic graph. Not real data."""
    return KnowledgeGraph.from_dict({
        "nodes": [
            {"id": "co", "type": "company", "name": "Co", "description": "welding robots"},
            {"id": "cap", "type": "capability", "name": "Robotic welding"},
            {"id": "prob", "type": "problem", "name": "Seam joining"},
            {"id": "served", "type": "industry", "name": "Shipbuilding"},
            {"id": "adj", "type": "industry", "name": "Pipeline construction"},
            {"id": "far", "type": "industry", "name": "Bridge steelwork"},
            {"id": "sub", "type": "industry", "name": "Adhesive bonding"},
            {"id": "pol", "type": "policy", "name": "Pipeline subsidy"},
            {"id": "evt", "type": "event", "name": "Subsidy announced"},
        ],
        "edges": [
            {"source": "co", "target": "cap", "relation": "has_capability",
             "verification": "verified", "evidence": [ev(EvidenceKind.COMPANY_DISCLOSURE)]},
            {"source": "co", "target": "served", "relation": "serves",
             "verification": "verified", "evidence": [ev(EvidenceKind.FILING)]},
            {"source": "served", "target": "adj", "relation": "adjacent_to",
             "verification": "source_backed", "evidence": [ev(EvidenceKind.RESEARCH)]},
            {"source": "cap", "target": "prob", "relation": "solves"},
            {"source": "prob", "target": "far", "relation": "experienced_by"},
            {"source": "sub", "target": "served", "relation": "substitutes"},
            {"source": "pol", "target": "adj", "relation": "supports",
             "verification": "source_backed", "evidence": [ev()]},
            {"source": "evt", "target": "adj", "relation": "triggers"},
            *extra_edges,
        ],
    })


# -- schema rules ----------------------------------------------------------

def test_seed_graph_loads_and_is_all_hypotheses():
    g = KnowledgeGraph.load(SEED)
    assert g.stats()["edges_by_verification"] == {"hypothesis": g.stats()["edges"]}


def test_verified_edge_without_evidence_is_rejected():
    with pytest.raises(GraphError, match="no evidence"):
        small_graph([{"source": "co", "target": "adj", "relation": "serves",
                      "verification": "verified"}])


def test_policy_announcement_cannot_verify_eligibility():
    with pytest.raises(GraphError, match="eligibility determination"):
        small_graph([{"source": "co", "target": "pol", "relation": "eligible_for",
                      "verification": "verified", "evidence": [ev(EvidenceKind.OFFICIAL_SOURCE)]}])
    g = small_graph([{"source": "co", "target": "pol", "relation": "eligible_for",
                      "verification": "verified",
                      "evidence": [ev(EvidenceKind.ELIGIBILITY_DETERMINATION)]}])
    assert any(e.relation == Relation.ELIGIBLE_FOR for e in g.edges())


def test_hypothesis_scores_below_evidence():
    weak = Edge("a", "b", Relation.SOLVES)
    strong = Edge("a", "b", Relation.SOLVES, Verification.SOURCE_BACKED,
                  [Evidence("x", EvidenceKind.STATISTIC, date(2026, 1, 1))])
    assert weak.confidence() < strong.confidence() < 1.0


# -- time slicing (no look-ahead) -------------------------------------------

def test_as_of_drops_future_evidence_and_future_edges():
    g = small_graph([
        {"source": "served", "target": "far", "relation": "supplies",
         "verification": "source_backed", "evidence": [ev(published="2025-06-01")]},
        {"source": "served", "target": "sub", "relation": "complements",
         "valid_from": "2025-01-01"},
    ])
    cut = g.as_of(date(2024, 6, 1))
    keys = {e.key for e in cut.edges()}
    assert "served -[supplies]-> far" not in keys
    assert "served -[complements]-> sub" not in keys
    assert "served -[supplies]-> far" in {e.key for e in g.as_of(date(2025, 7, 1)).edges()}


# -- discovery --------------------------------------------------------------

def test_discovery_labels_and_ranks():
    g = small_graph()
    opps = {o.target: o for o in discover(g, "co")}
    assert "served" not in opps                     # already served
    assert opps["adj"].kind == "adjacent"
    assert opps["far"].kind == "capability_transfer"
    assert opps["sub"].kind == "substitute"
    assert opps["adj"].actionable and not opps["far"].actionable
    ranked = [o.target for o in discover(g, "co")]
    assert ranked[0] == "adj"                       # evidence-backed first
    assert any(e.source == "pol" for e in opps["adj"].enablers)


def test_threats_found():
    t = threats(small_graph(), "co")
    assert [x.source for x in t] == ["sub"]


def test_fabrica_discovery_covers_proposal_relationships():
    g = KnowledgeGraph.load(SEED)
    kinds = {o.kind for o in discover(g, "fabrica")}
    assert {"downstream", "upstream", "adjacent", "complement", "substitute",
            "induced", "capability_transfer"} <= kinds
    assert not any(o.actionable for o in discover(g, "fabrica"))


# -- spillover --------------------------------------------------------------

def test_spillover_signs_and_orders():
    g = small_graph([
        {"source": "adj", "target": "far", "relation": "induces"},
        {"source": "sub", "target": "adj", "relation": "substitutes",
         "verification": "source_backed", "evidence": [ev()]},
    ])
    effects = {e.node: e for e in propagate(g, "evt", threshold=0.0)}
    assert effects["adj"].order == 1 and effects["adj"].impact > 0
    assert effects["far"].order == 2 and effects["far"].impact > 0
    assert effects["sub"].impact < 0                # substitute loses


# -- benchmark --------------------------------------------------------------

def make_case(decision="2024-06-01"):
    return bm.Case(
        id="c1", company="co", decision_date=date.fromisoformat(decision),
        candidates=["adj", "far", "sub"],
        outcomes={"adj": "success", "sub": "failure", "far": "not_attempted"},
    )


def test_benchmark_counts_failures_and_flags_contamination():
    g = small_graph()
    case = make_case()
    llm = bm.ExternalRanking("llm", date(2025, 1, 1), {"c1": ["sub", "adj", "far"]})
    later = bm.ExternalRanking("llm_old", date(2023, 1, 1), {"c1": ["sub", "adj", "far"]})
    scores = {s.ranker: s for s in bm.evaluate([case], g, bm.DEFAULT_RANKERS, [llm, later], k=1)}
    assert scores["graph"].precision_at_k == 1.0
    assert scores["graph"].failure_at_k == 0.0
    assert scores["llm"].cases == 0 and scores["llm"].contaminated_cases == ["c1"]
    assert scores["llm_old"].cases == 1 and scores["llm_old"].failure_at_k == 1.0


def test_similarity_baseline_runs_on_seed():
    g = KnowledgeGraph.load(SEED)
    ranked = similarity_ranking(g, "fabrica")
    assert ranked and "ind_tiling" not in {c for c, _ in ranked}
