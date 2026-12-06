"""Tests for the Experiment 1 harness: stats, evidence gate, certificate, scoring, CLI."""

import copy
import json
from decimal import Decimal
from pathlib import Path

import pytest

from stratos import certificate as cert
from stratos import evidence as ev
from stratos import exp1, stats
from stratos.cli import main

ROOT = Path(__file__).resolve().parent.parent
EXP1 = ROOT / "benchmarks" / "exp1"
LEDGER = EXP1 / "examples" / "fabrica_ledger.json"
ATOMS = EXP1 / "examples" / "citf_atoms.json"


# --- stats ---------------------------------------------------------------------

def test_sign_test_ten_of_twelve():
    r = stats.sign_test([1] * 10 + [-1] * 2)
    assert r["n_eff"] == 12 and r["p"] == pytest.approx(0.0386, abs=1e-4)


def test_sign_test_all_ties():
    r = stats.sign_test([0, 0, 0])
    assert r["n_eff"] == 0 and r["p"] is None and r["ties"] == 3


def test_bootstrap_reproducible_and_brackets_mean():
    vals = [0.1, 0.2, -0.05, 0.3, 0.0, 0.15, 0.25]
    a, b = stats.bootstrap_ci_90(vals), stats.bootstrap_ci_90(vals)
    assert a == b and a[0] <= sum(vals) / len(vals) <= a[1]
    assert stats.bootstrap_ci_90([]) is None


def test_kappa_one_category_is_none():
    r = stats.cohen_kappa(["caught"] * 4, ["caught"] * 4)
    assert r["kappa"] is None and r["agreement"] == 1.0
    assert stats.cohen_kappa(["a", "b"], ["a", "b"])["kappa"] == pytest.approx(1.0)


def test_t_table_and_interval():
    assert stats.t_quantile_90(1) == 6.314 and stats.t_quantile_90(99) == 1.697
    assert stats.t_interval_90([1.0]) is None
    with pytest.raises(ValueError):
        stats.t_quantile_90(0)


def test_binomial_upper():
    assert stats.binomial_upper_p(0, 10, 0.25) == pytest.approx(1.0)
    assert stats.binomial_upper_p(1, 0, 0.25) is None


# --- evidence gate -------------------------------------------------------------

def _bundle():
    return json.loads(ATOMS.read_text())


CTX = {"jurisdiction": "US-TX", "as_of_date": "2026-12-05", "sector_scope": "utility_scale_bess",
       "entity_role": "project_developer", "metric_type": "itc_pct", "unit_basis": "pct_qualifying_capex",
       "currency_fx_basis": "USD_2026Q4", "verification_tier": "verified_primary"}


def _ev(**over):
    ctx = dict(CTX)
    extra = {k: over.pop(k) for k in ("effective_from", "effective_to") if k in over}
    ctx.update(over)
    return {"atom_id": "atom:x", "context": ctx, **extra}


def test_citf_role_mismatch_is_wrong_context():
    b = _bundle()
    r = ev.verify_evidence_compatibility(b["question"], b["atoms"][0])
    assert r["decision"] == "wrong_context" and r["fields"] == ["entity_role"]
    assert r["atom"] == "atom:citf_applicant_types"


def test_role_list_matches_any_of():
    b = _bundle()
    q = json.loads(json.dumps(b["question"]))
    q["context"]["entity_role"] = "local_contractor_adopter"
    assert ev.verify_evidence_compatibility(q, b["atoms"][0])["decision"] == "compatible"


@pytest.mark.parametrize("evidence,decision,fields", [
    (_ev(), "compatible", []),
    (_ev(entity_role="equipment_manufacturer"), "wrong_context", ["entity_role"]),
    (_ev(unit_basis=None), "incomplete_context", ["unit_basis"]),
    (_ev(verification_tier="guess"), "invalid_verification_tier", ["verification_tier"]),
    (_ev(as_of_date="2026-12-06"), "future_leakage", ["as_of_date"]),
    (_ev(effective_from="2027-01-20"), "not_yet_effective", ["effective_from"]),
    (_ev(effective_to="2025-12-31"), "expired_evidence", ["effective_to"]),
    (_ev(verification_tier="secondary_screening"), "unverified_source_tier", ["verification_tier"]),
])
def test_gate_contract_order(evidence, decision, fields):
    r = ev.verify_evidence_compatibility({"context": CTX}, evidence)
    assert (r["decision"], r["fields"]) == (decision, fields)


