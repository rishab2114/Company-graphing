"""Economic certificate (E01-style) for one asset-financing unit-economics check.

Sector-agnostic: an "asset" (robot, machine, battery, vehicle) earns usage
billings that are split between an operator (e.g. the OEM) and a partner who
owns or finances the asset. Two separate code paths compute the metrics:

* path 1: ``Decimal`` arithmetic with the closed-form annuity payment;
* path 2: ``float`` arithmetic with a month-by-month loan loop (payment
  found by bisection, no annuity formula).

They must agree within one cent. ``independent_checker_status`` is
``passed`` only when, in addition, a person other than the operator of
the STRATOS arm has recomputed the metrics from the ledger
(``human_recompute``), as required by the Exp1 Eng review.
"""

from __future__ import annotations

import hashlib
import json
import re
from decimal import ROUND_HALF_EVEN, Decimal, getcontext
from pathlib import Path

from .evidence import verify_evidence_compatibility

getcontext().prec = 34

SCHEMA = "stratos.certificate.v0.1"
REQUIRED = ("asset_cost", "annual_rate", "loan_months", "annual_gross_billings",
            "operator_share", "partner_direct_cost_annual", "operator_support_cost_annual")
OPTIONAL = ("recovery_months", "monthly_service_cost", "monthly_units",
            "fleet_size", "production_capacity")
MONEY_BASIS = {
    "asset_cost": "",
    "annual_gross_billings": "/year",
    "partner_direct_cost_annual": "/year",
    "operator_support_cost_annual": "/year",
    "monthly_service_cost": "/month",
}
BASIS_ALIASES = {"/yr": "/year", "/annum": "/year", "/mo": "/month"}
CENT = Decimal("0.01")
TOLERANCE = Decimal("0.01")


def _no_float(text: str):
    raise ValueError("JSON floats are not allowed in a ledger; write numbers as strings")


def canonical_hash(obj) -> str:
    data = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def load_ledger(path: str | Path) -> dict:
    text = Path(path).read_text(encoding="utf-8")
    return json.loads(text, parse_float=_no_float,
                      parse_constant=lambda c: _no_float(c))


def _values(ledger: dict) -> dict[str, Decimal]:
    if ledger.get("schema") != SCHEMA:
        raise ValueError(f"ledger schema must be {SCHEMA!r}")
    if ledger.get("compounding") != "monthly":
        raise ValueError("ledger must state compounding: 'monthly' (rate/12)")
    out: dict[str, Decimal] = {}
    for item in ledger.get("assumptions", []):
        name = item.get("name")
        if name not in REQUIRED + OPTIONAL:
            raise ValueError(f"unknown assumption {name!r}")
        if name in out:
            raise ValueError(f"duplicate assumption {name!r}")
        for field in ("value", "unit", "source"):
            if field not in item:
                raise ValueError(f"assumption {name!r} lacks {field!r}")
        raw = item["value"]
        if isinstance(raw, bool) or not isinstance(raw, (str, int)):
            raise ValueError(f"assumption {name!r}: value must be a string or integer")
        out[name] = Decimal(str(raw))
    missing = [n for n in REQUIRED if n not in out]
    if missing:
        raise ValueError(f"ledger lacks assumptions: {missing}")
    if not (Decimal(0) <= out["operator_share"] <= Decimal(1)):
        raise ValueError("operator_share must be between 0 and 1")
    if out["loan_months"] <= 0 or out["loan_months"] != out["loan_months"].to_integral_value():
        raise ValueError("loan_months must be a positive whole number")
    return out


# --- path 1: Decimal, closed form ---------------------------------------------

