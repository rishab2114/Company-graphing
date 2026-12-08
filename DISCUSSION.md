# Company Graphing / STRATOS — Master Discussion

**Status as of 7 December 2026.** Standalone commercial development is archived. See [the Pilot 4 closeout](#10-pilot-4-empirical-evaluation--archive-decision-7-december-2026).
**Discussion date:** 4–5 December 2026 (Singapore time)  
**Last updated:** 5 December 2026 (added `Biomed-main` integration, `GRAPH-main` disambiguation, viability/logic assessment)  
**Status:** Proposed commercial research vertical; exploratory case study completed; viability & logic audit completed; production system and commercial validation pending.  
**Working name:** STRATOS — Strategic Opportunity & Expansion Intelligence (not a final brand).

## 0. Purpose and record policy
This document consolidates the substantive project discussion from the Fabrica AI market-expansion exercise through the proposed Company Graphing product, industrial ecosystem extensions, competitive challenge from GPT/Claude, internal-data requirements, and cross-repository evidence from `cross-engine`, `GRAPH-main` and `Biomed-main`. It is a structured discussion record, not a verbatim transcript. It is intended to allow another developer or research agent to continue the work. Keep this root document updated with dated decisions, evidence, blockers and links to future experiments. Distinguish hypotheses, actual calculations, externally reported facts, and validated results. This is a public repository: do not commit customer-confidential data, credentials, private conversations, unpublished financials, or third-party proprietary material. No company partnership, funding or commercial engagement is claimed.

## 1. Origin: Fabrica AI strategy case study
The original goal was to find international expansion opportunities for a Singapore construction robotics company whose product automates floor tile grouting, and adjacent applications where its existing technology could be reused quickly, efficiently and cheaply. The planning scope included:
- Developed and fast-growing markets; labour cost per square metre, construction activity, adoption, local practices and social/workforce acceptance.
- Country-specific laws, taxation, customs, localisation, certifications, and risks.
- Large corporate, mid-sized specialist contractor, SME, equipment distributor, public agency and direct-entry options.
- Partnership structures, revenue sharing, potential customer savings, gross billings, contribution margins, opportunity cost, cash flow and external financing.
- A two-tab dashboard (top five markets; alternative business avenues), followed by a concise shareable strategy brief with a financing section.
- Generalise this exercise into a product that finds growth opportunities for many companies, rather than producing a one-off consulting report.

### 1.1 Existing business and evidence
Fabrica publicly described commercial sales/rentals in Singapore, sales in Australia, pilot/demonstration activity in the US and UK, and a European demonstration presence. Its advertised robot throughput is approximately 30 m²/hour; multiple robots per operator are the source of potential labour-productivity gains, not necessarily a faster individual robot. Actual site utilisation, current market footprint, robot BOM and selling price must be independently verified. The previous discussion also identified Hong Kong CITF listing PA26-121 (V5.3); recheck live register and applicant eligibility before reliance. Fabrica also has a Fabricator robotic design/simulation initiative; do not treat it as a new invention of this project.

Public sources for rechecking:
- https://www.fabrica.ai/
- https://citf.cic.hk/
- https://www.bls.gov/oes/
- https://www.jobbank.gc.ca/
- https://taxsummaries.pwc.com/
All cited prospect names below are leads, not confirmed relationships.

### 1.2 Market selection
Initial weighting proposal: labour economics 25%, addressable construction demand 15%, technology adoption 15%, partnership availability 15%, laws/certification/import friction 10%, taxation 5%, localisation 10%, workforce/community acceptance 5%. Scores are analyst judgments, not estimates from a fitted model. Select markets by risk-adjusted contribution and capital efficiency, not total construction volume alone.

Near-term shortlist (strategic order, not statistically established):

| Market | Assumed loaded labour USD/hr | Manual USD/m² | Gross labour saving USD/m² at 2x productivity | Entry rationale |
|---|---:|---:|---:|---|
| Australia | 38 | 1.267 | 0.633 | Existing commercial traction; equipment hire |
| USA | 40 | 1.333 | 0.667 | High labour value; regional distributor and enterprise accounts |
| Hong Kong | 30 | 1.000 | 0.500 | Institutional funding route; local contractor partner |
| UK | 30 | 1.000 | 0.500 | Existing pilots and rental ecosystem |
| Canada | 35 | 1.167 | 0.583 | Shared North American distribution; prospective market |

Baseline manual output 30 m² per worker-hour. Gross saving = loaded wage / 30 × (1 - 1 / effective labour productivity multiplier). The wage inputs are illustrative USD scenarios, not nationally observed grouting-only costs. All gross savings exclude incremental robot costs and fees. Full tile installation and residential regrouting quotations are not comparable to new-construction grouting.

Additional illustrative loaded wages: Germany $35/hr; Japan $25; South Korea $20; Singapore $15; UAE and Saudi Arabia $5; Malaysia $4; India $3; Indonesia and Vietnam $2.5. India has high tile demand but weak labour-only savings (~$0.05/m² at 2x); the US scenario gives ~$0.667/m². Gulf economies are high-income, fast-building markets, not low-income countries. India and Gulf opportunities require scale, quality/rework savings, accelerated delivery, cheaper local manufacturing, subsidies or other measurable value. Japan/Germany/Korea offer advanced automation opportunities with localisation requirements; Malaysia offers proximity. Do not equate tile consumption with addressable robot demand.

### 1.3 Partners, laws, taxes and localisation
| Market | Illustrative partners | Headline tax screening | Legal/operating screening |
|---|---|---|---|
| Australia | Kennards Hire, Coates, Multiplex, specialist tilers; ARC/HaRTCon | 25–30% corporate, 10% GST | WHS plant safety, electrical conformity, importer and insurance requirements |
| USA | Daltile, Sunbelt Rentals, United Rentals, Turner, NTCA member firms | 21% federal corporate plus state tax; state/local sales taxes | OSHA, electrical/radio rules where applicable, customs, product liability; imperial units and regional support |
| Hong Kong | Gammon, Hip Hing, CIC/CITF, Housing Authority, specialist subcontractors | 16.5% standard profits tax; eligible two-tier relief; no VAT/GST | Local machinery/site safety, funding eligibility, compact layouts, Cantonese training |
| UK | Speedy Hire, WB Simpson, Mace, The Tile Association, Innovate UK | 19–25% corporate; 20% VAT | Machinery rules, applicable CE/UKCA, PUWER, maintenance |
| Canada | United Rentals, Sunbelt, PCL, EllisDon, local specialists, NRC IRAP via eligible local partners | 15% federal plus provincial; 5% federal GST plus applicable provincial taxes | Provincial safety and electrical rules, import requirements, local service |

These rates and legal categories were discussed as indicative screening information, not a legal opinion; verify current effective dates, product classification and exemptions. EU Machinery Regulation 2023/1230 applies from 20 Jan 2027; UK and EU rules differ. Gulf screening includes Saudi SABER/local content and UAE licensing/conformity. India screening includes customs, applicable BIS/wireless rules, local assembly and service. International models must account for withholding tax, permanent establishment, transfer pricing, origin rules, customs, VAT registration, repatriation, sanctions and data privacy. Actual certifications depend on the equipment and business activity. Singapore headquarters is the reference market.

Localisation includes grout chemistry, joint dimensions, tile finishes, language, electrical supply, dust/heat/humidity, workflow, software connectivity, spare parts and service response. Worker acceptance must be measured, not stereotyped: engage trade associations, train existing tilers as multi-robot operators, assess safety, compensation and job-security concerns. Cheap labour markets may benefit from local worker-operated shared fleets, if income and financing are viable.

### 1.4 Entry models
- Distributor purchase/resale: illustrative 20–30% dealer discount, minimum sales before territorial exclusivity, distributor handles customer acquisition, inventory and first-line service.
- RaaS/rental: equipment hire partners; monthly rental or usage fee; owner bears fleet capex.
- Pay-per-m²: verified accepted output; partner handles operations, Fabrica retains technology. 65/35 initial split was only a test assumption and may not support partner financing.
- Shared savings: verified labour/rework baseline and auditable savings; e.g. contractor retains 60%, Fabrica 25%, partner 15%; disputes and attribution matter.
- Materials alliance: certified compatibility, non-exclusive product bundling, royalty/referral income, co-funded tests. Avoid compulsory consumables initially.
- Regional JV or subsidiary only after recurring commercial demand; direct entry improves control but increases fixed costs and liability.
- Target mid-sized specialist flooring firms first: recurrent project pipeline and fewer procurement layers; large enterprises for scale, SMEs through aggregators, government agencies for eligible pilots, not a substitute for commercial demand.
- Example direct subsidiary fixed cost $200k/year and $530/month cash contribution per robot => about 32 active robots to cover fixed cost alone, before capital recovery and omitted costs.
- Indicative entry-budget bands (not quotes): distributor $10–30k; SME pilot $15–40k; public demo $20–60k; enterprise partnership $25–100k; regional fleet $75–250k; subsidiary $150–400k; assembly JV $250k–1m+.

### 1.5 Unit economics and sensitivity
Annual base scenario per robot: 36,000 m² accepted output, $0.35/m² usage fee, $12k assumed capital cost, three-year straight-line depreciation ($4k/year), Fabrica share 65%, Fabrica service/support allowance $3k/year, partner direct cost $1.8k/year. None are actual company financials.
- Gross usage billings $12,600; Fabrica retained revenue $8,190; partner allocation $4,410.
- Fabrica-owned: contribution after assumed depreciation $1,190 (14.5% of retained revenue); cash contribution before depreciation $5,190; simple hardware payback 27.7 months from steady state. Partner contribution $2,610 before omitted costs.
- Australia gross labour value $22,800/year; customer net labour savings after fee $10,200/year, before any other deployment costs.
- Partner-owned: shifts hardware capital/depreciation exposure; does not automatically improve whole-system economics. At 65/35, partner contribution after $4k depreciation is negative $1,390. Financing cash repayments differ from depreciation.
- For a 24-month capital recovery, 3,000 m²/month, $250/month servicing and 65% Fabrica share, required usage fee = (12,000/24 + 250)/(3,000 × 0.65) = $0.385/m² before omitted costs.
- Fleet scaling: 50 robots × $12k = $600k hardware capital; 100 × $8,190 annual retained usage revenue = $819k under base assumptions. Distinguish gross billings, recognised revenue, gross profit, contribution, operating profit, and cash flow. No accounting treatment or forecast is established.
- Simulator dimensions: ownership, productive area, loaded labour wage, effective productivity multiplier, usage price, revenue split, capex, service, partner costs, debt terms, grant eligibility. Run downside and utilisation sensitivities. Do not equate advertised maximum throughput with annual accepted output.

### 1.6 Financing and cash flows
Finance confirmed deployments differently from speculative R&D. Preferred sequence: customer and partner capital, eligible public support, debt against contracted cash flows, equity for uncertain development.
- Vendor finance: lender pays supplier upon qualifying delivery/acceptance; customer pays instalments. Prospects Siemens Financial Services, DLL, CHG-MERIDIAN, PNC, DBS/OCBC/UOB, rental companies; no confirmed financing relationships.
- Partner-owned fleets: reduce Fabrica upfront fleet exposure, but require sustainable partner economics and clarify residual value, guarantees, recourse, insurance, default, maintenance and software rights.
- Loan example $12k, 8% annual interest, 36 months: amortising payment approximately $376/month, ~$4,512/year (rounded). At 65% Fabrica share, partner cash contribution ~$4,410 - $1,800 - $4,512 = -$1,902. At 45% Fabrica share, partner gets $6,930 and contributes ~$618; Fabrica retains $5,670 and contributes $2,670 before its omitted costs. These are illustrative, not lender offers. Minimum utilisation, downside and default risk must be checked. 50 partner-financed robots could shift $600k gross hardware capital outside Fabrica; inventory and other cash needs remain.
- Customer deposits (30–50% proposed), delivery milestones, minimum annual volumes, prepaid rentals/subscriptions and distributor purchase commitments. Example 10 robots cost $120k; assumed selling price $18k each, 40% advance deposits = $72k cash; unfunded production cost falls to $48k (60% reduction). Deposits are not necessarily recognised revenue.
- Purchase-order and invoice financing for confirmed orders/creditworthy receivables; asset-backed debt for proven utilisation; venture debt only with repayment capacity; strategic equity for uncertain platform R&D. Monitor DSO, inventory days, cash conversion, burn, runway, covenants and debt service.
- Singapore BCA RLSS/BETC (reported up to 50% qualifying robot co-funding), Enterprise Singapore EDGE (reported up to 70% eligible SME internationalisation and generally up to 50% other activities), EFS fixed asset/trade/venture debt, Enterprise Innovation Scheme and Startup SG Equity: verify current terms, eligible expenditure, caps, ownership criteria and timing. Do not assume overseas fleet eligibility or combine funding twice. Hong Kong CITF supports qualifying local customer adoption, not necessarily direct income to Fabrica. Official starting points: https://www1.bca.gov.sg/ ; https://www.enterprisesg.gov.sg/financial-support/edge-grant ; https://citf.cic.hk/.
- Co-fund adjacent pilots: materials manufacturer, factory customer, developer/QA firm, research grant, chemical company or industrial partner. First three pilots aggregate $10–40k illustrative budget; at 50% co-funding, net exposure $5–20k if approved; reimbursement timing matters.
- Missing inputs: actual cash, burn, debt, margins, costs, receivables, grant history, capacity, utilisation, cash commitments and customer pipeline. Cannot establish actual runway or borrowing capacity without them.

## 2. Cross Engine exploratory commercial discovery
Repositories inspected across the project lineage (contents described here were inspected by the owner outside this repository; links and file paths are not re-checked here):
- `cross-engine` (branch `claude/sweet-rubin-x904zm`): https://github.com/rishab2114/cross-engine
  - Core graph: `src/discovery/graph.py`; candidate methods: `src/discovery/methods/candidates.py`
  - Phase 2 E01 trace: `experiments/phase2/e01/` (source → mechanism → solver-certified task)
- `GRAPH-main` (Graph-Forecast Fraud Scenarios): time-sliced co-occurrence forecasting across ATT&CK, Elliptic, Tornado Cash, AML literature and an Impact4Cast physics control. **Disambiguation:** earlier discussion described "GRAPH" as a financial analytics / MarketTwin system; those components appear to belong to `quantbot-intelligence` (https://github.com/rishab2114/quantbot-intelligence). Verify which repository holds which result before citing financial regime results.
- `Biomed-main` (BioMed research preview): hybrid BM25 + dense retrieval; `biomed/qualified_evidence.py` (context-keyed claim verification); `patches/cross-engine-deterministic-paths.patch`; `mvp/validation/` (offline blinded flat-report vs graph-explorer usability study).

Cross Engine uses a concept co-occurrence graph, normalised edge weight w(a,b) = cooccurrence(a,b)/sqrt(df(a)×df(b)), sums products along two-hop and three-hop paths, with a 0.5 three-hop penalty. Candidate methods also use relevance and dissimilarity; the commercial mini exercise did NOT run the full candidate selector, LLM pipeline, novelty validation or frozen research benchmark. The original corpus is economics/transport, not robotics. In the Phase 2 diagnostic, graph-path score did not outperform plain concept similarity. Association is not causation. The main research benchmark remains separate; do not disturb preregistration or make claims of superior discovery.

A small manually coded calculation used 20 source-labelled records, 24 nodes and 69 undirected edges. Corpus labels and tags were analyst-assigned; source text, provenance and document counts were not independently audited. Relaxed frequency filters; excluded targets directly co-occurring with 'grouting'. This is a toy calculation, not validated engine output, proof of novelty, or evidence that 20 source documents were independently verified. Preserve exact results and reproduce them from a later audited evidence set.

| Candidate | Path score |
|---|---:|
| BIM | 1.052 |
| Floor layout | 1.037 |
| Concrete joint sealing | 0.766 |
| Floor inspection | 0.740 |
| Quality assurance | 0.740 |
| Factory automation | 0.609 |
| Bathroom pods | 0.494 |
| Robot development services | 0.378 |
| Repeatability | 0.312 |
| Industrial floor maintenance | 0.150 |
| Warehouses | 0.122 |
| Parking garages | 0.087 |

Illustrative bridge paths: grouting → joint tracking/precision dispensing → concrete joint sealing → industrial maintenance; grouting → tiling → factory automation/bathroom pods; grouting → mobile autonomy/computer vision → inspection/QA; navigation → floor layout → BIM; design simulation → robot development services. Path score is not commercial feasibility. Floor layout ranks highly but has existing competitors (e.g., Dusty Robotics); partnership may be preferable.

### 2.1 Adjacent opportunities and priority
| Avenue | Pilot time assumption | Pilot budget USD | Reuse | Commercial formulation |
|---|---|---|---|---|
| Certified grout ecosystem | 2–4 weeks | 2–8k | Very high | LATICRETE/MAPEI/ARDEX: co-funded compatibility tests, voluntary certification, royalty or referral income |
| Prefabricated bathroom factories | 3–6 weeks | 3–12k | Very high if geometry fits | Greyform/EcoReadyBath/Roca: factory buys/finances robot; per-unit or per-m² fee/minimum commitment |
| Digital quality reports | 4–8 weeks | 5–20k | High if sensors adequate | Developer/QA specialist/NUS: reporting licence, independent verification and commission |
| Grout sealing/surface treatment | 6–10 weeks | 10–30k | High conditional | Chemical maker funds applicator trial; facilities partner sells treatment |
| Industrial concrete joint filling | 8–16 weeks | 20–60k | Medium–high | Sika/Tremco and flooring specialists: co-development, per-linear-metre usage |
| Property restoration/regrouting | 12–24 weeks | 30–100k | Medium | The Grout Medic, ISS, CBRE: franchise/maintenance partner; removal and dust tooling needed |

These are pilot allowances, not quotes or evidence of technical readiness. Additional longer-horizon ideas: Fabricator licensing, robotics design services across manufacturing/packaging/material handling, fleet/BIM integration with complementary robotics firms, automated tile laying, layout and pavement sealing; avoid building every robot independently.

Validation gates: two compatible formulations + signed royalty/usage contract; 20 representative factory units with acceptable quality and cycle time; 30 floors independently checked for QA accuracy (not an official inspection certification); surface treatment coverage/durability/safety; 100 m joint-fill trial; restoration without tile damage. Check actual safety, geometry, chemicals, dispensing and cleaning requirements. Example source starting points: https://www.laticrete.com/ ; https://www.mapei.com/ ; https://www.sika.com/ ; https://www.dustyrobotics.com/ . Validate the EcoReadyBath/Roca and NUS FIDbot precedents directly; don't rely on unverified claims.

Illustrative annual opportunity model (different scales; not comparable TAM, not additive or forecast):
| Avenue | Assumed volume × fee | Fabrica revenue share | Retained revenue USD | Direct cost USD | Contribution USD / margin |
|---|---|---:|---:|---:|---|
| Grout royalties | 1m m² × $0.03 | 100% royalty | 30,000 | 8,000 | 22,000 / 73.3% |
| Factory grouting | 36k m² × $0.35 | 65% | 8,190 | 3,660 | 4,530 / 55.3% |
| QA reporting | 36k m² × $0.12 | 80% | 3,456 | 1,500 | 1,956 / 56.6% |
| Surface treatment | 30k m² × $0.50 | 65% | 9,750 | 6,100 | 3,650 / 37.4% |
| Joint filling | 20k linear m × $1.20 | 60% | 14,400 | 9,000 | 5,400 / 37.5% |
| Restoration | 18k m² × $1.50 | 55% | 14,850 | 12,200 | 2,650 / 17.8% |

Direct-cost inputs: variable USD/unit + annual fixed allowance respectively 0.005+3000, 0.06+1500, 0.025+600, 0.12+2500, 0.25+4000, 0.40+5000. Excludes hardware acquisition/depreciation in adjacent model (assumes existing/partner hardware), overhead, tax, financing and ramp-up. The material supplier's separate economics are not included. Revenue-sharing and fee assumptions must be negotiated; not forecasts or gross margin in an accounting sense. Recovery time = pilot expenditure/annual contribution × 12 months, measured only from steady state. Avoid double-counting overlapping robot usage/customers.

Recommended allocation of incremental resources (hypothesis): core international grouting 45%, materials 20%, bathroom factories 15%, QA reporting 10%, other R&D 10%. Three first-stage priorities: materials, factories, QA. Proposed 90-day plan: days 1–15 validate costs, laws and partner leads; 16–30 interviews and shortlist; 31–60 controlled paid pilots; 61–90 commercial agreements with utilisation, support and quality conditions. No external contacts or pilots were executed in this conversation.

## 3. STRATOS: commercial product concept
A Business Opportunity & Expansion Intelligence Engine which continuously maps external developments to company capabilities, objectives and constraints:
- Where to expand, what to build, whom to partner with, how to finance, what risks and opportunity costs exist, and when to act.
- Cover government policy, subsidies, procurement, taxes, trade/tariffs, foreign ownership, labour laws, product certification, sanctions, local conditions, labour/productivity, adoption and community reaction, market progress, industry and company developments, patents/research, competitors, financing, suppliers and customers.
- Track specific companies and industry-specific events, including contracts, new products, partnerships, acquisitions, financials and emerging technologies.
- Deliver a persistent company profile, dated evidence and recommendations that update when conditions change, not a static report or generic chatbot.

Proposed architecture (revised 5 Dec 2026 to anchor on modules reported in `Biomed-main`, `cross-engine` and `GRAPH-main`):
1. **Evidence collection & qualified provenance** (pattern from `Biomed-main`): official laws/tax agencies, policy/procurement, structured macro/industry data, patents, corporate disclosures, research and permissioned customer data. Every extracted claim carries mandatory context keys (jurisdiction, effective date, eligibility scope, source locator, snapshot hash), modelled on `biomed/qualified_evidence.py`, so incompatible contexts cannot be silently blended.
2. **Typed temporal knowledge graph**: companies, capabilities, products, market segments, jurisdictions, policies, sources and evidence atoms. Deterministic traversal (pattern from `patches/cross-engine-deterministic-paths.patch`).
3. **Hybrid retrieval + sparse-graph candidate discovery**: BM25 + dense retrieval baseline paired with two/three-hop paths, tested against retrieval-only and popularity-stratified baselines. Graph paths are promoted only where the graph is sparse enough for structure to add lift.
4. **Temporal discipline & stress evaluation** (pattern from `GRAPH-main`): strict pre-cutoff snapshots, popularity-stratified evaluation, block resampling. Financial regime/MarketTwin ideas stay separate (`quantbot-intelligence`); co-occurrence is never treated as causal commercial lift.
5. **Certified economic decision layer** (pattern from `cross-engine` E01): eligibility, feasibility, landed cost, revenue, margins, cash flow, partner economics, financing and sensitivity, binding cited evidence atoms to deterministic calculation receipts (source → assumption → unit-economics certificate) with an independent constraint checker.
6. **User outputs (phased):** evidence-linked opportunity cards, unit-economics/financing sensitivity sheets and exportable briefs first. Continuous policy radar, early warning and enterprise dashboards are deferred until willingness to pay is validated.
7. **Feedback:** decisions and outcomes update calibrated rankings once enough permissioned outcomes exist. Do not train on confidential client material without explicit agreement.

### 3.1 Industrial ecosystem & spillover engine
User explicitly requested substitutes, complements and trickle-down industries where existing work/technology could be added. This is a central product requirement.
| Relationship | Meaning | Example from Fabrica |
|---|---|---|
| Substitute | Alternative satisfying similar demand; threat/opportunity | Manual grouting, grout-free floors |
| Complement | Increases value of existing offering | Compatible grout, financing, complementary robots |
| Upstream | Inputs, suppliers, components, manufacturing | Robotics hardware and material suppliers |
| Downstream | Buyers, channels, maintenance/aftermarket | Facilities management, restoration |
| Adjacent | Transferable technology or skills | Joint sealing, bathroom pods |
| Induced | Demand created by adoption | Operator training, fleet management |
| Indirect spillover | Second/third-order effects | Subsidy → adoption → demand for financing, servicing, materials |
| Underutilised assets | Reuse IP, data, skills, infrastructure | Fabricator design simulation, reporting data |

Additional modules (long-term roadmap, NOT MVP scope): substitution intelligence, complementarity/bundling, value chain explorer, economic spillover propagation, technology transfer, industry convergence, resource reallocation, make/buy/partner, cannibalisation, opportunity timing. Model positive and negative effects, competing pathways, lags, bottlenecks, feedback loops, and counterfactuals. A subsidy announcement does not imply uptake or eligibility; input-output linkage is not a company-specific causal claim.
Economic foundations: cross-price elasticity (where estimable), input-output analysis and supply/use tables, economies of scale/scope, transaction costs, comparative advantage, game theory, real options, opportunity cost and network effects. Quantify spillovers with documented data/assumptions and uncertainty, avoid arbitrary probabilities.

### 3.2 Data strategy and governance
Public sources to investigate:
- World Bank Indicators API: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api
- WTO: https://data.wto.org/
- ILOSTAT: https://ilostat.ilo.org/data/
- OECD corporate tax and STIP Compass: https://www.oecd.org/ ; https://stip.oecd.org/stip/
- UNCTAD investment policy: https://investmentpolicy.unctad.org/
- National statistical office input-output and supply/use tables; OECD ICIO, Eurostat, national accounts, industry classifications (ISIC/NAICS/NACE).
- SEC EDGAR: https://data.sec.gov/ ; company filings and corporate publications
- OpenAlex: https://openalex.org/
- EPO: https://developers.epo.org/ ; WIPO PATENTSCOPE: https://www.wipo.int/patentscope/
- EU procurement TED: https://developer.ted.europa.eu/ ; national tender portals.
Check licences, retrieval limits, redistribution, dates, entity matching and jurisdiction-specific accuracy. Start with a bounded 10–15-market/one-industry dataset, not a promise of comprehensive global law coverage. Distinguish announcement, enactment, effective date, expiry, eligibility and retrieval date. Save source URL, excerpt or permitted reference, extraction method, confidence/verification status and contradictory evidence. Multilingual/legal review is essential; high-stakes outputs must be checked by qualified professionals. Protect private tenant data using access controls, encryption, retention/deletion, audit logging, isolation and explicit consent; no private source data in this public repository.

### 3.3 Company data dependency: three product levels
User questioned whether actual internal company data is necessary. It is necessary for precise company-level financial feasibility but NOT for the initial public-data MVP.
1. Public intelligence: company websites, patents, filings, industry data and policies; identify possible opportunities, threats and partners. No client cooperation required.
2. Company-assisted: structured questionnaire/optional ranges for technology, manufacturing costs, margins, capital, capacity, engineering resources, current channels, customers, CAC and objectives. Personalised feasibility without requiring exact confidential data.
3. Deep enterprise: permissioned internal sales/finance/operations, actual unit economics and historical decision outcomes. Detailed cash-flow/resource optimisation and monitoring.
Public-data product can scan industries, identify firms potentially affected by policies or substitutes, partner fit, underutilised technology, complementary industries and second/third-order effects. Customers include consultancies, corporate strategy teams, VCs/PE, manufacturing/robotics SMEs and investment agencies. Company-specific product provides an optional paid upgrade. Never claim a confidential-data integration itself is a moat: GPT/Claude can connect to documents too.

## 4. Critical challenge: why not just GPT or Claude?
User explicitly asked whether this is worth doing if GPT/Claude can do all of it. Answer: ordinary deep research, reports, dashboards, financial modelling, policy lookup, partner suggestions and monitoring can already be replicated with general AI and tools. A prettier dashboard or graph by itself is not a defensible business. AlphaSense, GlobalData, CB Insights, PitchBook, Altana and consulting firms are competitive reference points; verify current offerings before a competitor claim.
Potential differentiation, NOT established:
- **Context-qualified evidence provenance** (strongest near-term candidate): preventing incompatible jurisdictions, outdated tax/grant rules or mismatched labour baselines from silently mixing in a recommendation (pattern from `Biomed-main`'s `qualified_evidence.py`). Caveat: the pattern itself is easy to copy and an LLM can be prompted to tag claims; any moat is the curated, checked evidence set plus the independent checker, and only if a blinded test shows it catches errors a well-prompted LLM misses.
- **Auditable, solver-checked economic certificates**: every unit-economics, payback and financing output bound to verified source atoms and an independent constraint checker (pattern from `cross-engine` E01), not LLM arithmetic.
- Persistent, validated, temporal industry relationship dataset with provenance and quantitative dependencies, where graph sparsity supports structural lift over plain retrieval.
- Faster/cheaper repeat analysis, change-triggered recomputation and blinded-review accountability (reusing the `mvp/validation/` paradigm).
- Proprietary permissioned dataset of successful and failed commercial decisions, if acquired with customer consent.
Do NOT build a full worldwide platform before demonstrating incremental value and willingness to pay. If ordinary AI is equally effective and cheaper, stop/pivot to consulting workflow or retain as research tooling.

## 5. Research validation and MVP
Empirical baseline across the three inspected repositories *(reported from the owner's inspection of that repository on 5 Dec 2026; not re-checked in this repository)*:
- **Cross Engine:** December 2 README reports v2 matcher holdout classification precision 43/47 and recall 43/43 against same-family model references, hard-negative specificity 11/15; main generation completed 2,000 slots with labelling/analysis held for audit recheck. These are not independent commercial validation. The Phase 2 reverse-tracing diagnostic found plain concept similarity beat graph path score. Phase 2 E01 demonstrated a CPU-only source → mechanism → solver-certified task pipeline (CP-SAT + independent checker).
- **GRAPH-main:** updated 3 Dec 2026. On ATT&CK (49–66% edge density) supervised graph forecasters did not beat technique popularity. On Elliptic, pre-registered S1 failed and the post-shift lead weakened on reanalysis. On sparse literature graphs structure did beat popularity: AML literature (2013→2016) +0.212 [+0.203, +0.219] after vocabulary-leak correction, and structure helped on the sparse Impact4Cast physics control (37,960 concepts). Stage 2 Tornado Cash is on hold pending re-review and owner approval.
- **Biomed-main:** matched-budget pilot on 20,022 sentences from 179 PMC articles. Hybrid + BioMed graph recovered 7/15 exact answers on reworded questions vs 6/15 for hybrid alone and 6/15 for a rewired graph; direct passage search recovered 7/15; masked checks 107/107 vs 76/107 for graph. Graph retrieval advantage remains unproven; the reusable assets are `qualified_evidence.py`, the deterministic-paths patch and `mvp/validation/`.

Do not alter any of the three existing repositories' frozen benchmarks or branches to build STRATOS.

**First controlled experiment (Experiment 1, revised 5 Dec 2026):**
- Question: do qualified-evidence + certified-economics opportunity cards catch more eligibility, context and financial errors than GPT/Claude Deep Research, at comparable cost, in a blinded review? The earlier framing ("does the graph rank expansion industries better") is now secondary: a clean LLM comparison on historical rankings is close to impossible, because a clean case needs a decision after the model's knowledge cutoff with a known outcome.
- Start with Fabrica as an illustrative case, then a small set of companies (robotics/manufacturing first); use point-in-time evidence and avoid leakage/survivorship bias.
- Methods: GPT Deep Research; Claude Research; the same LLM prompted to attach context keys to every claim (structured-evidence prompt baseline); hybrid BM25 + dense retrieval; deterministic graph multi-hop; combined qualified-evidence + graph + certified economic modelling. Match sources, time cutoff, cost, model and shortlist size where feasible; disclose unmatched compute.
- Blind expert review: adapt the `mvp/validation/` harness to compare flat LLM briefs against STRATOS cards on factual accuracy, invalid/mismatched claims caught, eligibility, financial accuracy, source accuracy and actionability.
- Proposed aspirational targets from conversation: >=95% factual accuracy (high-risk claims require explicit verification), >=80% actionable, 30% lower research cost or 20% improvement in useful opportunities versus strongest comparable baseline. Define denominators, samples and confidence intervals before testing. These are NOT achieved results; revise thresholds before preregistration.
- Historical reverse test: company information available before expansion; later entry is not proof of profitability. Include failures and alternatives. Separate association vs prediction vs causal claim. LLM baselines are only uncontaminated on decisions after their knowledge cutoff (for web-browsing tools, after their run date) or in prospective tests.
- Proposed larger corpus later: 20k research papers, 5k patents, 2k commercial/policy documents, 20 markets; start with a much smaller source-audited set. More data alone isn't validation.
- Build the MVP as a narrow-domain, public-data **Qualified Opportunity & Feasibility Engine** (construction/industrial robotics across 10–15 markets), with optional company-assisted range inputs and evidence-linked, calculation-certified opportunity cards, not a generic global chatbot.
- Technical plan: source registry, ingestion/dedup/entity resolution, qualified-evidence store, typed temporal graph, structured metrics, hybrid retrieval baseline, deterministic path explorer, evidence verifier, certified economics simulator, opportunity ranking, benchmark harness, reporting and feedback ledger. Preserve reproducible snapshots, code revisions and licence references. No GNN or fine-tuning until demonstrated need.
- Proposed rough roadmap: weeks 1–2 narrow qualified-evidence prototype; weeks 3–4 selected economic/policy sources and certified unit-economics module; month 2 Experiment 1 (vs GPT/Claude); month 3 manually assisted paid pilot briefs; months 4–6 software dashboard only if paid pilots and the benchmark pass go/no-go gates. Timelines are hypotheses. The approved demand memo (`docs/memos/stratos-demand-discovery.md`) gates product software on the 2026-12-31 payment test; only code Experiment 1 needs is exempt.

## 6. Business model
Start with manually assisted, paid strategy assessments to test willingness to pay; do not invest in broad software ahead of proof. Potential test prices (USD, unvalidated): one-off report $250–1k; comprehensive assessment $1k–5k; startup subscription $99–299/month; SME $499–1,499/month; enterprise $2k–10k/month; white-label/API custom. Example 50 × $499 = $24,950 MRR / $299,400 ARR; at 20% direct delivery costs, $239,520 annual contribution before payroll/overhead/CAC/tax. Not a forecast. Track cost of evidence/data licences, inference, analyst verification, onboarding, legal/compliance, retention and customer acquisition. Public intelligence product first; optional private company integration second.

**Viability note (5 Dec 2026):** expansion decisions are episodic, not daily workflows, so self-serve SaaS at $99–299/month is vulnerable to churn and to direct substitution by ChatGPT/Claude subscriptions ($20–200/month). Recurring buyers are multi-company decision makers: boutique strategy consultancies, VC/PE diligence teams, corporate M&A/strategy units, trade/investment agencies and equipment-finance lenders. First commercial test: productised assessments ($1.5k–5k per company) on the internal pipeline; recurring SaaS/API only once multi-company buyers ask for repeat runs or periodic policy/grant re-checks.

## 7. Decisions, pending questions, and next actions
**Decisions from discussion**
- Treat this as a distinct commercial research vertical derived from Cross Engine, GRAPH and BioMed; working name STRATOS, repository Company-graphing.
- Core focus: cross-industry opportunity discovery, substitute/complement/upstream/downstream and spillover relationships, context-qualified evidence provenance, and auditable quantitative feasibility, not commodity LLM reports.
- Public data first; internal company data optional (or range-based) until precise feasibility is requested.
- Benchmark against GPT/Claude and hybrid retrieval before substantial software development; do not assume graph superiority.
- Fabrica is illustrative case one, not an established customer or pilot.
- 5 Dec 2026: primary differentiator reframed from "graph path discovery" (unproven on dense/small graphs in all three repos, as reported) to "qualified evidence + certified economic feasibility + sparse cross-industry discovery".
- 5 Dec 2026: reuse the `qualified_evidence.py` pattern, the `mvp/validation/` blinded-review harness and the E01 certification pattern, without modifying upstream frozen branches.
- 5 Dec 2026: keep `GRAPH-main` (fraud/ATT&CK/AML literature forecasting) separate from `quantbot-intelligence` (financial analytics/MarketTwin) in all specs.
- Keep this master discussion log and future evidence/code/benchmarks/decisions documented. No changes to original engines in this task.

**Open questions / immediate backlog**
1. Define minimal ontology and qualified-evidence standards (borrowing context keys from `Biomed-main`), including time validity, jurisdiction, eligibility scope, and direction/sign of relationships. Draft: `docs/specs/stratos-schema-v0.2.md`.
2. Choose first narrow industry (construction/industrial robotics) and 10–15-market coverage; audit dataset sources, licence and retrieval method.
3. Reproduce the mini Fabrica graph with audited source documents, explicit tags and citations; measure graph density and compare deterministic multi-hop paths against hybrid retrieval.
4. Build the structured company profile and certified financial-assumptions schema (E01 receipt/checker pattern), with public/assisted/enterprise data separation.
5. Define evaluation questions and preregister Experiment 1 baselines (GPT/Claude Deep Research, structured-evidence prompt, hybrid retrieval, STRATOS), adapting `mvp/validation/` for blinded human review.
6. Design a bounded spillover prototype using OECD ICIO / national input-output tables as macro context only; MVP spillover limited to 1–2 hop source-backed value-chain edges with sensitivity ranges; separate descriptive linkage from causal claims.
7. Validate customer problem and willingness to pay via permissioned interviews (robotics/industrial SMEs, corporate strategy, VC/PE, consultancies) targeting paid assessments ($1k–5k) before building SaaS. See the approved memo for quota and kill dates.
8. Establish security, legal review, grant/tax change tracking, data licensing and no-confidential-data policy.
9. Create further docs/code/tests only when scoped; maintain dated additions here and avoid unsupported claims. No production implementation, customer interviews, external contacts or grants have been secured.

## 8. Concept, logic & viability assessment (5 December 2026)

### 8.1 Overall verdict
Conceptually sound as a specialised vertical workflow; high risk if pitched as a general-purpose "graph AI" SaaS. Cross-checking the concept against the results reported from `cross-engine`, `GRAPH-main` and `Biomed-main` shows four structural stress points to resolve before production code.

### 8.2 Logic audit
1. **Graph-density trap.** In the reported results, graph structure beat simpler baselines only on large, sparse graphs (AML literature, Impact4Cast physics control). On dense or small graphs (ATT&CK at 49–66% density, the Cross Engine reverse-tracing diagnostic, BioMed's 179-paper panel) graph traversal matched or lost to popularity or hybrid retrieval. A 24- to 500-node industry graph will likely underperform hybrid retrieval + an LLM; treat the graph as a traceability and audit structure unless a large, sparse cross-sector graph is built.
2. **Evidence qualification beats discovery.** The Fabrica case's highest-value insights were context mismatches, not discoveries: new-construction grouting ≠ residential regrouting; a 65/35 split makes partner-owned fleets cash-negative (−$1,902/yr on an 8% loan); CITF supports local HK adopters, not direct supplier revenue; India's tile volume fails labour-only ROI (~$0.05/m²).
3. **Spillover / input-output risk.** National IO tables (ISIC/NAICS) are too coarse to separate tile grouting from joint sealing. Automating multi-order spillover early produces false precision; use IO tables as macro context and limit MVP spillover to 1–2 hop source-backed edges with sensitivity ranges.
4. **Scope-to-resource mismatch.** Section 3's full platform needs a funded data-engineering team. MVP scope: one vertical (industrial/construction robotics) × 10–15 markets × public + range-assisted inputs.

### 8.3 Commercial viability & go-to-market
- Episodic vs recurring demand: see the section 6 viability note.
- Pricing and wedge: productised assessments ($1.5k–5k) on the internal pipeline first; recurring SaaS/API only after multi-company buyers ask for repeat runs.
- **Hard go/no-go before building software:** in Experiment 1 (blinded review), STRATOS must either (a) catch materially more eligibility/financial/context errors than GPT/Claude Deep Research on the same budget, or (b) give comparable decision quality at significantly lower analyst verification time. If it fails both, keep it as internal research/consulting tooling.

## 9. Dated additions

### 2026-12-04: STRATOS prototype (PR #1) and first review
- Built a first prototype for backlog item 1 (typed, temporal, evidence-carrying ontology) plus a benchmark harness skeleton for item 5. Code in `stratos/`, Fabrica seed graph in `data/fabrica_seed.json` (31 edges, all unverified hypotheses, asserted 2026-12-04). This was built before the scope was formally agreed (see item 9); it stays a draft PR.
- A gstack `/review` (six specialists, a red team and an adversarial pass; the Codex second-model review was unavailable) found five blocking defects. All five are fixed, each with a regression test:
  1. Time slicing kept "verified" status after its verifying evidence was removed. That crashed the benchmark and leaked hindsight confidence into the past.
  2. Undated hypotheses appeared at every past date. Edges and nodes now carry `asserted_on`, and undated hypotheses are excluded from historical cuts.
  3. Scores counted paths that share edges as independent. They now use edge-disjoint paths only, and evidence-backed paths rank first.
  4. LLM rankings were not cleaned: duplicates inflated precision. Rankings are now cleaned, empty scores are null, and comparisons are paired on the same cases.
  5. Substitution threats ignored direction.
- Still open (recorded in README "Known limitations"): unversioned node descriptions (hindsight in the text baseline); no refuting-evidence stance; no separate announcement/enactment/effective dates; spillover hides opposing paths; exhaustive path search won't scale; confidence weights are placeholders, contrary to "avoid arbitrary probabilities".
- New point for section 5: training-data contamination. Point-in-time data does not stop an LLM baseline from *remembering* outcomes. LLM baselines are only clean on decisions after their knowledge cutoff (for web-browsing tools, after their run date), or in prospective tests.
- No benchmark has been run; no result in this repository is evidence that the approach works.

### 2026-12-05: demand memo, viability reframe, ontology draft
- gstack `/office-hours` (startup mode) found no demand evidence yet: no paying or outside user, the status quo workflow unobserved, no named buyer. Approved memo: `docs/memos/stratos-demand-discovery.md` (15 decision-maker conversations by 2026-12-18 with a $500 ask; kill/continue payment test 2026-12-31).
- Owner's cross-repository viability audit added as section 8; the differentiator is reframed to qualified evidence + certified economics. Cross-repository figures in sections 5 and 8 were reported from the owner's inspection and are not re-checked in this repository.
- Experiment 1 reframed from historical ranking to a blinded error-catching comparison, because clean historical LLM comparisons need post-cutoff decisions with known outcomes, which barely exist yet.
- Ontology / qualified-evidence / 3-tier schema draft v0.1 recorded in `docs/specs/stratos-schema-v0.2.md`. Several JSON blocks from the source draft did not survive transfer and are marked missing there.

### 2026-12-05 (later): source audit, sector-agnostic Experiment 1 harness, multi-sector seed set
- Owner sent schema v0.2 (two products on one schema; 9 Tier 2 inputs) and a Product 1 scanner spec. Saved as `docs/specs/stratos-schema-v0.2.md` and `docs/specs/product1-scanner-v0.1.md`. Their JSON blocks arrived empty and are marked missing.
- Audit (`docs/audits/sources-and-markets-2026-12-05.md`):
  - EU 2023/1230 date verified.
  - CITF applicant rules verified; item `PA26-121` not found.
  - Singapore PIP stale; RLSS funds providers, so supplier eligibility differs by scheme.
  - US $30–40/hr is loaded cost, not wage (BLS median wage ~$23.5–26.8/hr).
  - The "minimum viable split 45/55" is wrong: break-even operator share is 0.499.
  - Low-wage markets renamed from "negative controls".
- Built, sector-agnostic and stdlib-only:
  - `stratos/stats.py`, `stratos/evidence.py` (gate + public-repo guard), `stratos/certificate.py` (two code paths; reproduces −$1,902, 27.7 months, $0.385/m²) and `stratos/exp1.py`;
  - CLI `python -m stratos exp1 validate|coverage|seal-key|verify-key|score|certify|gate`;
  - 32 new tests, 57 in total.
- Seed dataset `benchmarks/exp1/cases/`: 24 questions, 6 sectors, 12 markets (4 pilot, 20 main). Most source packs are still to be collected; no error key exists yet.
- Deviation, recorded: the CEO review said to run the pilot by hand before writing the gate code. The owner asked for the harness now, so the gate and certificate were built before the pilot. The pilot gate still decides whether more product code follows.


### 2026-12-05 (evening): owner decisions, second-family review, spec blocks
- Owner decisions recorded in `docs/plans/exp1-blinded-error-catching.md`:
  - the graph kill rule is replaced by Experiment 1;
  - the owner authors the pilot key; paid analysts only after both gates pass;
  - software stops after the pilot if no one agrees to pay $500 by 2026-12-31;
  - "inconclusive" counts as a fail for SaaS;
  - catching errors with zero unsafe accepts is primary, and time is secondary.
- Gemini second-family review (owner-run, logged as reported). Pilot gate changed from "+0.15 recall" to a mechanism sanity gate: no unsafe accepts, false flags no worse, at least 1 unique catch. The pilot uses the automated gate and checker.
- The owner's context-key contract (8 keys incl. `as_of_date`, `currency_fx_basis`; tiers `verified_primary` / `secondary_screening` / `illustrative_assumption`; decisions `wrong_context`, `incomplete_context`, `future_leakage`, `not_yet_effective`, `expired_evidence`, `unverified_source_tier`) replaces the provisional one in `stratos/evidence.py`. Lists mean "any of".
- Spec blocks 1–4 added to `docs/specs/stratos-schema-v0.2.md`. Public source registry saved as `docs/specs/public-source-registry-v0.1.md`; its section 4 is still missing.
- The owner's `stratos_core.py` and `stratos_validation_harness.py` (pasted, not committed) were reviewed. Findings are in the session reply; the main ones are noted in the plan's final gate.
- 67 tests pass.

## 10. Pilot 4 Empirical Evaluation & Archive Decision (7 December 2026)

**Status.** Standalone STRATOS software development is closed following the descriptive three-arm pilot `pilot4-live-2026`. The prototype was evaluated at commit `2245812` on draft PR #1, where 99 tests passed.

**Scope.** Four hypothetical business claims were evaluated against publicly verifiable primary sources as of 7 December 2026. There were no independent blinded reviewers. Four cases are below the six-pair minimum for a formal Experiment 1 go decision. The two ChatGPT arms used different prompt wording, so the comparison is directional.

### 10.1 Setup

1. **US battery storage.** IRC Sections 48E, 45X and 48C, and IRS Notice 2026-15 on prohibited foreign entity (PFE) material assistance.
2. **EU HR SaaS.** Regulation (EU) 2024/1689 (AI Act), as amended by Regulation (EU) 2026/1744.
3. **EU specialty steel.** CBAM's 50-tonne annual importer threshold and Implementing Regulation (EU) 2026/2498.
4. **Singapore logistics SME.** Enterprise Singapore's EDGE Grant, which opened on 30 September 2026 following the cessation of MRA, EDG and PSG on 29 September.

### 10.2 Observed results

| Arm | Headline outcome | Source access and limitations |
|---|---|---|
| **1. Fresh signed-out ChatGPT with live web search and zero attachments** | Rejected all four proposed business decisions and found the relevant 2026 rule or programme change in each case. | Made a material numerical error, giving **40% instead of 55%** for the 2026 energy-storage PFE material-assistance cost ratio. It also omitted the separate 45X PFE tax-year cutoff, the AI Act Article 27 deployer trigger and the 1 January 2027 EDGE claim opening. ChatGPT displayed 19–58 seconds of work. Completed replies were first observed 66–105 seconds after submission. [IRS Internal Revenue Bulletin 2026-11](https://www.irs.gov/irb/2026-11_IRB) |
| **2. Fresh signed-out ChatGPT with frozen primary-source packs** | Rejected all four proposed business decisions, matched **8 of STRATOS's 9 context flags**, and caught each named threshold or rule tested, including 30% ownership, the pre-application deposit restriction, the 50-tonne threshold, 6% versus 30%, and 45X/48C overlap. | Finished replies were first observed within 34–43 seconds per case. No costly unsafe accept was identified that STRATOS caught. It missed the 1 January 2027 EDGE opening, which STRATOS flagged, and omitted separate registration details. |
| **3. STRATOS prototype with SQLite/FTS5, the context gate and the financing certificate** | Flagged **9 of 11 context checks** after an analyst structured **26 evidence atoms**. | Eight of ten specified URLs returned usable text. Both EUR-Lex URLs returned empty bodies, so official Commission pages supplemented the pack. The Article 49 page succeeded after an HTTP 429 retry. Context checks did not evaluate numeric or boolean eligibility such as the ownership threshold or a prior deposit. The asset-financing certificate did not fit the two non-robotics financial cases. |

### 10.3 Decision and reusable work

1. **Standalone commercial development is archived.** The owner concluded that the pilot did not demonstrate a standalone software advantage. The live-search arm found the recent rules and rejected all four proposed actions. Given the frozen sources, the LLM covered more of the eligibility and commercial analysis than the deterministic context checks. The checker added a timing catch that did not alter the Singapore decision.
2. **Engineering and paid evaluation are closed for this product.** Pause software, database and UI work in this repository. Close out the proposed 12-case paid reviewer benchmark and enterprise infrastructure work.
3. **Retain the analyst checklist.** The five output labels (Verified fact, Calculated result, Assumption, Discovered hypothesis, Unverified information) and deterministic financing and sensitivity checks remain available for manual advisory work.
4. **Record the open research observation.** The 40% versus 55% error despite finding relevant IRS guidance illustrates a passage- and table-level claim-verification problem. Any follow-up belongs in the separate `Biomed-main` and `cross-engine` research tracks.

The public archive contains the audit, pilot results, raw live-search replies and source receipts. The full source packs, database and private key remain in the Git-ignored workspace pilot directory. [Pilot 4 archive](docs/archive/pilot4-2026-12-07/README.md)

## 11. LLM error-rate study (8 December 2026)

**Why.** Pilot 4 (§10) and Experiment 1 tested whether STRATOS catches errors, on 4 cases. Neither measured how often general LLMs get dated rule-change questions wrong in the first place. Pilot 4's live-search arm got all 4 verdicts right but stated one decisive number wrongly (40% instead of 55%). If such errors are rare, the hand-delivered "decision check" service has no wedge. If they are common, the archived answers become the sample to show buyers.

**What.** A preregistered, owner-run measurement with no code and no paid reviewers, so it does not reopen the work closed in §10.3:

- 30 business-decision questions across 12 markets and the EU: 20 on 2025–26 rule changes, 10 stable controls. Each asks first for the deciding fact (without giving it), then for a yes/no decision; 15 "yes" and 15 "no" verdicts.
- ChatGPT, Claude and Gemini consumer apps with web search: 90 answers, plus 60 repeats for consistency.
- Headline: the share of answers that state the deciding fact wrongly or leave it out; wrong verdicts are a secondary measure, because a guess gets half of them right.
- Fixed decision rule: below 10% stop; 10–20% unclear; 20% or more the pitch is credible.
- The answer key is private and git-ignored. It is sealed by SHA-256 before the first run, after the owner checks every item against its official source.

Protocol: [docs/plans/llm-error-rate-study.md](docs/plans/llm-error-rate-study.md). Materials: `benchmarks/llm-error/`.

**Next.** The owner verifies and seals the key, then collects answers within 7 days.
