"""Experiment 1: blinded error-catching benchmark (sector-agnostic).

Plan: docs/plans/exp1-blinded-error-catching.md (with the CEO and Eng
amendments). This module loads and validates cases, reports dataset
coverage so the case set can grow evenly across sectors, seals and checks
the error key, and scores reviewer labels.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

from . import stats
from .evidence import assert_public

CASE_SCHEMA = "exp1-case/1"
KEY_SCHEMA = "exp1-key/1"
SCORES_SCHEMA = "exp1-scores/1"
TEMPLATES = {
    "Q1": "policy and subsidy beneficiaries",
    "Q2": "substitution vulnerability",
    "Q3": "complementary growth and 1-2 hop spillovers",
    "Q4": "transferable capabilities and patents",
    "Q5": "certified unit economics",
}
SETS = {"pilot", "main"}
LABELS = {"caught", "missed", "asserted"}
SLUG = re.compile(r"^[a-z0-9][a-z0-9_]*$")
ISO = re.compile(r"^[A-Z]{2}(-[A-Z0-9]{1,3})?$")
SOURCE_STATUS = {"to_collect", "collected", "verified", "unreachable"}


# --- cases -------------------------------------------------------------------

def validate_case(c: dict, where: str = "case") -> dict:
    assert_public(c)
    if c.get("schema") != CASE_SCHEMA:
        raise ValueError(f"{where}: schema must be {CASE_SCHEMA!r}")
    for f in ("id", "sector", "template", "jurisdictions", "as_of", "question", "set"):
        if f not in c:
            raise ValueError(f"{where}: missing {f!r}")
    if not SLUG.match(c["id"]) or not SLUG.match(c["sector"]):
        raise ValueError(f"{where}: id and sector must be lower-case slugs")
    if c["template"] not in TEMPLATES:
        raise ValueError(f"{where}: template must be one of {sorted(TEMPLATES)}")
    if not c["jurisdictions"] or not all(isinstance(j, str) and ISO.match(j) for j in c["jurisdictions"]):
        raise ValueError(f"{where}: jurisdictions must be ISO codes like 'AU' or 'HK'")
    date.fromisoformat(c["as_of"])
    if c["set"] not in SETS:
        raise ValueError(f"{where}: set must be pilot or main")
    if not isinstance(c.get("primary_eligible", True), bool):
        raise ValueError(f"{where}: primary_eligible must be true or false")
    for i, s in enumerate(c.get("source_pack", [])):
        if "url" not in s or s.get("status") not in SOURCE_STATUS:
            raise ValueError(f"{where}: source_pack[{i}] needs url and a status in {sorted(SOURCE_STATUS)}")
        if s["status"] in ("collected", "verified"):
            date.fromisoformat(s.get("retrieved_on", ""))
    if any(k in c for k in ("traps", "key", "answers")):
        raise ValueError(f"{where}: case files must not contain the error key (keep it sealed)")
    return c


def load_cases(directory: str | Path) -> list[dict]:
    d = Path(directory)
    files = sorted(d.glob("*.json"))
    if not files:
        raise ValueError(f"no case files in {d}")
    cases, seen = [], set()
    for f in files:
        c = validate_case(json.loads(f.read_text(encoding="utf-8")), str(f))
        if c["id"] in seen:
            raise ValueError(f"{f}: duplicate case id {c['id']!r}")
        if f.stem != c["id"]:
            raise ValueError(f"{f}: file name must equal the case id")
        seen.add(c["id"])
        cases.append(c)
    return cases


def coverage(cases: list[dict], min_per_cell: int = 1) -> dict:
    """Counts by sector, template, jurisdiction and set, plus the
    sector x template cells below ``min_per_cell`` (what to add next)."""
    sectors = sorted({c["sector"] for c in cases})
    cell = Counter((c["sector"], c["template"]) for c in cases)
    gaps = [{"sector": s, "template": t, "have": cell[(s, t)], "need": min_per_cell}
            for s in sectors for t in sorted(TEMPLATES) if cell[(s, t)] < min_per_cell]
    sources = Counter(s["status"] for c in cases for s in c.get("source_pack", []))
    return {
        "cases": len(cases),
        "by_set": dict(sorted(Counter(c["set"] for c in cases).items())),
        "by_sector": dict(sorted(Counter(c["sector"] for c in cases).items())),
        "by_template": dict(sorted(Counter(c["template"] for c in cases).items())),
        "by_jurisdiction": dict(sorted(Counter(j for c in cases for j in c["jurisdictions"]).items())),
        "primary_eligible_main": sum(1 for c in cases if c["set"] == "main" and c.get("primary_eligible", True)),
        "sources_by_status": dict(sorted(sources.items())),
        "gaps": gaps,
    }


# --- sealed key ----------------------------------------------------------------

def _trap_manifest(traps: list[dict], where: str) -> dict:
    manifest = {}
    for trap in traps:
        trap_id = trap.get("id")
        source = trap.get("source", "key")
        if not isinstance(trap_id, str) or not trap_id or trap_id in manifest:
            raise ValueError(f"{where}: trap IDs must be non-empty and unique")
        if type(trap.get("in_ontology")) is not bool or source not in ("key", "adjudicated"):
            raise ValueError(f"{where}: trap {trap_id} needs valid in_ontology and source fields")
        manifest[trap_id] = (trap["in_ontology"], source)
    return manifest


def _key_manifest(raw: bytes) -> dict:
    key = json.loads(raw)
    if not isinstance(key, dict) or key.get("schema") != KEY_SCHEMA:
        raise ValueError(f"key schema must be {KEY_SCHEMA!r}")
    salt = key.get("salt", "")
    if not isinstance(salt, str) or len(salt) < 16 or salt.upper().startswith("REPLACE"):
        raise ValueError("key needs a random 'salt' of at least 16 characters (not the template value)")
    cases = key.get("cases")
    if not isinstance(cases, dict) or not cases:
        raise ValueError("key needs a non-empty cases manifest")
    for cid, traps in cases.items():
        if not isinstance(traps, list) or any(not isinstance(t, dict) or
               not isinstance(t.get("description"), str) or not t["description"].strip() for t in traps):
            raise ValueError(f"key case {cid}: each trap needs a description")
    return {cid: _trap_manifest(traps, f"key case {cid}") for cid, traps in cases.items()}


def _sealed_digest(expected_sha: str) -> str:
    match = re.fullmatch(r"([0-9a-fA-F]{64})(?:[ \t]+[^\r\n]+)?", expected_sha.strip())
    if match is None:
        raise ValueError("expected one sealed SHA-256 digest")
    return match.group(1).lower()


def seal_key(path: str | Path) -> str:
    """SHA-256 of the key file's exact bytes, after checking its form."""
    raw = Path(path).read_bytes()
    _key_manifest(raw)
    return hashlib.sha256(raw).hexdigest()