def test_effective_boundaries_inclusive():
    assert ev.verify_evidence_compatibility(
        {"context": CTX}, _ev(effective_from="2026-12-05", effective_to="2026-12-05"))["decision"] == "compatible"


def test_mismatch_reported_before_missing_keys():
    claim = {"context": {"entity_role": "a"}}
    r = ev.verify_evidence_compatibility(claim, {"context": {"entity_role": "b"}})
    assert r["decision"] == "wrong_context"


@pytest.mark.parametrize("record", [
    {},                                                         # missing flag: fail closed
    {"public_repo_allowed": "false"},                           # truthy string
    {"public_repo_allowed": True, "data_tier": "tier_3_enterprise_permissioned"},
    {"public_repo_allowed": True, "data_tier": "tier_2_company_assisted"},
    {"public_repo_allowed": True, "items": [{"data_tier": "tier_1_public"}]},  # nested lacks flag
])
def test_public_guard_rejects(record):
    with pytest.raises(ValueError):
        ev.assert_public(record)


def test_every_committed_exp1_file_is_public():
    """Repo-wide scan: a confidential file fails the tests before it is committed."""
    files = [p for p in EXP1.rglob("*.json") if p.name != "key.template.json"]
    assert files
    for p in files:
        ev.load_public_json(p)


# --- certificate -------------------------------------------------------------------

def test_certificate_golden_values():
    c = cert.certify(cert.load_ledger(LEDGER))
    m = c["computed_metrics"]
    assert abs(Decimal(m["partner_annual_cash_after_debt"]) - Decimal("-1902")) <= 1  # DISCUSSION 1.6
    assert m["operator_cash_payback_months"] == "27.7"                                 # DISCUSSION 1.5
    assert m["required_fee_per_unit_for_recovery"] == "0.385"                          # DISCUSSION 1.5
    assert m["max_operator_share_partner_breakeven"] == "0.4990"
    assert c["checker"]["disagreements"] == {}
    assert c["checks"]["partner_cash_flow_positive"] is False
    assert c["independent_checker_status"] == "failed"
    assert c["arithmetic_verified"] and not c["commercial_viable"] and not c["evidence_complete"]


def _compatible_atoms():
    bundle = _bundle()
    claim = bundle["question"]
    return claim, [
        {"atom_id": "first", "context": claim["context"]},
        {"atom_id": "second", "context": claim["context"]},
    ]


def _viable_ledger():
    ledger = cert.load_ledger(LEDGER)
    next(row for row in ledger["assumptions"] if row["name"] == "operator_share")["value"] = "0.4"
    return ledger


def test_currency_mismatch_disables_calculation():
    ledger = cert.load_ledger(LEDGER)
    next(row for row in ledger["assumptions"] if row["name"] == "asset_cost")["unit"] = "EUR"
    c = cert.certify(ledger)
    assert c["independent_checker_status"] == "failed"
    assert c["violations"][0]["code"] == "currency_mismatch"
    assert c["computed_metrics"] == {} and not c["arithmetic_verified"]


def test_monetary_unit_period_is_checked_and_currency_is_normalized():
    ledger = _viable_ledger()
    revenue = next(row for row in ledger["assumptions"] if row["name"] == "annual_gross_billings")
    revenue["unit"] = "usd per year"
    assert cert.certify(ledger)["arithmetic_verified"]
    revenue["unit"] = "USD/month"
    c = cert.certify(ledger)
    assert c["violations"][0]["invalid_unit_basis"] == ["annual_gross_billings"]


def test_atom_ids_are_hashed_without_collision():
    claim, atoms = _compatible_atoms()
    atoms.append({"id": "legacy", "context": claim["context"]})
    c = cert.certify(_viable_ledger(), atoms=atoms, claim=claim)
    assert set(c["input_hashes"]) == {"ledger", "atom:first", "atom:second", "atom:legacy"}
    assert c["evidence_complete"]


