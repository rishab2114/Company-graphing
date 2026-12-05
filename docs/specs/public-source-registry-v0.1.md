# STRATOS universal public source registry (v0.1, DRAFT)

**Date:** 5 December 2026. **Source:** the owner's `STRATOS_PUBLIC_SOURCE_REGISTRY.md` (not in this repo), as pasted. Section 4 was supplied by the owner on 5 Dec 2026.
**Status:** paper spec. No ingestion code is built (memo gate). Used now only to fill Exp1 source packs consistently.
Licence notes below are the owner's. "Check" means a licence check is still due before any redistribution.

## 1. Rules for every source
1. One immutable `SourceReceipt` per snapshot: `url`, `retrieved_at`, `published_date`, `date_discrepancy`, `licence`, `sha256`.
2. Point in time: each atom records `as_of_date` and, for rules, `announced_date`, `enacted_date`, `effective_from`, `effective_to`. Retrospective work filters on `as_of_date <= cutoff`.
3. Licence discipline: in this public repo, store identifiers (DOI, CIK, publication number, TED notice id), permitted short spans and checksums only.
4. All 8 `STRATOS_CONTEXT_KEYS` on every atom (enforced by the gate as `incomplete_context`).

## 2. Global Tier 1 sources
| Id | Source | Covers | Main targets | Pitfall |
|---|---|---|---|---|
| `src:worldbank` | World Bank Indicators API | GDP, inflation, FX, value added, logistics, energy | Jurisdiction, macro atoms | 6–18 month lag; tag observation year vs retrieval year |
| `src:ilostat` | ILOSTAT | Wages by occupation/ISIC, hours, labour force | labour-rate atoms | Wages exclude employer on-costs; tag `base_wage` vs `loaded_wage` |
| `src:wto` | WTO stats and tariffs (API key) | MFN/preferential tariffs, flows, NTMs | PolicyOrRule (tariff) | Applied ≠ bound; rules of origin separate |
| `src:oecd_tax_stip` | OECD Tax Database, STIP Compass | Corporate tax, R&D incentives, innovation policy | PolicyOrRule, ELIGIBLE_FOR | Headline rate omits sub-national and withholding taxes |
| `src:unctad_ip` | UNCTAD Investment Policy Hub | FDI limits, treaties, policy changes | PolicyOrRule (FDI) | Announced ≠ enacted |
| `src:oecd_icio` | OECD ICIO, supply/use tables (Eurostat, BEA) | Input-output coefficients | UPSTREAM_OF, SPILLOVER_TO | Too coarse for niches; macro context only, `causal_claim: false` |
| `src:sec_edgar` | SEC EDGAR (User-Agent required); ACRA, Companies House | Filings, segments, risks, capex | Company, SUBSTITUTES, COMPLEMENTS | Public issuers only |
| `src:openalex` | OpenAlex (CC0) | Papers, concepts, institutions | Capability, ADJACENT_REUSE | Online-first vs issue-year dates |
| `src:epo_wipo` | EPO OPS, WIPO PATENTSCOPE | Patent families, CPC/IPC, assignees, dates | Capability, ADJACENT_REUSE | Filing ≠ readiness; `reuse_readiness: conceptual` until field-verified |
| `src:eu_ted` | EU TED; SAM.gov, GeBIZ, AusTender | Contract awards, buyers, CPV codes, values | MarketSegment, DOWNSTREAM_OF | Award value ≠ revenue; framework caps |

## 3. Domain packs (optional overlays)
- National labour: e.g. BLS OES, Canada Job Bank, ONS, ABS.
- Tax and conformity: e.g. EUR-Lex (Machinery Regulation 2023/1230), OSHA/FCC, SABER, BIS. PwC Tax Summaries is screening only.
- Grants: e.g. Enterprise Singapore, BCA, HK CITF, Innovate UK, US DOE/IRS.
Audit status of some of these is in `docs/audits/sources-and-markets-2026-12-05.md`.

## 4. Raw record → SourceReceipt + EvidenceAtom (owner's block)
Illustrative only: CIK `0000000000` is a placeholder and the hash is not filled in, so this is
not a verified fact despite the `verified_primary` tier shown.
```json
{
  "receipt": {
    "receipt_id": "receipt:src_sec_edgar:0000000000_2026_10k",
    "registry_id": "src:sec_edgar",
    "url": "https://data.sec.gov/api/xbrl/companyfacts/CIK0000000000.json",
    "retrieved_at": "2026-12-05T06:30:00+08:00",
    "published_date": "2026-02-28",
    "date_discrepancy": null,
    "licence": "US_public_domain",
    "sha256": "<64-char-hex>"
  },
  "atom": {
    "atom_id": "atom:src_sec_edgar:rd_expense_fy2025",
    "source_receipt": "receipt:src_sec_edgar:0000000000_2026_10k",
    "context": {
      "jurisdiction": "US",
      "as_of_date": "2026-02-28",
      "sector_scope": "enterprise_industrial_software",
      "entity_role": "public_issuer",
      "metric_type": "annual_rd_expense",
      "unit_basis": "USD_millions_annual",
      "currency_fx_basis": "USD_reported_FY2025",
      "verification_tier": "verified_primary"
    },
    "value": 142.5,
    "verified_span": {"field": "us-gaap:ResearchAndDevelopmentExpense", "text": "142500000"},
    "human_review_status": "verified"
  }
}
```
Notes from review:
- The `companyfacts` endpoint is the XBRL aggregate of all filings, not the 10-K document. The
  receipt should name the specific filing (accession number) the fact comes from, or the
  receipt id should not say "10k".
- The span is in dollars (`142500000`) while the value uses `USD_millions_annual` (142.5). That
  is consistent, but the conversion should be recorded, e.g. `"scale": 1e-6`, so a checker
  can verify span against value.
