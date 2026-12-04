# STRATOS minimal ontology, qualified evidence and 3-tier company schema (v0.2, DRAFT)

**Date:** 5 December 2026. Replaces v0.1 (same file, renamed).
**Status:** draft. Implemented so far, sector-agnostic, for Experiment 1 only: the context gate and public-repo guard (`stratos/evidence.py`) and the economic certificate (`stratos/certificate.py`). Everything else waits for the memo's payment test.
**Source:** rebuilt from the owner's 5 Dec message. **The JSON blocks in that message arrived empty** (edge record, `STRATOS_CONTEXT_KEYS`, gate contract, company profile, scanner card). They are marked **[MISSING]**; where code needed a choice, it is marked **PROVISIONAL**.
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

Edge record JSON: **[MISSING]**.

## 2. Context-keyed evidence

### 2.1 `STRATOS_CONTEXT_KEYS` (PROVISIONAL, as implemented)
`jurisdiction`, `entity_role`, `sector_scope`, `unit_basis`, `metric_type`, `currency`, `effective_window`, `verification_tier`. The owner's list ("8 mandatory keys") was lost; replace these if it differs.

### 2.2 Gate (`verify_evidence_compatibility`, implemented)
Only the keys the question names are checked. Per key: `match`, `mismatch` or `unknown`. A list value matches if any element matches. `effective_window` matches when the question's date is within `[from, to]`. `verification_tier` matches when the atom's tier is at least the required one. Any mismatch gives `wrong_context` (with the fields); otherwise any unknown gives `unverified`; otherwise `compatible`.

### 2.3 Example (tested)
`benchmarks/exp1/examples/citf_atoms.json`: the CITF applicant atom (roles: local contractor, subcontractor, association) checked against a question about a `foreign_oem_supplier` gives `{"decision": "wrong_context", "fields": ["entity_role"]}`. Atom id `hk_citf_pa26_121` is not used, because that id could not be found (audit S3).

## 3. Three tiers

| Tier | `data_tier` | `public_repo_allowed` | Source | Output |
|---|---|---|---|---|
| 1 | `tier_1_public` | true | Websites, patents, filings, grant registers | Product 1 |
| 2 | `tier_2_company_assisted` | false (private workspace) | Questionnaire of `[min, base, max]` ranges | Product 2 |
| 3 | `tier_3_enterprise_permissioned` | false (isolated tenant) | Permissioned ERP/CRM/utilisation logs | Product 2 (deep) |

The guard (`evidence.assert_public`, implemented) fails closed: a top-level record without `public_repo_allowed: true` is rejected, and so is any nested record with tier 2/3 or a non-boolean flag. A test scans every JSON file under `benchmarks/exp1/`.

### 3.2 The 9 minimum Tier 2 inputs (ranges `[min, base, max]`)
1 technology and IP; 2 manufacturing cost; 3 gross margin; 4 available capital; 5 engineering resources; 6 sales and rental revenue; 7 customer acquisition cost; 8 production capacity; 9 strategic objectives (ranked list, not a range). Company profile JSON: **[MISSING]**. Not implemented (Product 2).

## 4. Economic certificate (implemented, `stratos.certificate.v0.1`)
Fields: `input_hashes` (canonical SHA-256 of the ledger and each atom), `context_check_results` (gate output; any `wrong_context` fails the certificate), `assumptions_ledger` (every value with unit and source; money as strings; floats rejected), `computed_metrics`, `checks` (`partner_cash_flow_positive`, `operator_payback` finite/never, `fleet_within_production_capacity` when given), `independent_checker_status` (`failed`, `code_paths_agree_human_pending`, `passed`).

Two code paths (Decimal closed form; float month-by-month loop) must agree within 1 cent. `passed` also requires a human recompute by someone other than the STRATOS operator.

**Audit fix:** v0.2 said the certificate "re-solves minimum viable split at 45/55". The break-even operator share is **0.4990**; 45/55 is viable, not minimal. The certificate reports `max_operator_share_partner_breakeven` instead.

## 5. Not decided
Exact context-key list; vocabularies for `entity_role`, `sector_scope`, `unit_basis`; `SPILLOVER_TO` weighting; storage beyond JSON files; whether `reuse_readiness` gates Q4 output.