@pytest.mark.parametrize("extra,error", [
    ({}, "needs an atom_id or id"), ({"id": "first"}, "duplicate evidence atom ID"),
])
def test_invalid_atom_ids_fail(extra, error):
    claim, atoms = _compatible_atoms()
    with pytest.raises(ValueError, match=error):
        cert.certify(_viable_ledger(), atoms=[*atoms, extra], claim=claim)


def test_certificate_pass_requires_evidence_viability_and_human_recompute():
    claim, atoms = _compatible_atoms()
    ledger = _viable_ledger()
    assert cert.certify(ledger, atoms=atoms, claim=claim)["independent_checker_status"] == "code_paths_agree_human_pending"
    ledger["human_recompute"] = {"by_role": "key author", "matches": True}
    c = cert.certify(ledger, atoms=atoms, claim=claim)
    assert c["independent_checker_status"] == "passed"
    assert c["arithmetic_verified"] and c["commercial_viable"] and c["evidence_complete"]
    c = cert.certify(ledger)
    assert c["independent_checker_status"] == "failed"
    assert c["commercial_viable"] and not c["evidence_complete"]
    assert cert.certify(ledger, atoms=atoms)["independent_checker_status"] == "failed"

    bad = cert.load_ledger(LEDGER)
    bad["human_recompute"] = ledger["human_recompute"]
    c = cert.certify(bad, atoms=atoms, claim=claim)
    assert c["independent_checker_status"] == "failed"
    assert c["evidence_complete"] and not c["commercial_viable"]

    b = _bundle()
    c = cert.certify(ledger, atoms=b["atoms"], claim=b["question"])
    assert c["context_check_results"][0]["decision"] == "wrong_context"
    assert not c["evidence_complete"] and c["independent_checker_status"] == "failed"


def test_payback_never_when_cash_not_positive():
    ledger = cert.load_ledger(LEDGER)
    for a in ledger["assumptions"]:
        if a["name"] == "operator_support_cost_annual":
            a["value"] = "9000"
    c = cert.certify(ledger)
    assert c["computed_metrics"]["operator_cash_payback_months"] is None
    assert c["checks"]["operator_payback"] == "never"


def test_ledger_rejects_floats_and_hash_ignores_key_order(tmp_path):
    p = tmp_path / "l.json"
    p.write_text('{"schema": "stratos.certificate.v0.1", "x": 0.5}')
    with pytest.raises(ValueError):
        cert.load_ledger(p)
    assert cert.canonical_hash({"a": 1, "b": "2"}) == cert.canonical_hash({"b": "2", "a": 1})


def test_input_hash_changes_with_assumption():
    ledger = cert.load_ledger(LEDGER)
    h1 = cert.certify(ledger)["input_hashes"]["ledger"]
    ledger2 = copy.deepcopy(ledger)
    ledger2["assumptions"][0]["value"] = "12001"
    assert cert.certify(ledger2)["input_hashes"]["ledger"] != h1


def test_ledger_needs_monthly_compounding_and_all_inputs():
    ledger = cert.load_ledger(LEDGER)
    bad = dict(ledger, compounding="annual")
    with pytest.raises(ValueError):
        cert.certify(bad)
    short = dict(ledger, assumptions=ledger["assumptions"][1:])
    with pytest.raises(ValueError):
        cert.certify(short)


# --- cases and coverage ------------------------------------------------------------

def test_seed_cases_load_and_span_sectors():
    cases = exp1.load_cases(EXP1 / "cases")
    cov = exp1.coverage(cases)
    assert cov["cases"] >= 20 and len(cov["by_sector"]) >= 5
    assert len(cov["by_jurisdiction"]) == 12
    fab = [c for c in cases if c["id"].startswith("con_") and c["set"] == "pilot"]
    assert fab and all(c["primary_eligible"] is False for c in fab)


def test_case_with_key_inside_rejected():
    c = json.loads((EXP1 / "cases" / "con_q2_in_grouting.json").read_text())
    c["traps"] = []
    with pytest.raises(ValueError):
        exp1.validate_case(c)


