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
        "edges": [{"asserted_on": "2020-01-01", **e} for e in [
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
        ]] + list(extra_edges),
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


# -- regression tests from the gstack /review (2026-12-04) --------------------

def test_as_of_partial_evidence_downgrades_verified_eligibility():
    g = small_graph([{"source": "co", "target": "pol", "relation": "eligible_for",
                      "verification": "verified", "asserted_on": "2023-01-01",
                      "evidence": [ev(EvidenceKind.OFFICIAL_SOURCE, "2023-01-01"),
                                   ev(EvidenceKind.ELIGIBILITY_DETERMINATION, "2025-01-01")]}])
    cut = g.as_of(date(2024, 6, 1))  # must not raise
    e = next(e for e in cut.edges() if e.relation == Relation.ELIGIBLE_FOR)
    assert e.verification == Verification.SOURCE_BACKED


def test_as_of_does_not_keep_verification_done_later():
    g = small_graph([{"source": "served", "target": "far", "relation": "supplies",
                      "verification": "verified", "verified_on": "2025-01-01",
                      "evidence": [ev(EvidenceKind.NEWS, "2020-01-01")]}])
    e = next(e for e in g.as_of(date(2021, 1, 1)).edges() if e.target == "far"
             and e.relation == Relation.SUPPLIES)
    assert e.verification == Verification.SOURCE_BACKED


def test_as_of_drops_undated_hypotheses_and_later_assertions():
    g = small_graph([
        {"source": "served", "target": "far", "relation": "induces",
         "asserted_on": "2025-01-01"},
        {"source": "served", "target": "sub", "relation": "complements"},  # undated
    ])
    cut = g.as_of(date(2024, 1, 1))
    keys = {e.key for e in cut.edges()}
    assert "served -[induces]-> far" not in keys          # asserted later
    assert "served -[complements]-> sub" not in keys      # undated hypothesis
    assert "cap -[solves]-> prob" in keys                 # dated, kept
    assert cut.dropped_undated >= 1
    assert "served -[induces]-> far" in {e.key for e in g.as_of(date(2025, 6, 1)).edges()}


def test_shared_edge_does_not_inflate_score():
    # One hypothesis edge (co->hub) feeds ten verified routes to the target.
    nodes = [{"id": "co", "type": "company", "name": "Co"},
             {"id": "hub", "type": "industry", "name": "Hub"},
             {"id": "t", "type": "industry", "name": "Target"}]
    edges = [{"source": "co", "target": "hub", "relation": "serves"}]
    for i in range(10):
        nodes.append({"id": f"m{i}", "type": "industry", "name": f"M{i}"})
        edges += [
            {"source": "hub", "target": f"m{i}", "relation": "supplies",
             "verification": "verified", "evidence": [ev()]},
            {"source": f"m{i}", "target": "t", "relation": "supplies",
             "verification": "verified", "evidence": [ev()]},
        ]
    g = KnowledgeGraph.from_dict({"nodes": nodes, "edges": edges})
    opp = next(o for o in discover(g, "co") if o.target == "t")
    assert opp.score <= 0.3 + 1e-9  # every route needs the 0.3 hypothesis edge


def test_evidence_path_preferred_over_shorter_hypothesis():
    # 1-hop hypothesis (0.3) vs 4-hop source-backed path (0.7**4 = 0.24).
    nodes = [{"id": "co", "type": "company", "name": "Co"}] + [
        {"id": x, "type": "industry", "name": x} for x in ("a", "b", "c", "t")]
    backed = {"verification": "source_backed", "evidence": [ev()]}
    g = KnowledgeGraph.from_dict({"nodes": nodes, "edges": [
        {"source": "co", "target": "t", "relation": "complements"},
        {"source": "co", "target": "a", "relation": "serves", **backed},
        {"source": "a", "target": "b", "relation": "supplies", **backed},
        {"source": "b", "target": "c", "relation": "supplies", **backed},
        {"source": "c", "target": "t", "relation": "supplies", **backed},
    ]})
    opp = next(o for o in discover(g, "co") if o.target == "t")
    assert opp.actionable and not opp.paths[0].hypotheses()
    assert opp.kind == "downstream"


