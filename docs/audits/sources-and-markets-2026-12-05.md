# Audit: sources, markets and logic in schema v0.2 and Product 1 spec

Date: 5 December 2026. Method: public web search on 2026-12-05, plus recomputation with
`python -m stratos exp1 certify`. "Verified" means a primary or official source
says it. "Not checked" means no search was run, not that it is wrong.

## 1. Source claims

| # | Claim in the specs | Status | What the sources say |
|---|---|---|---|
| S1 | EU Machinery Regulation 2023/1230 effective 2027-01-20 | **Verified**, with a date discrepancy | EU-OSHA and BAuA: applies from 20 Jan 2027; BAuA/DGUV: no transition period, the Directive covers machines until 19 Jan 2027. The European Parliament observatory lists 14 Jan 2027, an outlier (BAuA cites the July 2023 corrigendum). Record as `date_discrepancy`. Sources: [EU-OSHA](https://osha.europa.eu/en/legislation/directive/regulation-20231230eu-machinery), [BAuA](https://www.baua.de/EN/Topics/Work-design/Machine-and-operational-safety/Machinery/Machinery-Directive-Revision), [DGUV](https://www.dguv.de/dguv-test;/prod-testing-certi/conform-prod/machinery/eu-maschinenverordnung/index.jsp) |
| S2 | HK CITF supports local adopters, not OEM revenue | **Verified** (applicant side) | Applicants are construction-levy-paying contractors, registered specialist trade contractors and subcontractors, associations and local higher-education institutions. Robotics must be on the Pre-approved Technologies List. Instalment purchase for robotics from 1 Sep 2025 and a HK$3m per-technology cap from 1 May 2026 came from truncated snippets: **check before use**. Sources: [CITF overview](https://www.citf.cic.hk/Product_Photo/files/CITF%20PPT_Full_Eng_v7_website.pdf), [CITF framework](https://www.citf.cic.hk/Product_Photo/files/Framework%20and%20T%26C/CITF%20App%20Framework_Eng.pdf) |
| S3 | CITF item `PA26-121` (`hk_citf_pa26_121`) | **Not found** | No public result for this id. Do not cite it until it is located on the CITF Pre-approved list with a receipt. |
| S4 | Singapore "BCA co-funding" | **Partly stale** | PIP ended 31 Mar 2025 and was replaced by BETC. The Robot Leasing Support Scheme (reported Sep 2026) co-funds **R&A providers** leasing to construction firms (SME up to 50%, non-SME up to 30%). So in SG the supplier/lessor **can** be the funded party. The HK rule "subsidy goes to the adopter, not the OEM" must not be generalised: `entity_role` eligibility is per jurisdiction and per scheme. Sources: [BCA PIP](https://www1.bca.gov.sg/buildsg/buildsg-transformation-fund/productivity-innovation-project), [BE PSG](https://www1.bca.gov.sg/grants-and-funded-programmes/built-environment-productivity-solutions-grant), [RLSS report](https://tradelinkmedia.biz/publications/7/news/6419) |
| S5 | Dusty Robotics as entrenched layout incumbent | **Verified** | FieldPrinter prints BIM layout on slabs. The 1/16″ accuracy and "10× faster" figures are vendor claims; the company reports 70M sq ft on 1,000+ projects in 2023. Sources: [Dusty](https://www.dustyrobotics.com/fieldprinter), [The Robot Report](https://www.therobotreport.com/dusty-robotics-fieldprinter-automates-building-layout/) |
| S6 | US manual labour $30–40/hr | **Unit-basis problem** | BLS: tile and stone setters median **wage** $23.52/hr (May 2023); flooring + tile combined $25.00/hr (2024); O*NET cites $26.77 (2025 data). $30–40 is plausible only as **loaded** cost (wage × an assumed 1.3–1.5 burden) and must be labelled `unit_basis: loaded_cost_per_hour`, with the burden as an assumption. Sources: [BLS OES 47-2044](https://www.bls.gov/oes/2023/may/oes472044.htm), [BLS OOH](https://www.bls.gov/ooh/construction-and-extraction/tile-and-marble-setters.htm) |
| S7 | Per-m² labour saving: US ~$0.667, AU ~$0.633, IN ~$0.05 | **Derived, not measured** | AU $0.633 = $22,800 labour value ÷ 36,000 m² (DISCUSSION §1.5). US $0.667 implies $24,000 and IN $0.05 implies $1,800 on the same assumed 36,000 m²/yr robot output. They are scenario outputs, so tier `analyst_hypothesis`. |
| S8 | AU, GB, CA, HK, DE, JP, KR wages; AE/SA/IN $3–5/hr; LATICRETE/MAPEI compatibility; OECD ICIO use | **Not checked** | Needs national statistics (ABS, ONS, StatCan, C&SD, Destatis, MHLW, KOSIS; ILO for AE/SA/IN) and manufacturer data sheets. |

## 2. Logic findings

1. **Minimum viable split is wrong.** The spec says the certificate "re-solves minimum viable split at 45/55". Recomputed: partner break-even is at operator share **0.4990** (about 49.9/50.1). 45/55 is a viable split with about $618/yr partner margin, not the minimum. `stratos/certificate.py` now reports `max_operator_share_partner_breakeven`.
2. **"Negative-control" markets presume the answer.** Calling AE, SA and IN negative controls assumes labour-only ROI fails there. That is the hypothesis Q2 tests. Call them "low-wage contrast markets"; their result is an outcome, not a control.
3. **SUBSTITUTES sign "−1 or +1" is ambiguous.** Threat vs target is a matter of perspective. Store one directed edge, and compute the sign from the viewpoint of the company being assessed.
4. **UPSTREAM_OF and DOWNSTREAM_OF are inverses.** Store one and derive the other, or the two will drift apart.
5. **Buyer shift is untested.** Product 1 targets VCs, PE, consultancies and agencies. The memo's 15 conversations target robotics/construction decision-makers. If Product 1 comes first, at least 5 of the 15 should be Product 1 buyers, or the payment test does not cover the product being built.
6. **"Sector-agnostic" vs "bounded vertical" is not a conflict if the layers are kept apart.** The schema, gate, certificate and benchmark harness are sector-agnostic (done in this change). Each data build stays bounded (one sector × named markets) so it can be audited.
7. **Hybrid retrieval with dense embeddings** needs an embedding model. That is outside this stdlib-only repo; arm C runs outside it and its outputs are imported.
8. **Small graphs.** Your own GRAPH-main/Biomed-main results, as reported to me, are why the Product 1 card must never present a path score as feasibility (the spec already says this; keep it).

## 3. Market list (12)

| Group (renamed) | Markets | Note |
|---|---|---|
| High-labour-cost | AU, US, HK, GB, CA | Wage sources needed per S8. |
| Reference / advanced automation | SG, DE, JP, KR | SG is the "HQ reference" only for Fabrica; for other sectors the HQ varies by case. |
| Low-wage contrast | AE, SA, IN | Renamed from "negative control" (finding 2). |

The seed dataset (`benchmarks/exp1/cases/`) covers all 12 markets across 6 sectors.
