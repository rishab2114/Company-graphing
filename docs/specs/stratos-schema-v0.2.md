# STRATOS minimal ontology, qualified evidence and 3-tier company schema (v0.2, DRAFT)

**Date:** 5 December 2026. Replaces v0.1 (same file, renamed).
**Status:** draft. Implemented so far, sector-agnostic, for Experiment 1 only: the context gate and public-repo guard (`stratos/evidence.py`) and the economic certificate (`stratos/certificate.py`). Everything else waits for the memo's payment test.
**Source:** rebuilt from the owner's 5 Dec message. The four missing blocks (edge record, context keys + contract, CITF example, company profile) were supplied later on 5 Dec and are included below. The scanner card schema is still missing (see the Product 1 spec).
**Audit:** see `docs/audits/sources-and-markets-2026-12-05.md` for verified, stale and unverified claims and five logic fixes applied below.
**Lineage (reported by the owner, not available here):** `Biomed-main/biomed/qualified_evidence.py`, `Biomed-main/patches/cross-engine-deterministic-paths.patch`, `cross-engine/experiments/phase2/e01/` (`source_record.json`, `mechanism.json`).

## 0. Two products on one schema

| Product | Buyers | Data tier | Outputs | Priority |
|---|---|---|---|---|
| 1. External Industry & Spillover Scanner | VCs, PE, consultancies, corporate strategy, investment agencies, equipment lenders | Tier 1 only | Policy beneficiaries, substitution exposure, complementary growth, transferable capabilities, 1–2 hop spillovers, partner fit | First; bounded to one sector × named markets per data build |
| 2. Company-Specific Expansion Advisor | Robotics/industrial SMEs, portfolio companies, BD teams | Tier 2 ranges → optional Tier 3 | Certified unit economics, financing sensitivity, entry-model comparison, payback | Second |

**Sector-agnostic rule:** node and edge types, context keys, the gate, the certificate and the benchmark harness carry no sector-specific logic. Sector enters only as data (`sector_scope`, `MarketSegment` ids, case `sector`). Each data build is bounded so it can be audited.

## 1. Ontology

### 1.1 Node types (8)
| Type | Id pattern | Key attributes |
|---|---|---|
| Company | `company:{slug}` | legal_name, hq_jurisdiction, data_tier, public_url |
| Capability | `cap:{slug}` | name, domain, reuse_readiness (proven, conditional, conceptual) |
| ProductOrService | `prod:{company}:{slug}` | name, pricing_model, advertised_spec, verified_field_spec |
| MarketSegment | `seg:{isic_or_custom}:{scope}` | industry_code, work_scope, unit_of_measure |
| Jurisdiction | `jur:{iso}[-{sub}]` | iso_code, subregion, currency |
| PolicyOrRule | `pol:{jur}:{slug}:{version}` | category, announced_date, enacted_date, effective_from, effective_to, eligible_roles |
| SourceReceipt | `receipt:{sha256_prefix}` | url, retrieved_at, published_date, date_discrepancy, licence, sha256, access_status |
| EvidenceAtom | `atom:{receipt}:{local_id}` | context (8 keys), value, unit, verified_span, human_review_status |

### 1.2 Predicates (10)
Every edge is directed, time-bounded, and backed by at least one `EvidenceAtom` or tagged `analyst_hypothesis`. Adjacency lists are sorted by `(-weight, target_id)` for deterministic paths.

| Predicate | From → To | Sign | Audit fix |
|---|---|---|---|
| SUBSTITUTES | Product/Segment → Product/Segment | **computed from the viewpoint company, not stored** | v0.2 text allowed −1 or +1 on the edge itself, which is ambiguous |
| COMPLEMENTS | Product/Capability → Product | +1 | |
| UPSTREAM_OF | Company/Segment → Company/Segment | 0 | **DOWNSTREAM_OF is derived as the inverse, not stored** |
| DOWNSTREAM_OF | (derived) | 0 | |
| ADJACENT_REUSE | Capability → Segment | +1 | |
| INDUCES_DEMAND_FOR | Product → Segment | +1 | |
| SPILLOVER_TO | Policy/Segment → Segment | ±1, `causal_claim: false` unless proven, max 2 hops | |
| GOVERNED_BY | Segment/Product → Policy | 0 or −1 | |
| ELIGIBLE_FOR | Company (in `entity_role`) → Policy | +1 | eligibility is per jurisdiction and scheme (SG RLSS funds providers; HK CITF funds local adopters) |
| DOCUMENTED_BY | node/edge → EvidenceAtom → SourceReceipt | 0 | |

