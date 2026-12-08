# Product 1: External Industry & Spillover Scanner: query templates and card (v0.1, DRAFT)

**Date:** 5 December 2026. **Status:** draft; not implemented beyond what Experiment 1 needs.
**Depends on:** `docs/specs/stratos-schema-v0.2.md`. **Audit:** `docs/audits/sources-and-markets-2026-12-05.md`.
The scanner card JSON example never arrived. The required fields below are taken from the owner's `validate_scanner_card` code (5 Dec 2026).

## 1. Scope
Sector-agnostic templates; each data build is bounded to one sector × named markets. First build:
construction & industrial robotics × 12 markets (AU, US, HK, GB, CA; SG, DE, JP, KR; AE, SA, IN).
Experiment 1 already spans 6 sectors to test whether the method generalises.
Tier 1 public data only.

## 2. Templates (case `template` field in Exp1)
| Id | Buyer question | Graph pattern (≤2 hops) | Mandatory gates |
|---|---|---|---|
| Q1 | Who benefits from policy P in J, and who is disqualified by role, residency or date? | Company –ELIGIBLE_FOR→ Policy; Policy –SPILLOVER_TO→ Segment; Product –GOVERNED_BY→ Policy | `entity_role` (per scheme); `effective_window` (announced ≠ enacted ≠ active). A listing proves listing, not uptake. |
| Q2 | Which workflows in segment S are exposed to substitution, or immune because the economics fail? | SUBSTITUTES + labour/cost atoms | `sector_scope`; `unit_basis` (peak vs annual accepted; wage vs loaded cost) |
| Q3 | If X accelerates in J, which sectors benefit and what caps the spillover? | COMPLEMENTS, INDUCES_DEMAND_FOR, SPILLOVER_TO (`causal_claim: false`, lag range) | `verification_tier`; partner cash-flow bottleneck check |
| Q4 | Which capabilities transfer from A to B, and where are incumbents entrenched? | Company → Capability –ADJACENT_REUSE→ Segment, plus competitor overlay | `reuse_readiness` and `verification_tier` printed; path score is never feasibility |
| Q5 | Is the unit economics feasible? (added for Exp1; Product 2 bridge) | none (certificate) | certificate status must not be `failed` |

Retrieval: hybrid BM25 + dense retrieval is arm C in Exp1 and runs outside this stdlib-only repo (audit finding 7).

## 3. Card
Required fields (`stratos.scanner_card.v0.1`, owner's validator):
- `schema_version`, `card_id`, `domain_pack`, `query_type` (Q1–Q4 names), `as_of_date`, `jurisdiction`, `headline_finding`
- `data_tier`, which must be `tier_1_public`
- `entities`
- `traversal_trace`: non-empty; each step has a valid predicate and a boolean `causal_claim`
- `qualified_evidence_atoms`: non-empty; each atom has all 8 context keys and a `receipt_sha256`
- `context_gate_audit`, with `passed_checks` and `blocked_or_flagged_claims`
- `economic_bounds`, `bottlenecks_and_disqualifiers`, `next_validation_gate`

Not implemented here: it is product code, held until the demand gate passes. For Exp1, cards are rewritten into the neutral format by the normaliser, so the internal schema does not reach reviewers.

## 4. Experiment 1 hook
Experiment 1 runs these templates through Deep Research, the structured-prompt LLM, hybrid retrieval and STRATOS, and scores them blind. See `docs/plans/exp1-blinded-error-catching.md` and `benchmarks/exp1/README.md`. The four reviewer outcomes in the owner's message map to:
- context-mismatch catch rate → key-error recall, split in/out of ontology;
- source verifiability → unsupported claims;
- competitor/bottleneck realism → out-of-ontology traps;
- verification time → minutes, which the plan uses instead of seconds.