def _path1(v: dict[str, Decimal]) -> dict[str, Decimal | None]:
    r = v["annual_rate"] / 12
    n = int(v["loan_months"])
    p = v["asset_cost"]
    pay = p / n if r == 0 else p * r / (1 - (1 + r) ** -n)
    debt = pay * 12
    gross = v["annual_gross_billings"]
    op_rev = gross * v["operator_share"]
    partner_rev = gross - op_rev
    partner_cash = partner_rev - v["partner_direct_cost_annual"] - debt
    op_cash = op_rev - v["operator_support_cost_annual"]
    payback = None if op_cash <= 0 else p / op_cash * 12
    max_share = None if gross == 0 else 1 - (v["partner_direct_cost_annual"] + debt) / gross
    m = {"monthly_payment": pay, "annual_debt_service": debt,
         "partner_annual_cash_after_debt": partner_cash,
         "operator_annual_cash_contribution": op_cash,
         "operator_cash_payback_months": payback,
         "max_operator_share_partner_breakeven": max_share}
    if all(k in v for k in ("recovery_months", "monthly_service_cost", "monthly_units")):
        denom = v["monthly_units"] * v["operator_share"]
        m["required_fee_per_unit_for_recovery"] = None if denom == 0 else (
            (p / v["recovery_months"] + v["monthly_service_cost"]) / denom)
    return m


# --- path 2: float, month-by-month loop -----------------------------------------

def _balance_after(principal: float, r: float, n: int, pay: float) -> float:
    bal = principal
    for _ in range(n):
        bal = bal * (1 + r) - pay
    return bal