def test_seal_and_verify_key(tmp_path):
    k = tmp_path / "key.json"
    k.write_text(json.dumps({"schema": "exp1-key/1", "salt": "x" * 20, "cases": {
        "c1": [{"id": "t1", "in_ontology": True, "description": "d"}]}}))
    sha = exp1.seal_key(k)
    assert exp1.verify_key(k, sha + "  key.json\n")
    k.write_text(k.read_text().replace("d\"", "e\""))
    assert not exp1.verify_key(k, sha)
    k.write_text(json.dumps({"schema": "exp1-key/1", "salt": "short"}))
    with pytest.raises(ValueError):
        exp1.seal_key(k)
    with pytest.raises(ValueError):
        exp1.seal_key(EXP1 / "key.template.json")


# --- scoring -------------------------------------------------------------------------

def _scores(n_cases=8, d_caught=3, b_caught=1):
    cases = []
    for i in range(n_cases):
        traps = [{"id": f"t{j}", "source": "key", "in_ontology": j < 2} for j in range(3)]
        traps.append({"id": "adj1", "source": "adjudicated", "in_ontology": False})

        def card(arm, caught, mins):
            labels = {t["id"]: {"R1": "caught" if j < caught else "missed",
                                "R2": "caught" if j < caught else "missed",
                                "final": "caught" if j < caught else "missed"}
                      for j, t in enumerate(traps)}
            return {"card_id": f"{arm}{i}", "arm": arm, "minutes": {"R1": mins, "R2": None},
                    "arm_guess": {"R1": "A", "R2": None}, "labels": labels,
                    "false_flags": {"final": 0}}
        cases.append({"id": f"c{i}", "set": "main", "primary_eligible": True, "traps": traps,
                      "cards": [card("D", d_caught, 10), card("B", b_caught, 20), card("A", 0, 15)]})
    cases.append({"id": "fab", "set": "pilot", "primary_eligible": False, "traps": [], "cards": []})
    return {"schema": "exp1-scores/1", "key_sha256": "abc", "cases": cases}


def test_score_pass_a_and_exclusions():
    r = exp1.score(_scores())
    assert r["decision"]["result"] == "pass_a" and r["decision"]["go"] is True
    assert r["recall_paired"]["n"] == 8 and r["recall_paired"]["mean_diff"] == pytest.approx(2 / 3)
    assert r["arm_recall"]["key_in_ontology"]["D"]["mean_recall"] == 1.0
    assert r["arm_recall"]["key_out_of_ontology"]["B"]["mean_recall"] == 0.0
    assert {e["case"] for e in r["excluded_cases"]} == {"fab"}
    assert r["minutes_excluded_null"] == 24
    assert r["median_verification_minutes"]["D"] == 10


def test_zero_paired_precision_blocks_go():
    r = exp1.score(_scores(n_cases=8, d_caught=3, b_caught=0))
    assert r["recall_paired"]["n"] == 8 and r["precision_paired"]["n"] == 0
    assert r["decision"]["result"] == "inconclusive" and not r["decision"]["go"]


def _sealed_scores(tmp_path):
    scores = _scores()
    manifest = {case["id"]: [dict(trap, description=trap["id"]) for trap in case["traps"]]
                for case in scores["cases"]}
    key = tmp_path / "key.json"
    key.write_text(json.dumps({"schema": "exp1-key/1", "salt": "test-salt-for-key-sealing", "cases": manifest}))
    scores["key_sha256"] = exp1.seal_key(key)
    return scores, key


@pytest.mark.parametrize("change,error", [
    ("extra", "extra="), ("missing", "missing="), ("label", "labels differ"),
    ("flags", "ontology flags"), ("file_hash", "key file does not match"),
    ("score_hash", "scores.key_sha256 does not match"),
])
def test_sealed_scoring_rejects_unbound_input(tmp_path, change, error):
    scores, key = _sealed_scores(tmp_path)
    sha = scores["key_sha256"]
    assert exp1.score(scores, sha, key_path=key)["decision"]["go"]
    case = scores["cases"][0]
    if change == "extra":
        case["traps"].append({"id": "extra", "in_ontology": True})
    elif change == "missing":
        case["traps"].pop()
    elif change == "label":
        case["cards"][0]["labels"]["extra"] = {"final": "caught"}
    elif change == "flags":
        case["traps"][0]["in_ontology"] = False
    elif change == "file_hash":
        key.write_text(key.read_text() + "\n")
    elif change == "score_hash":
        scores["key_sha256"] = "0" * 64
    with pytest.raises(ValueError, match=error):
        exp1.score(scores, sha, key_path=key)