def test_duplicate_edges_rejected():
    with pytest.raises(GraphError, match="duplicate edge"):
        small_graph([{"source": "cap", "target": "prob", "relation": "solves"}])


def test_external_ranking_is_cleaned():
    g = small_graph()
    case = make_case()
    dup = bm.ExternalRanking("dup", date(2020, 1, 1), {"c1": ["adj", "adj", "adj", "zzz"]})
    s = {x.ranker: x for x in bm.evaluate([case], g, {}, [dup], k=3)}["dup"]
    assert s.precision_at_k == pytest.approx(1 / 3)
    assert s.dropped_ids == 3


def test_empty_scores_are_null_and_k_validated():
    g = small_graph()
    llm = bm.ExternalRanking("llm", date(2030, 1, 1), {"c1": ["adj"]})
    s = {x.ranker: x for x in bm.evaluate([make_case()], g, {}, [llm], k=1)}["llm"]
    assert s.cases == 0 and s.precision_at_k is None and s.mrr is None
    with pytest.raises(ValueError):
        bm.evaluate([make_case()], g, bm.DEFAULT_RANKERS, [], k=0)


def test_unknown_case_ids_are_skipped_not_crashing():
    g = small_graph()
    bad = bm.Case("bad", "co", date(2024, 6, 1), ["adj", "nope"], {"adj": "success"})
    s = {x.ranker: x for x in bm.evaluate([bad], g, bm.DEFAULT_RANKERS, k=1)}
    assert s["similarity"].skipped_cases == ["bad"]


def test_graph_ranker_gets_no_credit_for_unreached_candidates():
    g = small_graph()
    case = bm.Case("c2", "co", date(2026, 6, 1), ["adj", "pol"], {"pol": "success"})
    assert "pol" not in bm.graph_ranker(case, g)


def test_own_substitute_is_not_a_threat():
    g = small_graph([
        {"source": "co", "target": "cap", "relation": "makes"},
        {"source": "cap", "target": "far", "relation": "substitutes"},
    ])
    assert "far" not in {t.source for t in threats(g, "co")}


# -- CLI and file loaders ------------------------------------------------------

def test_cli_commands_run_on_seed(capsys):
    import json
    from stratos.cli import main
    assert main(["validate", str(SEED)]) == 0
    assert main(["discover", str(SEED), "fabrica", "--json"]) == 0
    out = capsys.readouterr().out
    assert json.loads(out[out.index("["):])
    assert main(["threats", str(SEED), "fabrica"]) == 0
    assert main(["spillover", str(SEED), "evt_automation_subsidy", "--company", "fabrica"]) == 0


def test_cli_rejects_unknown_ids_and_dates_before_assertion():
    from stratos.cli import main
    with pytest.raises(SystemExit, match="not known in the graph"):
        main(["threats", str(SEED), "nope"])
    with pytest.raises(SystemExit, match="asserted later"):
        main(["discover", str(SEED), "fabrica", "--as-of", "2025-01-01"])


def test_benchmark_files_round_trip(tmp_path):
    import json
    graph = tmp_path / "g.json"
    graph.write_text(json.dumps({
        "nodes": [{"id": "co", "type": "company", "name": "Co"},
                  {"id": "a", "type": "industry", "name": "A"},
                  {"id": "b", "type": "industry", "name": "B"}],
        "edges": [{"source": "co", "target": "a", "relation": "complements",
                   "asserted_on": "2020-01-01"}]}))
    cases = tmp_path / "cases.json"
    cases.write_text(json.dumps({"cases": [{"id": "x", "company": "co",
        "decision_date": "2024-01-01", "candidates": ["a", "b"],
        "outcomes": {"a": "success", "b": "failure"}}]}))
    ranking = tmp_path / "r.json"
    ranking.write_text(json.dumps({"name": "llm", "knowledge_cutoff": None,
                                   "rankings": {"x": ["b", "a"]}}))
    ext = bm.load_ranking(ranking)
    assert ext.knowledge_cutoff is None
    scores = {s.ranker: s for s in bm.evaluate(bm.load_cases(cases),
              KnowledgeGraph.load(graph), bm.DEFAULT_RANKERS, [ext], k=1)}
    assert scores["graph"].precision_at_k == 1.0
    assert scores["llm"].contaminated_cases == ["x"]   # no cutoff -> contaminated