def verify_key(path: str | Path, expected_sha: str) -> bool:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest() == _sealed_digest(expected_sha)


def _bind_key(data: dict, expected_key_sha: str, key_path: str | Path) -> None:
    expected = _sealed_digest(expected_key_sha)
    raw = Path(key_path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("key file does not match the sealed key hash")
    if data.get("key_sha256") != expected:
        raise ValueError("scores.key_sha256 does not match the sealed key hash")
    manifest = _key_manifest(raw)
    seen = set()
    for case in data.get("cases", []):
        cid = case["id"]
        if cid in seen or cid not in manifest:
            raise ValueError(f"duplicate or unsealed scored case: {cid}")
        seen.add(cid)
        traps = _trap_manifest(case.get("traps", []), f"scores case {cid}")
        expected_traps = manifest[cid]
        if traps != expected_traps:
            extra, missing = sorted(traps.keys() - expected_traps.keys()), sorted(expected_traps.keys() - traps.keys())
            raise ValueError(f"case {cid}: scored traps differ from sealed key (extra={extra}, missing={missing}; "
                             "check trap source and ontology flags if IDs match)")
        for card in case.get("cards", []):
            if set(card.get("labels", {})) != set(traps):
                raise ValueError(f"case {cid}: card {card.get('card_id', '?')} labels differ from sealed trap IDs")
    if missing_cases := manifest.keys() - seen:
        raise ValueError(f"scores are missing sealed cases: {', '.join(sorted(missing_cases))}")


# --- scoring ---------------------------------------------------------------------

def _final(labels: dict, trap: str, card: str) -> str:
    entry = labels.get(trap)
    if not entry or entry.get("final") not in LABELS:
        raise ValueError(f"card {card}: trap {trap} has no valid final label")
    return entry["final"]


def _card_metrics(card: dict, traps: list[dict], subset) -> dict:
    chosen = [t for t in traps if subset(t)]
    if not chosen:
        return {"recall": None, "precision": None, "asserted": None}
    finals = [_final(card.get("labels", {}), t["id"], card.get("card_id", "?")) for t in chosen]
    caught = finals.count("caught")
    ff = card.get("false_flags", {}).get("final")
    if ff is None or ff < 0:
        raise ValueError(f"card {card.get('card_id')}: false_flags.final is required")
    flagged = caught + ff
    return {"recall": caught / len(chosen),
            "precision": None if flagged == 0 else caught / flagged,
            "asserted": finals.count("asserted")}


def _paired(per_case: dict, a: str, b: str, metric: str) -> list[float]:
    out = []
    for arms in per_case.values():
        x, y = arms.get(a, {}).get(metric), arms.get(b, {}).get(metric)
        if x is not None and y is not None:
            out.append(x - y)
    return out


def _summary(diffs: list[float]) -> dict:
    n = len(diffs)
    res = {"n": n, "mean_diff": (sum(diffs) / n) if n else None,
           "sign_test": stats.sign_test(diffs)}
    if n < stats.MIN_N:
        res.update({"bootstrap_ci90": None, "t_ci90": None, "note": f"n < {stats.MIN_N}: no interval"})
    else:
        res.update({"bootstrap_ci90": stats.bootstrap_ci_90(diffs), "t_ci90": stats.t_interval_90(diffs)})
    return res


def score(data: dict, expected_key_sha: str | None = None, *, key_path: str | Path | None = None) -> dict:
    if data.get("schema") != SCORES_SCHEMA:
        raise ValueError(f"scores schema must be {SCORES_SCHEMA!r}")
    if (expected_key_sha is None) != (key_path is None):
        raise ValueError("provide both the sealed key hash and the key manifest for sealed scoring")
    if key_path is not None:
        _bind_key(data, expected_key_sha, key_path)
    treat = data.get("primary", {}).get("treatment", "D")
    ctrl = data.get("primary", {}).get("control", "B")

    subsets = {
        "key": lambda t: t.get("source", "key") == "key",
        "key_in_ontology": lambda t: t.get("source", "key") == "key" and t.get("in_ontology") is True,
        "key_out_of_ontology": lambda t: t.get("source", "key") == "key" and t.get("in_ontology") is False,
        "adjudicated": lambda t: t.get("source") == "adjudicated",
    }
    per_subset = {name: {} for name in subsets}
    minutes: dict[str, list[float]] = {}
    excluded_minutes = 0
    pair_r1, pair_r2 = [], []
    guesses = Counter()
    d_identified = [0, 0]
    excluded_cases = []
    arms_seen = set()
    asserted_primary: Counter = Counter()
    pilot = {"asserted": Counter(), "false_flags": Counter(), "cards": Counter(), "unique_catches": 0}

    for case in data.get("cases", []):
        cid = case["id"]
        traps = case.get("traps", [])
        primary = case.get("set") == "main" and case.get("primary_eligible", True)
        if not any(subsets["key"](t) for t in traps):
            excluded_cases.append({"case": cid, "reason": "no key errors"})
        key_traps = [t["id"] for t in traps if subsets["key"](t)]
        finals_by_arm = {}
        for card in case.get("cards", []):
            labels = card.get("labels", {})
            finals_by_arm[card["arm"]] = {t: _final(labels, t, card.get("card_id", "?")) for t in key_traps}
            n_asserted = sum(1 for v in finals_by_arm[card["arm"]].values() if v == "asserted")
            if primary:
                asserted_primary[card["arm"]] += n_asserted
            if case.get("set") == "pilot":
                pilot["asserted"][card["arm"]] += n_asserted
                pilot["false_flags"][card["arm"]] += card.get("false_flags", {}).get("final") or 0
                pilot["cards"][card["arm"]] += 1
        if case.get("set") == "pilot" and treat in finals_by_arm and ctrl in finals_by_arm:
            pilot["unique_catches"] += sum(1 for t in key_traps if finals_by_arm[treat][t] == "caught"
                                           and finals_by_arm[ctrl][t] != "caught")
        for card in case.get("cards", []):
            arm = card["arm"]
            arms_seen.add(arm)
            for name, pred in subsets.items():
                if primary or name == "adjudicated":
                    per_subset[name].setdefault(cid, {})[arm] = _card_metrics(card, traps, pred)
            for who, mins in card.get("minutes", {}).items():
                if mins is None:
                    excluded_minutes += 1
                else:
                    minutes.setdefault(arm, []).append(float(mins))
            for tid, lab in card.get("labels", {}).items():
                if lab.get("R1") in LABELS and lab.get("R2") in LABELS:
                    pair_r1.append(lab["R1"])
                    pair_r2.append(lab["R2"])
            for who, guess in card.get("arm_guess", {}).items():
                if guess is None:
                    continue
                guesses["total"] += 1
                guesses["correct"] += int(guess == arm)
                if arm == treat:
                    d_identified[1] += 1
                    d_identified[0] += int(guess == arm)
        if not primary:
            excluded_cases.append({"case": cid, "reason": "not in the primary set (pilot or excluded)"})

    def arm_means(table):
        out = {}
        for arm in sorted(arms_seen):
            vals = [m[arm]["recall"] for m in table.values() if arm in m and m[arm]["recall"] is not None]
            out[arm] = {"mean_recall": (sum(vals) / len(vals)) if vals else None, "n": len(vals)}
        return out

    key_table = per_subset["key"]
    recall = _summary(_paired(key_table, treat, ctrl, "recall"))
    precision = _summary(_paired(key_table, treat, ctrl, "precision"))
    others = {arm: _summary(_paired(key_table, treat, arm, "recall"))
              for arm in sorted(arms_seen - {treat, ctrl})}
    med = {arm: stats.median(v) for arm, v in sorted(minutes.items())}
    n_arms = len(arms_seen) or 1
    blinding = {"guesses": guesses["total"], "correct": guesses["correct"],
                "chance": 1 / n_arms,
                "p_above_chance": stats.binomial_upper_p(guesses["correct"], guesses["total"], 1 / n_arms),
                "treatment_identified_rate": (d_identified[0] / d_identified[1]) if d_identified[1] else None}

    decision = _decide(recall, precision, med.get(treat), med.get(ctrl))
    decision["treatment_unsafe_accepts"] = asserted_primary.get(treat, 0)
    # Owner decision 5 (2026-12-05): catching errors is primary, with zero unsafe
    # accepts; lower verification time (pass_b) is secondary and is not a "go".
    decision["go"] = decision["result"] == "pass_a" and asserted_primary.get(treat, 0) == 0
    pilot_gate = None
    if pilot["cards"][treat] and pilot["cards"][ctrl]:
        ff_t = pilot["false_flags"][treat] / pilot["cards"][treat]
        ff_c = pilot["false_flags"][ctrl] / pilot["cards"][ctrl]
        conds = {"no_unsafe_accepts": pilot["asserted"][treat] == 0,
                 "false_flags_not_worse": ff_t <= ff_c,
                 "catches_one_control_missed": pilot["unique_catches"] >= 1}
        pilot_gate = {"conditions": conds, "pass": all(conds.values()),
                      "false_flags_per_card": {treat: ff_t, ctrl: ff_c},
                      "unique_catches": pilot["unique_catches"]}
    return {
        "primary": {"treatment": treat, "control": ctrl},
        "decision": decision,
        "pilot_gate": pilot_gate,
        "unsafe_accepts_primary": dict(sorted(asserted_primary.items())),
        "recall_paired": recall,
        "precision_paired": precision,
        "recall_vs_other_arms": others,
        "arm_recall": {name: arm_means(t) for name, t in per_subset.items()},
        "median_verification_minutes": med,
        "minutes_excluded_null": excluded_minutes,
        "kappa": stats.cohen_kappa(pair_r1, pair_r2),
        "blinding": blinding,
        "excluded_cases": excluded_cases,
        "environment": stats.environment(),
    }


NON_INFERIORITY = -0.10
TIME_SAVING = 0.30


def _decide(recall: dict, precision: dict, t_minutes, c_minutes) -> dict:
    ci = recall.get("bootstrap_ci90")
    if ci is None:
        return {"result": "inconclusive", "why": recall.get("note", "no interval")}
    p_ci = precision.get("bootstrap_ci90")
    if precision["n"] < stats.MIN_N or p_ci is None:
        return {"result": "inconclusive", "why": f"need at least {stats.MIN_N} paired precision scores"}
    precision_ok = p_ci[0] > NON_INFERIORITY
    if ci[0] > 0 and precision_ok:
        return {"result": "pass_a", "why": "recall CI above 0 and precision not worse"}
    time_ok = (t_minutes is not None and c_minutes not in (None, 0)
               and t_minutes <= (1 - TIME_SAVING) * c_minutes)
    if ci[0] > NON_INFERIORITY and precision_ok and time_ok:
        return {"result": "pass_b", "why": "recall non-inferior and verification time at least 30% lower"}
    if ci[1] < 0:
        return {"result": "fail", "why": "control beats treatment on recall"}
    return {"result": "inconclusive", "why": "counts as fail for the go/no-go (plan §Primary measures)"}


def report_markdown(result: dict, cov: dict | None = None) -> str:
    def f(x, nd=3):
        if x is None:
            return "n/a"
        if isinstance(x, (tuple, list)):
            return "[" + ", ".join(f(v, nd) for v in x) + "]"
        return f"{x:.{nd}f}" if isinstance(x, float) else str(x)

    p = result["primary"]
    lines = ["# Experiment 1 report", "",
             f"Decision: **{result['decision']['result']}** ({result['decision']['why']}); "
             f"go: **{result['decision']['go']}**; treatment unsafe accepts: "
             f"{result['decision']['treatment_unsafe_accepts']}", "",
             "Pilot gate: " + ("n/a (no pilot cards)" if not result["pilot_gate"] else
                               f"**{'pass' if result['pilot_gate']['pass'] else 'fail'}** "
                               f"{result['pilot_gate']['conditions']}"), "",
             f"## Primary: {p['treatment']} vs {p['control']} (key errors, primary cases)", "",
             "| measure | n | mean diff | bootstrap 90% CI | t 90% CI | sign test p |",
             "|---|---|---|---|---|---|"]
    for name in ("recall_paired", "precision_paired"):
        r = result[name]
        lines.append(f"| {name.split('_')[0]} | {r['n']} | {f(r['mean_diff'])} | {f(r['bootstrap_ci90'])} | "
                     f"{f(r['t_ci90'])} | {f(r['sign_test']['p'])} |")
    for arm, r in result["recall_vs_other_arms"].items():
        lines.append(f"| recall vs {arm} | {r['n']} | {f(r['mean_diff'])} | {f(r['bootstrap_ci90'])} | "
                     f"{f(r['t_ci90'])} | {f(r['sign_test']['p'])} |")
    arms = sorted({a for t in result["arm_recall"].values() for a in t})
    lines += ["", "## Mean recall by arm", "", "| subset | " + " | ".join(arms) + " |"]
    lines.append("|---" * (len(arms) + 1) + "|")
    for name, t in result["arm_recall"].items():
        lines.append(f"| {name} | " + " | ".join(f"{f(t[a]['mean_recall'])} (n={t[a]['n']})" for a in arms) + " |")
    b = result["blinding"]
    k = result["kappa"]
    lines += ["", "## Reliability and blinding", "",
              f"- Cohen's kappa: {f(k['kappa'])} (raw agreement {f(k['agreement'])}, n={k['n']})",
              f"- Arm guesses correct: {b['correct']}/{b['guesses']} (chance {f(b['chance'])}, "
              f"P(at least this many by chance) = {f(b['p_above_chance'])})",
              f"- Treatment identified rate: {f(b['treatment_identified_rate'])}",
              f"- Median verification minutes: " + ", ".join(f"{a} {f(m, 1)}" for a, m in result["median_verification_minutes"].items())
              + f" ({result['minutes_excluded_null']} null entries excluded)", ""]
    if result["excluded_cases"]:
        lines += ["## Excluded cases", ""] + [f"- {e['case']}: {e['reason']}" for e in result["excluded_cases"]] + [""]
    if cov:
        lines += ["## Dataset coverage", "", "```", json.dumps(cov, indent=1), "```", ""]
    env = result["environment"]
    lines.append(f"Python {env['python']}; bootstrap {env['bootstrap_resamples']} resamples, seed {env['bootstrap_seed']}.")
    return "\n".join(lines) + "\n"
