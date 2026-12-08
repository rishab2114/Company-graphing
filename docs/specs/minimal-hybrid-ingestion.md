# STRATOS local hybrid ingestion prototype

The CLI uses Python's `sqlite3`, SQLite 3.35+ with JSON functions and FTS5, and the standard library HTTP client. There are no third-party Python runtime dependencies or external database services. The two HTTP adapters fetch one page of metadata on demand. URL ingestion takes a public HTTP(S) URL supplied by the operator. It caches the raw response, records a SHA-256 receipt, and indexes extracted text for BM25 search. Text PDFs use the optional system `pdftotext` command, with a 30-page extraction limit. Other PDFs still get a receipt. The prototype does not do OCR, execute page JavaScript, or crawl links.

## Themes

Choose one theme per source import or curated evidence atom. A source can support additional atoms under different themes. The effect patterns guide investigation and are never applied as a rule of law or assigned a sign automatically.

| Theme | Coverage | Layer 1 source candidates | Layer 2 targets | Example candidate effect |
|---|---|---|---|---|
| `TAX_GRANTS` | Corporate tax, VAT/GST, credits, capital allowances and grants | OECD Tax/STIP, Federal Register | National and state revenue departments, adoption-grant authorities | Adoption grant lowers eligible buyer capex. Withholding raises cost. |
| `PRODUCT_SAFETY` | Product conformity, standards and technical approvals | EUR-Lex, eCFR, legislation.gov.uk | Product safety boards and standards authorities | Certification adds entry cost or time. |
| `TRADE_TARIFFS` | Customs, HS duties, origin rules, sanctions and export controls | WTO, Federal Register, EUR-Lex | Customs portals | Higher landed cost can make local assembly worth investigating. |
| `LABOUR_LICENSING` | Wages, permits, trade licences and site-safety rules | ILOSTAT, BLS, Canada Job Bank | Labour ministries and licensing boards | A wage change shifts an automation break-even point. |
| `ENV_ENERGY` | Environmental, forest, water, energy and building-related requirements | Federal Register, EUR-Lex, World Bank | Environment, planning, pollution and energy authorities | An approval or upgrade can add cost, time or equipment demand. |
| `DATA_DIGITAL` | Privacy, AI, cross-border data and digital licensing | EUR-Lex, legislation.gov.uk | Privacy, financial and sector regulators | Local handling requirements can change a deployment model. |
| `PROCUREMENT_FDI` | Public tenders, local content and foreign ownership | TED, UNCTAD, SAM.gov | National and local procurement portals | A tender or ownership rule can change which buyer channels are accessible. |
| `PATENTS_TECH` | Patents, technical standards and research | EPO OPS, USPTO, OpenAlex | Standards bodies and research publishers | A technical development is a lead for substitution or capability reuse. |

The implemented Layer 1 adapters are **Federal Register** and **OpenAlex**. OpenAlex works are stored under `ZZ` for unspecified legal jurisdiction. Add `OPENALEX_API_KEY` to your environment if required by the provider. Set `STRATOS_OPENALEX_MAILTO` or pass `--mailto` to send a contact address in the query and User-Agent. OpenAlex requests retry HTTP 429 at most twice with bounded backoff. The key and contact address are excluded from stored request URLs and run logs. OpenAlex titles are research leads and Federal Register titles and abstracts are notice metadata. The selected theme is an operator tag.

## Run it

```bash
python -m stratos ingest --database stratos.sqlite3 init
python -m stratos ingest --database stratos.sqlite3 api federal-register "construction emissions" --theme ENV_ENERGY --limit 5
python -m stratos ingest --database stratos.sqlite3 api openalex "construction robotics" --theme PATENTS_TECH --limit 5
python -m stratos ingest --database stratos.sqlite3 url https://www.mpcb.gov.in/ --jurisdiction IN-MH --theme ENV_ENERGY
python -m stratos ingest --database stratos.sqlite3 search "संमती" --jurisdiction IN-MH --theme ENV_ENERGY --fresh-only
python -m stratos ingest --database stratos.sqlite3 india-jurisdictions
```

Cache lifetime defaults to 24 hours. Rerun a fetch to check for an update after expiry or pass `--refresh` to check immediately. Identical bytes share a blob across URLs. Receipts retain the URL and original retrieval timestamp, and update the last check and expiry for unchanged bytes at that URL. Changed responses create a new receipt. `--fresh-only` searches the latest unexpired receipt for each URL. The default search also exposes historical snapshots. Cache expiry and a rule's legal effective window are separate. The CLI carries out fetches during the command, with no background scheduler. Use public URLs without credentials and keep the local cache out of Git. Raw response size is capped at 8 MiB. HTTP, DNS and timeout failures return a `fetch_failed` gap and capture the reason in `ingestion_runs` with status `error`. A failed refresh retains previously stored snapshots.

## India and company-activity links