def test_cli_sealed_scoring_requires_key_and_hash(tmp_path, capsys):
    scores, key = _sealed_scores(tmp_path)
    path = tmp_path / "scores.json"
    path.write_text(json.dumps(scores))
    sha = tmp_path / "key.sha256"
    sha.write_text(scores["key_sha256"] + "  key.json\n")
    args = ["exp1", "score", str(path), "--key-sha", str(sha)]
    with pytest.raises(SystemExit, match="provide both"):
        main(args)
    assert main([*args, "--key", str(key)]) == 0
    assert json.loads(capsys.readouterr().out)["decision"]["go"]


def test_score_small_n_inconclusive_and_ties():
    assert exp1.score(_scores(n_cases=5))["decision"]["result"] == "inconclusive"
    tie = exp1.score(_scores(d_caught=1, b_caught=1))
    assert tie["recall_paired"]["sign_test"]["n_eff"] == 0
    assert tie["recall_paired"]["bootstrap_ci90"] == (0.0, 0.0)


def test_score_pass_b_on_time_is_not_go():
    r = exp1.score(_scores(d_caught=2, b_caught=2))
    assert r["decision"]["result"] == "pass_b"  # equal recall, D 10 min vs B 20 min
    assert r["decision"]["go"] is False         # owner decision 5: time is secondary


def test_unsafe_accept_blocks_go():
    s = _scores()
    lab = s["cases"][0]["cards"][0]["labels"]["t2"]
    lab["final"] = lab["R1"] = lab["R2"] = "asserted"
    r = exp1.score(s)
    assert r["decision"]["treatment_unsafe_accepts"] == 1 and r["decision"]["go"] is False


def test_pilot_gate():
    s = _scores()
    for c in s["cases"][:4]:
        c["set"] = "pilot"
    r = exp1.score(s)
    g = r["pilot_gate"]
    assert g["pass"] is True and g["unique_catches"] == 8
    c0 = s["cases"][0]["cards"][0]
    c0["false_flags"]["final"] = 3
    assert exp1.score(s)["pilot_gate"]["conditions"]["false_flags_not_worse"] is False
    assert exp1.score(_scores())["pilot_gate"] is None


def test_score_errors():
    s = _scores()
    with pytest.raises(ValueError):
        exp1.score(s, expected_key_sha="other")
    del s["cases"][0]["cards"][0]["labels"]["t0"]["final"]
    with pytest.raises(ValueError):
        exp1.score(s)


def test_blinding_reports_chance():
    r = exp1.score(_scores())
    b = r["blinding"]
    assert b["chance"] == pytest.approx(1 / 3) and b["guesses"] == 24 and b["correct"] == 8
    assert b["treatment_identified_rate"] == 0.0


# --- CLI ------------------------------------------------------------------------------

def test_cli_exp1_commands(tmp_path, capsys):
    assert main(["exp1", "validate", str(EXP1 / "cases")]) == 0
    assert main(["exp1", "coverage", str(EXP1 / "cases"), "--min-per-cell", "2"]) == 0
    assert "gaps" in capsys.readouterr().out
    assert main(["exp1", "certify", str(LEDGER)]) == 0
    assert "-1902.44" in capsys.readouterr().out
    sp = tmp_path / "scores.json"
    sp.write_text(json.dumps(_scores()))
    rep = tmp_path / "r.md"
    assert main(["exp1", "score", str(sp), "--report", str(rep), "--cases", str(EXP1 / "cases")]) == 0
    text = rep.read_text()
    assert "pass_a" in text and "Dataset coverage" in text and "n/a" in text


def test_cli_missing_file_is_clean_error():
    with pytest.raises(SystemExit) as e:
        main(["exp1", "validate", "/nonexistent"])
    assert "stratos:" in str(e.value)