Edge record (owner's Block 1):
```json
{
  "edge_id": "edge:cap:precision_dispensing:ADJACENT_REUSE:seg:concrete_joint_sealing",
  "from": "cap:precision_dispensing",
  "predicate": "ADJACENT_REUSE",
  "to": "seg:concrete_joint_sealing",
  "direction": "directed",
  "sign": 1,
  "valid_from": "2026-01-01",
  "valid_to": null,
  "lag_months_range": [2, 4],
  "evidence_status": "analyst_hypothesis",
  "source_atom_ids": ["atom:sika_spec_01"],
  "causal_claim": false,
  "notes": "Requires chemical viscosity and nozzle-cleaning validation; association only."
}
```
Note: an edge with `evidence_status: analyst_hypothesis` and a `source_atom_ids` entry should say whether the atom supports the edge or only its context; otherwise readers will treat it as sourced.

## 2. Context-keyed evidence

### 2.1 `STRATOS_CONTEXT_KEYS` (owner's Block 2, implemented)
`jurisdiction`, `as_of_date`, `sector_scope`, `entity_role`, `metric_type`, `unit_basis`, `currency_fx_basis`, `verification_tier` (`verified_primary` | `secondary_screening` | `illustrative_assumption`). All 8 are mandatory on both claim and evidence.

### 2.2 Verification contract (owner's Block 2, implemented in `stratos/evidence.py`)
Checked in this order; the first failure decides:
1. `wrong_context`: any non-null exact-match key (`jurisdiction`, `sector_scope`, `entity_role`, `metric_type`, `unit_basis`, `currency_fx_basis`) differs.
2. `incomplete_context`: any of the 8 keys is missing on either side.
3. `invalid_verification_tier`: tier outside the vocabulary.
4. `future_leakage`: evidence `as_of_date` later than the claim's.
5. `not_yet_effective` / `expired_evidence`: the claim's date is outside the evidence's `effective_from`/`effective_to` (inclusive).
6. `unverified_source_tier`: the evidence tier is below the claim's required tier.

Two deliberate extensions to the owner's code, both tested:
- A list value means "any of", so a scheme can list several eligible roles.
- Tier dominance is ranked, so `secondary_screening` is not satisfied by `illustrative_assumption`. The owner's code only checks the `verified_primary` case.

### 2.3 HK CITF role mismatch (owner's Block 3)
```json
{
  "atom_id": "atom:hk_citf_pa26_121",
  "source_receipt": "receipt:citf_2026_12_05_sha256_placeholder",
  "context": {
    "jurisdiction": "HK",
    "as_of_date": "2026-12-05",
    "sector_scope": "commercial_construction_robotics_adoption",
    "entity_role": "local_contractor_adopter",
    "metric_type": "grant_cofunding_eligibility",
    "unit_basis": "boolean_eligible_listing",
    "currency_fx_basis": "HKD_native",
    "verification_tier": "secondary_screening"
  },
  "value": true,
  "listing_ref": "PA26-121 (V5.3)",
  "verified_span": {"field": "live_register_check", "text": null},
  "human_source_span_review": "queued: recheck live CITF register and applicant eligibility before reliance"
}
```
**Audit status:** listing `PA26-121` was not found in public search on 2026-12-05 (audit S3). The tested example (`benchmarks/exp1/examples/citf_atoms.json`) therefore uses the verified applicant-type atom instead. It gives `wrong_context` on `entity_role` for a `foreign_oem_supplier` claim, and `compatible` for a local contractor. Use the PA26-121 atom only after the live register check succeeds.

## 3. Three tiers

| Tier | `data_tier` | `public_repo_allowed` | Source | Output |
|---|---|---|---|---|
| 1 | `tier_1_public` | true | Websites, patents, filings, grant registers | Product 1 |
| 2 | `tier_2_company_assisted` | false (private workspace) | Questionnaire of `[min, base, max]` ranges | Product 2 |
| 3 | `tier_3_enterprise_permissioned` | false (isolated tenant) | Permissioned ERP/CRM/utilisation logs | Product 2 (deep) |

The guard (`evidence.assert_public`, implemented) fails closed: a top-level record without `public_repo_allowed: true` is rejected, and so is any nested record with tier 2/3 or a non-boolean flag. A test scans every JSON file under `benchmarks/exp1/`.

### 3.2 The 9 minimum Tier 2 inputs (ranges `[min, base, max]`)
1 technology and IP; 2 manufacturing cost; 3 gross margin; 4 available capital; 5 engineering resources; 6 sales and rental revenue; 7 customer acquisition cost; 8 production capacity; 9 strategic objectives (ranked list, not a range). Company profile (owner's Block 4). Not implemented: it is Product 2, which waits for the 2026-12-31 demand gate.
```json
{
  "schema_version": "stratos.company_profile.v0.2",
  "company_id": "company:example_oem",
  "data_tier": "tier_1_public",
  "public_repo_allowed": true,
  "as_of_date": "2026-12-05",
  "tier_1_public": {
    "legal_name": "Example OEM",
    "hq_jurisdiction": "SG",
    "public_url": "https://example.com/",
    "core_capabilities": ["cap:core_tech_a", "cap:core_tech_b"],
    "source_receipts": ["receipt:example_site_2026_12_05"]
  },
  "tier_2_company_assisted": {
    "status": "not_provided_illustrative_only",
    "1_technology_and_ip": {"transferable_modules": [], "tier": "illustrative_assumption"},
    "2_manufacturing_costs": {"unit_cost_usd": {"min": 10000, "base": 12000, "max": 16000}},
    "3_gross_margins": {"product_gm_pct": {"min": 0.25, "base": 0.33, "max": 0.45}},
    "4_available_capital": {"pilot_budget_usd": {"min": 15000, "base": 40000, "max": 100000}},
    "5_engineering_resources": {"adaptation_eng_months_per_qtr": {"min": 1.0, "base": 2.0, "max": 4.0}},
    "6_sales_and_rental_revenue": {"fee_per_unit_usd": {"min": 0.30, "base": 0.35, "max": 0.45}},
    "7_customer_acquisition_costs": {"channel_onboarding_usd": {"min": 10000, "base": 20000, "max": 30000}},
    "8_production_capacity": {"units_per_qtr": {"min": 5, "base": 15, "max": 30}},
    "9_strategic_objectives": {"target_payback_months_max": 24}
  },
  "tier_3_enterprise_permissioned": null
}
```
Caution: a real Tier 2 block must never sit inside a `tier_1_public` record. The example is only safe because its values are illustrative and marked so. In a real profile the Tier 2 block is stored separately with `public_repo_allowed: false`.

## 4. Economic certificate (implemented, `stratos.certificate.v0.1`)
The certificate records the assumption ledger, component checks, computed metrics,
and canonical SHA-256 hashes for the ledger and each uniquely identified atom.
A `currency_mismatch` violation blocks calculation when monetary inputs mix
currencies or use the wrong time basis. A `passed` result requires
`arithmetic_verified`, `evidence_complete`, `commercial_viable` and human
recomputation. Evidence completeness requires at least one atom and a matching
compatible context check for every atom. Commercial viability requires positive
cash flow for both operator and partner.

Two code paths (Decimal closed form; float month-by-month loop) must agree within 1 cent. `passed` also requires a human recompute by someone other than the STRATOS operator.

**Audit fix:** v0.2 said the certificate "re-solves minimum viable split at 45/55". The break-even operator share is **0.4990**; 45/55 is viable, not minimal. The certificate reports `max_operator_share_partner_breakeven` instead.

## 5. Not decided
Vocabularies for `entity_role`, `sector_scope`, `unit_basis`; `SPILLOVER_TO` weighting; storage beyond JSON files; whether `reuse_readiness` gates Q4 output.
