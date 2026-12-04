# STRATOS ontology, qualified evidence and data tiers: spec v0.1 (DRAFT)

**Status:** draft for discussion only. Nothing in this file is implemented.
**Gate:** the approved demand memo (`docs/memos/stratos-demand-discovery.md`) says to build no product software until the payment test passes. Only the parts that Experiment 1 needs (evidence atoms with context keys, and one certified unit-economics check) may be built before that. Everything else here waits.
**Source:** rebuilt on 5 December 2026 from the owner's message. The owner's file `STRATOS_MASTER_DISCUSSION.md` is not in this repository. The JSON examples in that message (edge record, context keys, verification contract, company profile) were lost in transit; they are marked **[MISSING]** below and must be re-supplied, not reconstructed from memory.
**Prior art (reported, not re-checked here):** `Biomed-main/biomed/qualified_evidence.py` (`CONTEXT_KEYS`, `verify_measurement`), the E01 certificate pattern in `cross-engine`. Neither repository is available in this one.

## 1. Node types (8)

| Type | Meaning |
|---|---|
| `Company` | A legal entity or business unit being assessed. |
| `Capability` | Something a company can do (process, technology, skill). |
| `ProductOrService` | A sellable offering. |
| `MarketSegment` | A buyer group in a place, with a size and a unit. |
| `Jurisdiction` | A country, region or city whose rules apply. |
| `PolicyOrRule` | A grant, tax rule, standard, licence or regulation. |
| `SourceReceipt` | A retrieved source: URL or document id, retrieval date, hash. |
| `EvidenceAtom` | One claim taken from a source, with its context keys filled in. |

## 2. Predicates (10)

| Predicate | From → To | Meaning |
|---|---|---|
| `SUBSTITUTES` | ProductOrService → ProductOrService | Buyers can use one instead of the other. |
| `COMPLEMENTS` | ProductOrService → ProductOrService | Bought or used together. |
| `UPSTREAM_OF` | Capability/Product → Capability/Product | Supplies an input to. |
| `DOWNSTREAM_OF` | Capability/Product → Capability/Product | Uses an output of. |
| `ADJACENT_REUSE` | Capability → MarketSegment | The capability can be reused in that segment. |
| `INDUCES_DEMAND_FOR` | MarketSegment/Product → Product | Growth in one raises demand for the other. |
| `SPILLOVER_TO` | MarketSegment → MarketSegment | Second-order effect; MVP limited to 1–2 hops with sensitivity ranges (DISCUSSION §8.2 item 3). |
| `GOVERNED_BY` | Product/MarketSegment → PolicyOrRule | The rule applies. |
| `ELIGIBLE_FOR` | Company → PolicyOrRule | The company meets the rule's conditions **in a stated role**. |
| `DOCUMENTED_BY` | any edge or atom → SourceReceipt | Provenance. |

Every edge carries `asserted_on`, optional `verified_on`, a stance, and at least one `DOCUMENTED_BY` receipt or the status `hypothesis`. This matches the current prototype in `stratos/schema.py`.

Edge record example: **[MISSING]**.

## 3. Qualified evidence

An `EvidenceAtom` is usable for a conclusion only when its context matches the question being asked.

**STRATOS_CONTEXT_KEYS** (names from the owner's message; exact list and types **[MISSING]**, to be confirmed). They cover at least:
- `jurisdiction`
- `entity_role` (adopter, supplier, distributor, ...)
- `market_segment` (for example new construction vs residential renovation)
- `unit` and `basis` (per m², per year, per unit; gross vs net)
- `period` (date or range the number applies to)
- `ownership_model` (company-owned, partner-owned fleet, revenue split)

Context keys JSON: **[MISSING]**.

**Verification gate.** Compare the atom's context with the question's context, key by key. Each key is `match`, `mismatch` or `unknown`. Any `mismatch` on a key the question needs gives the result `wrong_context`, and the atom cannot support the conclusion. Any `unknown` gives `unverified`. Verification contract JSON: **[MISSING]**.

**Worked example (Hong Kong CITF).** The atom "CITF funds robotics adoption" holds for local HK adopters. The question "can a foreign robot supplier get CITF revenue?" asks about `entity_role = supplier`. The atom has `entity_role = adopter`, so the result is `wrong_context` on `entity_role`. The supplier benefit is indirect at best and must not be counted as direct revenue.

## 4. Data tiers

| Tier | Source | Allowed in this public repo? |
|---|---|---|
| `tier_1_public` | Public, citable sources | Yes |
| `tier_2_company_assisted` | Ranges or facts the company chose to share | Only as ranges or by role/initials, with permission |
| `tier_3_enterprise_permissioned` | Confidential company data under agreement | **Never** |

Each record carries `data_tier` and `public_repo_allowed` (boolean). A loader for public files must reject any record where `public_repo_allowed` is false or the tier is `tier_3_enterprise_permissioned`. This enforces DISCUSSION §0.

Company profile JSON: **[MISSING]**.

## 5. Economic certificate (E01-style)

A unit-economics result (payback, cash flow per unit, ROI) is shown only with a certificate:

| Field | Content |
|---|---|
| `input_hashes` | SHA-256 of each input atom or file |
| `context_check_results` | Gate result per input (section 3) |
| `assumptions_ledger` | Every assumption with value, unit, source or "assumed" |
| `computed_metrics` | The outputs, with units |
| `independent_checker_status` | `not_run`, `passed` or `failed`: a second, separate calculation (script or person) that reproduces the metrics from the same ledger |

Example from the Fabrica case (DISCUSSION §8.2 item 2): with a 65/35 revenue split, a partner-owned fleet on an 8% loan is cash-negative at about −$1,902 per year. A certificate makes that number reproducible and shows which assumption drives the sign.

## 6. What is NOT decided

- Exact context key list and value vocabularies.
- Whether `UPSTREAM_OF`/`DOWNSTREAM_OF` are both needed or one is the inverse of the other (suggest: store one, derive the other).
- How `SPILLOVER_TO` weights are set.
- Storage format beyond the current JSON seed files.
