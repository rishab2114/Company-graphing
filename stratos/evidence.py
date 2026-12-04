"""Qualified evidence: context-keyed compatibility gate and the public-repo guard.

Sector-agnostic. Adapted in spirit from the owner's report of
``Biomed-main/biomed/qualified_evidence.py`` (not available in this repo).
The exact key list in the owner's spec v0.2 was lost in transit, so the
eight keys below are PROVISIONAL (see docs/specs/stratos-schema-v0.2.md).
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

# Provisional 8 mandatory context keys.
STRATOS_CONTEXT_KEYS = (
    "jurisdiction",        # ISO country, optionally -subregion
    "entity_role",         # e.g. local_contractor_adopter, foreign_oem_supplier
    "sector_scope",        # narrow work scope, e.g. commercial_new_build_tile_grouting
    "unit_basis",          # e.g. annual_accepted_m2 vs advertised_peak_m2_hr
    "metric_type",         # e.g. loaded_labour_rate, grant_cap, wage_median
    "currency",            # ISO 4217
    "effective_window",    # atom: [from, to]; question: as_of date
    "verification_tier",   # verified_primary > secondary > analyst_hypothesis
)

TIER_RANK = {"analyst_hypothesis": 0, "secondary": 1, "verified_primary": 2}

PUBLIC_TIER = "tier_1_public"
FORBIDDEN_TIERS = {"tier_2_company_assisted", "tier_3_enterprise_permissioned"}


def _check_key(key: str, atom_ctx: dict, want) -> str:
    """Return 'match', 'mismatch' or 'unknown' for one key."""
    have = atom_ctx.get(key)
    if key == "effective_window":
        if have is None:
            return "unknown"
        when = date.fromisoformat(want)
        start = date.fromisoformat(have[0]) if have[0] else None
        end = date.fromisoformat(have[1]) if have[1] else None
        if start is None:
            return "unknown"
        return "match" if start <= when and (end is None or when <= end) else "mismatch"
    if key == "verification_tier":
        if have not in TIER_RANK:
            return "unknown"
        return "match" if TIER_RANK[have] >= TIER_RANK[want] else "mismatch"
    if have is None:
        return "unknown"
    have_set = set(have) if isinstance(have, list) else {have}
    want_set = set(want) if isinstance(want, list) else {want}
    return "match" if have_set & want_set else "mismatch"


def verify_evidence_compatibility(atom: dict, question: dict) -> dict:
    """Compare an atom's context with the context a question needs.

    ``atom``: ``{"id", "context": {...}}``. ``question``: ``{"context": {...}}``;
    only keys present in the question are checked. Any mismatch gives
    ``wrong_context``; otherwise any unknown gives ``unverified``; otherwise
    ``compatible``. ``fields`` lists the keys that decided it.
    """
    want_ctx = question.get("context", {})
    unknown_keys = [k for k in want_ctx if k not in STRATOS_CONTEXT_KEYS]
    if unknown_keys:
        raise ValueError(f"question uses keys outside STRATOS_CONTEXT_KEYS: {unknown_keys}")
    atom_ctx = atom.get("context", {})
    per_key = {k: _check_key(k, atom_ctx, v) for k, v in want_ctx.items()}
    bad = sorted(k for k, r in per_key.items() if r == "mismatch")
    if bad:
        return {"atom": atom.get("id"), "decision": "wrong_context", "fields": bad, "per_key": per_key}
    unk = sorted(k for k, r in per_key.items() if r == "unknown")
    if unk:
        return {"atom": atom.get("id"), "decision": "unverified", "fields": unk, "per_key": per_key}
    return {"atom": atom.get("id"), "decision": "compatible", "fields": [], "per_key": per_key}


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
