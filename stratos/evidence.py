"""Qualified evidence: context-keyed compatibility gate and the public-repo guard.

Sector-agnostic. Adapted in spirit from the owner's report of
``Biomed-main/biomed/qualified_evidence.py`` (not available in this repo).
Implements the owner's contract (docs/specs/stratos-schema-v0.2.md section 2).
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

# The 8 mandatory context keys (owner's contract, spec v0.2 section 2.1, received 5 Dec 2026).
STRATOS_CONTEXT_KEYS = (
    "jurisdiction",
    "as_of_date",
    "sector_scope",
    "entity_role",
    "metric_type",
    "unit_basis",
    "currency_fx_basis",
    "verification_tier",
)
EXACT_MATCH_KEYS = ("jurisdiction", "sector_scope", "entity_role", "metric_type",
                    "unit_basis", "currency_fx_basis")
# Rank order; the owner's contract only checks the verified_primary case, this
# generalises it (secondary_screening is not satisfied by illustrative_assumption).
TIER_RANK = {"illustrative_assumption": 0, "secondary_screening": 1, "verified_primary": 2}

PUBLIC_TIER = "tier_1_public"
FORBIDDEN_TIERS = {"tier_2_company_assisted", "tier_3_enterprise_permissioned"}


def _overlap(a, b) -> bool:
    """Equality, except that a list on either side means 'any of'
    (e.g. a scheme with several eligible roles)."""
    sa = set(a) if isinstance(a, list) else {a}
    sb = set(b) if isinstance(b, list) else {b}
    return bool(sa & sb)


def _d(value) -> date | None:
    return date.fromisoformat(value) if value else None


def verify_evidence_compatibility(claim: dict, evidence: dict) -> dict:
    """Owner's verification contract (spec v0.2 section 2.2), checked in order:

    1. ``wrong_context``: a non-null exact-match key differs.
    2. ``incomplete_context``: any of the 8 keys is missing on either side.
    3. ``invalid_verification_tier``: tier outside the vocabulary.
    4. ``future_leakage``: evidence as_of_date after the claim's as_of_date.
    5. ``not_yet_effective`` / ``expired_evidence``: claim date outside the
       evidence's ``effective_from``/``effective_to``.
    6. ``unverified_source_tier``: evidence tier below the claim's required tier.
    Otherwise ``compatible``.
    """
    c, e = claim.get("context", {}), evidence.get("context", {})
    atom_id = evidence.get("atom_id") or evidence.get("id")

    def out(decision, fields):
        return {"atom": atom_id, "decision": decision, "fields": fields}

    bad = [k for k in EXACT_MATCH_KEYS
           if c.get(k) is not None and e.get(k) is not None and not _overlap(c[k], e[k])]
    if bad:
        return out("wrong_context", bad)
    missing = [k for k in STRATOS_CONTEXT_KEYS if not c.get(k) or not e.get(k)]
    if missing:
        return out("incomplete_context", missing)
    if c["verification_tier"] not in TIER_RANK or e["verification_tier"] not in TIER_RANK:
        return out("invalid_verification_tier", ["verification_tier"])
    claim_dt, ev_dt = _d(c["as_of_date"]), _d(e["as_of_date"])
    if ev_dt > claim_dt:
        return out("future_leakage", ["as_of_date"])
    start, end = _d(evidence.get("effective_from")), _d(evidence.get("effective_to"))
    if start and claim_dt < start:
        return out("not_yet_effective", ["effective_from"])
    if end and claim_dt > end:
        return out("expired_evidence", ["effective_to"])
    if TIER_RANK[e["verification_tier"]] < TIER_RANK[c["verification_tier"]]:
        return out("unverified_source_tier", ["verification_tier"])
    return out("compatible", [])


# --- public-repo guard -------------------------------------------------------

def _walk_guard(node, path: str, top: bool) -> None:
    if isinstance(node, dict):
        has_flag = "public_repo_allowed" in node or "data_tier" in node
        if top or has_flag:
            if node.get("public_repo_allowed") is not True:
                raise ValueError(f"{path or '<root>'}: public_repo_allowed must be the boolean true")
            tier = node.get("data_tier")
            if tier in FORBIDDEN_TIERS:
                raise ValueError(f"{path or '<root>'}: data_tier {tier} is not allowed in this public repo")
            if tier is not None and tier != PUBLIC_TIER:
                raise ValueError(f"{path or '<root>'}: unknown data_tier {tier!r}")
        for k, v in node.items():
            _walk_guard(v, f"{path}.{k}" if path else k, False)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk_guard(v, f"{path}[{i}]", False)


def assert_public(record) -> None:
    """Fail closed: the top-level record must say ``public_repo_allowed: true``;
    any nested record that carries a tier or the flag is checked too."""
    _walk_guard(record, "", True)


def load_public_json(path: str | Path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    try:
        assert_public(data)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from None
    return data