def _path2(v: dict[str, Decimal]) -> dict[str, float | None]:
    f = {k: float(x) for k, x in v.items()}
    r, n, p = f["annual_rate"] / 12, int(f["loan_months"]), f["asset_cost"]
    lo, hi = 0.0, p * (1 + max(r, 0)) + 1
    for _ in range(200):  # bisection: payment that clears the loan
        mid = (lo + hi) / 2
        if _balance_after(p, r, n, mid) > 0:
            lo = mid
        else:
            hi = mid
    pay = (lo + hi) / 2
    debt = sum(pay for _ in range(12))
    gross = f["annual_gross_billings"]
    partner_rev = gross * (1 - f["operator_share"])
    op_rev = gross - partner_rev
    partner_cash = partner_rev - f["partner_direct_cost_annual"] - debt
    op_cash = op_rev - f["operator_support_cost_annual"]
    payback = None
    if op_cash > 0:  # count months until cumulative cash covers the asset
        monthly, months, cum = op_cash / 12, 0.0, 0.0
        whole = int(p // monthly)
        cum, months = whole * monthly, float(whole)
        months += (p - cum) / monthly
        payback = months
    breakeven_partner_share = (f["partner_direct_cost_annual"] + debt) / gross if gross else None
    m = {"monthly_payment": pay, "annual_debt_service": debt,
         "partner_annual_cash_after_debt": partner_cash,
         "operator_annual_cash_contribution": op_cash,
         "operator_cash_payback_months": payback,
         "max_operator_share_partner_breakeven":
             None if breakeven_partner_share is None else 1 - breakeven_partner_share}
    if all(k in f for k in ("recovery_months", "monthly_service_cost", "monthly_units")):
        per_month_needed = p / f["recovery_months"] + f["monthly_service_cost"]
        op_units = f["monthly_units"] * f["operator_share"]
        m["required_fee_per_unit_for_recovery"] = None if op_units == 0 else per_month_needed / op_units
    return m


def _q(x: Decimal | None, places: str = "0.01") -> str | None:
    return None if x is None else str(x.quantize(Decimal(places), rounding=ROUND_HALF_EVEN))


def _currency_violations(ledger: dict) -> list[dict]:
    units = {}
    currencies = set()
    invalid = []
    for item in ledger["assumptions"]:
        name, unit = item["name"], item["unit"]
        if name not in MONEY_BASIS:
            continue
        units[name] = unit
        normalized = re.sub(r"\s*(?:/|\bper\b)\s*", "/", unit.strip().lower()) if isinstance(unit, str) else ""
        match = re.fullmatch(r"([a-z]{3})(/[a-z]+)?", normalized)
        if match:
            currency, basis = match.group(1), match.group(2) or ""
            currencies.add(currency.upper())
            if BASIS_ALIASES.get(basis, basis) == MONEY_BASIS[name]:
                continue
        invalid.append(name)
    if invalid or len(currencies) != 1:
        return [{"code": "currency_mismatch", "units": units, "invalid_unit_basis": invalid}]
    return []


def _atom_hashes(atoms: list[dict]) -> dict:
    hashes = {}
    for atom in atoms:
        atom_id = atom.get("atom_id") or atom.get("id")
        if (isinstance(atom_id, bool) or not isinstance(atom_id, (str, int))
                or not str(atom_id).strip()):
            raise ValueError("each evidence atom needs an atom_id or id")
        key = f"atom:{atom_id}"
        if key in hashes:
            raise ValueError(f"duplicate evidence atom ID: {atom_id}")
        hashes[key] = canonical_hash(atom)
    return hashes


def certify(ledger: dict, atom_checks: list[dict] | None = None, atoms: list[dict] | None = None,
            *, claim: dict | None = None) -> dict:
    """Compare the calculations, then check evidence, viability and human recomputation."""
    v = _values(ledger)
    atoms = atoms or []
    atom_hashes = _atom_hashes(atoms)
    if claim is not None:
        atom_checks = [verify_evidence_compatibility(claim, atom) for atom in atoms]
    atom_checks = atom_checks or []
    evidence_complete = (
        bool(atoms) and len(atom_checks) == len(atoms)
        and {f"atom:{check.get('atom')}" for check in atom_checks} == set(atom_hashes)
        and all(check.get("decision") == "compatible" for check in atom_checks)
    )
    violations = _currency_violations(ledger)
    m1, m2 = ({}, {}) if violations else (_path1(v), _path2(v))
    diffs = {}
    for k in m1:
        a, b = m1[k], m2.get(k)
        if (a is None) != (b is None):
            diffs[k] = "one path gave no value"
        elif a is not None:
            d = abs(a - Decimal(repr(b)))
            tol = TOLERANCE if k not in ("max_operator_share_partner_breakeven",) else Decimal("0.0001")
            if d > tol:
                diffs[k] = str(d)
    places = {"max_operator_share_partner_breakeven": "0.0001", "operator_cash_payback_months": "0.1",
              "required_fee_per_unit_for_recovery": "0.001"}
    metrics = {k: _q(x, places.get(k, "0.01")) for k, x in m1.items()}

    arithmetic_verified = bool(m1) and not diffs
    partner_positive = bool(m1) and m1["partner_annual_cash_after_debt"] > 0
    operator_positive = bool(m1) and m1["operator_annual_cash_contribution"] > 0
    commercial_viable = partner_positive and operator_positive
    checks = {
        "partner_cash_flow_positive": partner_positive,
        "operator_cash_flow_positive": operator_positive,
        "operator_payback": ("finite" if operator_positive else "never") if m1 else None,
    }
    if "fleet_size" in v and "production_capacity" in v:
        checks["fleet_within_production_capacity"] = v["fleet_size"] <= v["production_capacity"]
    warnings = []
    if violations:
        warnings.append("currency_mismatch: use one currency and the required monetary unit for each input")
    if m1 and not partner_positive:
        max_share = _q(m1["max_operator_share_partner_breakeven"], "0.0001")
        warnings.append("partner cash flow after debt service is not positive at this split"
                        + (f"; operator share must be below {max_share} for positive partner cash flow"
                           if max_share is not None else ""))
    if m1 and not operator_positive:
        warnings.append("operator cash contribution is not positive")
    if not evidence_complete:
        warnings.append("evidence is incomplete: each input atom needs a matching compatible context check")

    human = ledger.get("human_recompute")
    if not (arithmetic_verified and evidence_complete and commercial_viable):
        status = "failed"
    elif human and human.get("matches") is True and human.get("by_role"):
        status = "passed"
    else:
        status = "code_paths_agree_human_pending"

    hashes = {"ledger": canonical_hash({k: ledger[k] for k in ledger if k != "human_recompute"}), **atom_hashes}
    ledger_rows = [{k: a[k] for k in ("name", "value", "unit", "source")} for a in ledger["assumptions"]]
    return {
        "schema": SCHEMA,
        "input_hashes": hashes,
        "context_check_results": atom_checks,
        "assumptions_ledger": ledger_rows,
        "rounding": "full precision inside; ROUND_HALF_EVEN at output",
        "computed_metrics": metrics,
        "checks": checks,
        "violations": violations,
        "arithmetic_verified": arithmetic_verified,
        "evidence_complete": evidence_complete,
        "commercial_viable": commercial_viable,
        "warnings": warnings,
        "checker": {"method": "path 2: float month-by-month loan loop (bisection), separate from path 1",
                    "max_tolerance": str(TOLERANCE), "disagreements": diffs,
                    "human_recompute": human},
        "independent_checker_status": status,
    }
