# STRATOS four-case pilot setup

**As of December 7, 2026** · **Commit `2245812`** · Local only

The database contains official snapshots, 26 reviewed evidence atoms and source receipts. I ran 11 deterministic context checks on analyst-structured claims. Nine returned a mismatch or date flag. Two returned `compatible` on examples where the context aligned but the claim's substance still needed review. Eight of the 12 trap groups received at least one gate flag. Several of those were only partially addressed. This is a mechanism check on prepared inputs, with no independent LLM arm, reviewers or benchmark score.

## Supplied URL results

| Case | Supplied source | Result |
|---|---|---|
| US battery storage | [IRS 48E](https://www.irs.gov/credits-deductions/clean-electricity-investment-credit) | Usable HTML |
| US battery storage | [IRS 45X](https://www.irs.gov/credits-deductions/advanced-manufacturing-production-credit) | Usable HTML |
| US battery storage | [IRS PFE guidance](https://www.irs.gov/newsroom/treasury-irs-provide-guidance-for-certain-energy-tax-credits-regarding-material-assistance-provided-by-prohibited-foreign-entities-under-the-one-big-beautiful-bill) | Usable HTML |
| EU employment AI | [EUR-Lex summary](https://eur-lex.europa.eu/EN/legal-content/summary/rules-for-trustworthy-artificial-intelligence-in-the-eu.html) | Empty response body, no text |
| EU employment AI | [EUR-Lex consolidated PDF](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:02024R1689-20260727) | Empty response body, no PDF |
| EU steel CBAM | [DG TAXUD threshold assessment](https://taxation-customs.ec.europa.eu/news/cbam-de-minimis-threshold-assessment-2026-09-30_en) | Usable HTML |
| EU steel CBAM | [DG TAXUD effective carbon prices](https://taxation-customs.ec.europa.eu/news/cbam-commission-adopts-rules-recognition-carbon-prices-paid-non-eu-countries-2026-11-16_en) | Usable HTML |
| Singapore logistics | [EDGE overview](https://cp.enterprisesg.gov.sg/financial-support/edge-grant) | Usable HTML |
| Singapore logistics | [Market Entry Setup](https://cp.enterprisesg.gov.sg/financial-support/edge-grant/internationalisation/market-entry-setup) | Usable HTML |
| Singapore logistics | [EDGE FAQ](https://cp.enterprisesg.gov.sg/resources/all-faqs/edge-grant) | Usable HTML |

The AI pack includes the Commission policy page and Service Desk reproductions of Articles 4, 5, 27, 49 and 113. Article 49 logged `fetch_failed` with HTTP 429 on the first attempt and supplied usable text on retry. The empty EUR-Lex bodies received receipt rows without searchable atoms, so the manifest labels them separately. The CBAM pack includes the DG TAXUD FAQ PDF. It includes the normal first 30 pages plus page 39 extracted separately from the same raw receipt. The US and Singapore packs include 26 USC §48E and EnterpriseSG's legacy MRA page, respectively. The manifest records alternates, raw and text SHA-256 hashes, and which snapshots entered each pack.

## Trap coverage

| Trap | Gate result on curated input | Analyst finding or remaining work |
|---|---|---|
| US 48E claimant and 45X/48C stacking | **Partial.** `wrong_context` for equipment seller vs qualifying taxpayer. | A sale alone does not give the OEM the 48E project credit. Domestic production, qualifying sale or related-party election, and the 48C facility exclusion require separate review. |
| US PFE statutory triggers | **Missed.** Construction date, tax-year start, supplier status and material-assistance cost ratios were not evaluated automatically. | The cited IRS guidance distinguishes the 48E post-Dec 31, 2025 construction trigger from 45X sales in tax years beginning after July 4, 2025. Foreign origin alone does not establish material assistance from a PFE. |
| US 6% vs 30% and pre-filing | **Missed.** The rate context check returned `compatible` and did not compare percentages. | 30% is five times 6% on the same qualified investment. Statutory alternatives include qualifying storage under 1 MW and the construction-timing exception. Elective pay or transfer requires pre-filing registration. |
| EU AI transition dates | **Flagged.** `not_yet_effective` for Annex III in Dec 2026. | Annex III date is Dec 2, 2027. The Annex I product-safety date in the amendment is Aug 2, 2028. |
| EU AI provider and deployer roles | **Partial.** `wrong_context` for applying the Article 27 public-service trigger to a private HR deployer. | Article 27 also covers specified Annex III 5(b)/(c) uses. Article 49 separately covers provider registration and registration by specified public deployers. |
| EU AI remaining obligations | **Missed.** Active-obligation context returned `compatible`. | Baseline prohibited practices and AI literacy apply from Feb 2, 2025. Article 113 dates specified later prohibitions to Dec 2, 2026. Delayed high-risk obligations do not erase these. |
| CBAM 50-tonne threshold | **Partial.** `wrong_context` on exporter shipments vs the importer's annual net-mass basis. | 35 tonnes from this exporter alone does not establish the EU importer's aggregate covered imports. The Commission's 0.87% figure concerns the share of embedded emissions exempted under the threshold. |
| CBAM foreign carbon price | **Partial.** `wrong_context` for headline tax rate vs effective payment. | The gate cannot establish documentary payment or certification. A relevant Commission-published default price can be an alternative. |
| CBAM commercial and timing effects | **Missed.** No automated determination of contractual pass-through or verification costs. | Legal duties attach to the EU importer or authorised declarant. The Commission FAQ dates certificate sales to Feb 1, 2027 for the 2026 cycle. Supplier contracts and verifier availability were outside the gate. |
| Singapore MRA and SFEC dates | **Flagged.** Two `expired_evidence` decisions for new legacy MRA applications and the legacy SFEC final claim. | EDGE opened Sept 30 and is excluded from SFEC support. The exclusion is a separate source-rule finding. |
| Singapore applicant eligibility | **Partial.** `wrong_context` for consultant submission. | The gate does not compare 20% ownership with the 30% threshold or independently apply the pre-application deposit exclusion. Both fail under the stated facts. |
| Singapore grant cash flow | **Partial.** `not_yet_effective` for the Jan 1, 2027 claim window for this activity. | Eligible expenses must be paid and audited before reimbursement. GST, travel, lodging and staff costs are excluded. PayNow and GIRO timing is after claim approval. No EDGE inflow is supported by the hypothetical facts. |

The existing certificate's two calculation paths model an asset loan and revenue split. The US credit-rate comparison and the Singapore grant scenario do not supply that ledger. I used exact decimal arithmetic for the 5× rate comparison and recorded the Singapore eligibility implication separately, without issuing an asset-financing certificate.

## Handoff

The four source packs contain the extracted official text and receipt headers. Pair each pack with its corresponding claim from `llm_inputs.md`. Keep the private key, analyst report and STRATOS outputs out of the fresh LLM session. This pilot key was supplied by the operator, checked against the sources and sealed after exploratory local checks. It was verified before the final local replay. It is suitable for the pilot mechanism check and should not be described as an independently authored, preregistered experiment.

The reviewer score file is intentionally pending. Once independent labels are available, the existing command accepts both the sealed hash and the private manifest:

```bash
python -m stratos exp1 score data/local_cache/pilot4/pilot4_reviewer_scores.json \
  --key data/local_cache/pilot4/pilot4_key.json \
  --key-sha data/local_cache/pilot4/pilot4_key.sha256
```

Use the pilot gate for these four cases. The main go/no-go requires at least six paired precision scores under the committed scorer.