All **28 states and 8 union territories** have supported ISO subdivision codes. Use `IN` for a Union source and a code such as `IN-MH` for a Maharashtra source. A Maharashtra activity search can surface Union and Maharashtra records. This geographic shortlist does not make evidence for a Union rule interchangeable with evidence for a state rule. A municipal authority can be named under its state or territory, with the city and project conditions recorded in the link rationale.

For a construction company, record the actual work and location. A project involving land clearing, building construction and the sale or leasing of equipment can have different candidate reviews.

| Work or issue | Candidate authorities to check | What to source |
|---|---|---|
| Land clearing, forest land, wildlife or environmental assessment | Union Ministry of Environment, Forest and Climate Change, appropriate state forest department or state environmental assessment authority | Applicable notification or statute, land designation, project class or threshold, and the actual decision or exemption. Start with [PARIVESH](https://parivesh.nic.in/). |
| Water, air or waste from sites and associated facilities | State Pollution Control Board or the appropriate pollution control committee | Activity or facility classification, consent scope, thresholds and exemptions. Example source [Maharashtra Pollution Control Board](https://www.mpcb.gov.in/). |
| Building plan, zoning and development | State urban development or town planning department and relevant local planning authority | Current local development regulations and the project-specific approval route. Example source [Maharashtra Urban Development Department](https://urban.maharashtra.gov.in/). |
| GST on construction services, equipment or leasing | Central Board of Indirect Taxes and Customs and the relevant state GST or commercial taxes department | The applicable Act, current rate notification, transaction classification, place of supply and exemptions. Start with official tax notifications and [India Code](https://indiacode.gov.in/). |
| Worksite licensing and employment | State labour department or applicable central labour authority | Current notification, undertaking and worker class, location and effective dates. |

Populate each jurisdiction with its official gazette, legislature, state tax administration and department documents as needed. India Code is a starting point for legal text. Source current amendments and notifications from the responsible Union, state or local authority. The prototype supports recording laws for every subdivision. It does not ship a complete collection of their Acts, rules or amendments.

A fetched page becomes **secondary screening** evidence with unspecified role and sector. To make a more specific record, use `ingest atom --receipt ID reviewed-atom.json`. It checks that the submitted excerpt appears in the extracted snapshot. Supply a title, locator with section or page, theme, optional value and dates, and all eight context keys. For example, as a JSON shape:

```json
{
  "title": "Analyst's title for the provision",
  "source_locator": "Section or page checked in the official source",
  "evidence_text": "Exact excerpt from the cached source",
  "theme_code": "ENV_ENERGY",
  "context": {
    "jurisdiction": "IN-MH",
    "as_of_date": "2026-12-07",
    "sector_scope": "construction",
    "entity_role": ["project_owner", "developer"],
    "metric_type": "approval_requirement",
    "unit_basis": "not_applicable",
    "currency_fx_basis": "not_applicable",
    "verification_tier": "secondary_screening"
  }
}
```

Use the actual knowledge date for `as_of_date` and insert `published_on`, `announced_on`, `enacted_on`, `effective_from` and `effective_to` only when supported. An analyst may set `verified_primary` after checking the official text, its legal status, and the extracted fields. Excerpt matching and the context gate do not independently validate the rule or a tax calculation.

Repeat `ingest link` for each candidate authority and its source atom. Here `ID` is the ID returned from ingestion or curation.

```bash
python -m stratos ingest link --atom ID --activity construction --authority "Maharashtra Pollution Control Board" --authority-jurisdiction IN-MH --predicate GOVERNED_BY --direction 0 --note "Check the project and facility against the consent classification."
python -m stratos ingest activity construction --jurisdiction IN-MH
python -m stratos ingest gate --atom ID claim.json
```

Activity names are explicit labels supplied from the company's work. Activity lookup returns candidate authority, rule jurisdiction, source receipt, excerpt locator and effective dates. Links are always emitted as **Discovered hypothesis**. A direction of zero leaves the effect open. To test a claim, use its own context in `claim.json`. The existing evidence gate checks role overlap, jurisdiction, as-of date, effective dates and verification tier. The older graph CLI still reads its original JSON. The new activity-authority links live in the SQLite CLI.

## Paste-ready implementation brief

> Work on the STRATOS prototype branch. Keep the four core ingestion files as `stratos/schema.sql`, `stratos/db.py`, `stratos/ingest_api.py` and `stratos/ingest_url.py`. Use SQLite FTS5 and BM25, SHA-256 TTL receipts, globally deduplicated source bytes and a run log. Reuse `stratos/evidence.py` for claim compatibility. Wire the commands into the existing CLI and package the schema. Keep fetched records at screening tier and preserve unknown dates and roles. Add only Federal Register and OpenAlex as automatic API adapters. Support on-demand public HTML, text and PDF receipts, with optional system PDF text extraction. Use the eight fixed themes and national and state/UT scope for India. Attach multiple candidate departments and their source atoms to one company activity, keeping applicability unverified until checked. Test offline with mocked HTTP and verify SHA deduplication, TTL refresh, FTS search, the evidence gate, and central/state activity scope. Hold PostgreSQL, Neo4j, vector databases and scheduled monitoring until the demand gate.
