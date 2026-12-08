# Company Graph / STRATOS product audit

This archive preserves findings as recorded on each date. The high-priority implementation findings were addressed in commit `2245812`. The subsequent Pilot 4 record below closes standalone development.

**December 6, 2026**

## Verdict

STRATOS can support an analyst-led expansion evidence memo today. Give it a manually assembled graph, candidate evidence and explicit financial assumptions, and it can rank leads, expose evidence gaps, flag some mismatched inputs and recompute one asset-financing scenario. The repo contains a local Python library and CLI. Delivery of a buyer-ready memo requires analyst research, judgment, source inspection and independent recomputation.

The GitHub default branch at `4ce2b65` contains one file, the project discussion. The runnable prototype is on the only other branch, the open draft PR #1 at `a446673`. No GitHub release or Actions run was returned. Deployment status could not be established from the connector. [Default branch](https://github.com/rishab2114/Company-graphing/tree/4ce2b65cdb8ff672bce06e278299490dc36f18a8) · [Draft PR #1](https://github.com/rishab2114/Company-graphing/pull/1)

## What it can do today

| Capability | What works | Boundary for a buyer |
|---|---|---|
| Model a company and its ecosystem | Load a typed JSON graph, validate links and basic evidence rules, filter by date and show verification counts. | Inputs are curated. Date cuts still see unversioned descriptions and undated nodes. Existing graph edges and qualified evidence atoms use separate code paths. |
| Find expansion leads | Rank substitutes, complements, upstream/downstream opportunities, adjacencies, induced demand and capability transfer. Show paths, evidence gaps, candidate partners or policy enablers and a plain text-similarity baseline. | Scores use placeholder weights. Search is bounded and designed for small graphs. A high-scoring path does not establish commercial feasibility. |
| Surface threats and spillovers | Flag directed substitutes. Propagate signed effects from a supplied event and show order of effect and company relevance. | Coefficients are uncalibrated. The strongest path can hide competing effects. No causal or quantitative forecast follows from the sample. |
| Check evidence context | Compare jurisdiction, as-of date, sector, entity role, metric, units, currency/FX basis and verification tier. Flag future, premature, expired or incompatible evidence. | Checks compare submitted fields. A `compatible` result does not authenticate the source, establish that it supports the claim, or look up current regulations. |
| Recompute illustrative economics | Produce an assumptions ledger, hashes, loan payment, annual debt service, partner cash flow, operator contribution, payback and partner break-even split. Optional inputs cover per-unit recovery fee and a capacity check. | It models one financing structure per ledger. An analyst supplies inputs, validates units and handles market sensitivity, taxes, FX, landed cost and entry-model comparison elsewhere. |
| Evaluate whether the method helps | Historical harness compares graph and similarity against imported rankings, filters known-cutoff contamination and reports precision, failure rate, hit rate and MRR. Experiment 1 can validate cases, report coverage, seal a key and score submitted reviewer labels. | The tools do not run external research arms. Neither benchmark has a completed real-world result in this revision. |
| Deliver a paid evidence memo | An analyst can assemble a recommendation, evidence gaps, disqualifiers and a worked financing scenario from the above. | No customer-facing scanner, intake workflow, dashboard, automated brief generator or private tenant workspace appears in the tree. |

[Source code at the audited revision](https://github.com/rishab2114/Company-graphing/tree/a44667341a0c0cabb5a50c6fbfe3e6e32ada0c2b/stratos) · [Prototype README](https://github.com/rishab2114/Company-graphing/blob/a44667341a0c0cabb5a50c6fbfe3e6e32ada0c2b/README.md)

## What I verified by running it

- **67 tests passed.** The tool runs locally on Python 3.10+ by design, with no third-party runtime dependencies. I used Python 3.12 and installed pytest into a scratch directory for the audit.
- **Fabrica scenario.** 25 nodes, 31 hypothesis edges, 11 leads, one substitution threat and six spillover effects. The top three graph leads were grout and construction chemicals, industrial concrete joint sealing, and property maintenance and restoration. The similarity baseline had a different top three. This single demo provides no measure of ranking quality.
- **Evidence check.** The bundled Hong Kong CITF example returned `wrong_context` on `entity_role`. Attaching that bundle caused the certificate checker to report `failed`. This verifies the behavior on the supplied example. The live eligibility determination was outside this run.
- **Financing check.** Under the bundled assumptions, monthly debt payment was **$376.04**. The partner lost **$1,902.44 per year after debt service** at a 65% operator share, while the operator contributed **$5,190 per year**. The partner broke even at about **49.9% operator share**. These are calculated results from illustrative inputs. Both code paths agreed. Independent human recomputation remains pending.
- **Experiment 1.** All 24 case files validated. There are 20 main cases and 4 pilots across 6 sectors and 12 jurisdictions. The case data lists 8 collected source entries and zero marked verified. I ran a synthetic historical comparison, generated a synthetic Experiment 1 score report and sealed and verified a synthetic key. The repository has no real sealed-key hash or completed reviewer scores.

## Findings that affect reliance

| Priority | Finding | Consequence |
|---|---|---|
| High | The economics certificate accepts a self-reported reviewer role and match flag. It can return `passed` with no evidence atoms and negative partner cash flow. I reproduced all three together. | Checker status records arithmetic agreement and a declared review. Inspect source coverage and commercial viability separately. |
| High | The certificate requires unit and source fields but does not validate their meaning. Replacing the asset cost unit USD with EUR left the payment calculation and checker status unchanged. The bundled atom identifier also becomes `atom:None` in the hash map because the input uses `atom_id` while the certificate looks up `id`. | A valid-looking certificate can mix financial units or lose traceability. Multiple atoms without an `id` share the same hash-map key. |
| High | Experiment 1 treats a missing paired precision interval as acceptable. I reproduced `pass_a` and `go: true` on a synthetic input with eight recall pairs and zero precision pairs. The scoring CLI takes an optional key hash and compares the supplied hash field, without binding scored traps to the sealed key. | A generated “go” needs review of the actual paired sample and reconciliation against the sealed key before it supports a product decision. |
| High | The evidence gate and graph edge validation operate independently. Available tests exercise validation and supplied labels. Case source status and the public-data flag are metadata, with no automatic source authentication or repo-wide data-loss prevention. | Eligibility, source receipt, confidentiality and contradictory evidence still need active human handling. The graph may surface unverified eligibility as an enabler. |
| Medium | Historical node text can leak hindsight. Discovery is capped and spillovers collapse multiple paths. | A historical ranking uplift or precise spillover magnitude needs a stronger evaluation and dataset. |
| Medium | The repo source audit flags a CITF listing ID it could not locate, stale Singapore PIP references and a US wage-versus-loaded-cost mismatch. | Track policy by scheme, jurisdiction, role and effective date. Treat prior source-audit claims as leads to recheck before using them with buyers. |

[Certificate](https://github.com/rishab2114/Company-graphing/blob/a44667341a0c0cabb5a50c6fbfe3e6e32ada0c2b/stratos/certificate.py) · [Experiment scorer](https://github.com/rishab2114/Company-graphing/blob/a44667341a0c0cabb5a50c6fbfe3e6e32ada0c2b/stratos/exp1.py) · [Prior source audit](https://github.com/rishab2114/Company-graphing/blob/a44667341a0c0cabb5a50c6fbfe3e6e32ada0c2b/docs/audits/sources-and-markets-2026-12-05.md)

## Blueprint against the repository

| Blueprint layer | Today | Deferred scope |
|---|---|---|
| Data and quarantine | Manual source collection and receipt handling, example JSON bundles and a draft public-source registry. | Automated ingestion, law-change alerts, change tracking and quarantine. |
| Truth and verification | Graph edge rules, context gate, optional atom hashes and manual review. | Canonical evidence store, provenance graph, contradiction adjudication and automated enforcement of the five output labels. |
| Cross Engine and GRAPH | In-memory traversal and text-similarity baseline. Other repositories are referenced for lineage. | Hybrid BM25/dense retrieval, embeddings/vector store, graph database and outcome feedback. Cross Engine and GRAPH themselves were outside this repo audit. |
| Economics and audit | One deterministic asset-financing certificate with two calculation methods and human sign-off. | Multi-market recomputation, full cash-flow and scenario models, calibrated spillover economics, and auditable receipt-to-input binding. |
| Security and governance | Local operation and a public-fixture metadata guard on selected inputs. | Permissioned client data, tenant isolation, IAM, DLP, private model hosting and red-team evaluation. |
| Product delivery | Manual expansion evidence memo. | Product 1 public industry and spillover scanner. Product 2 company-specific expansion advisor using supplied ranges, later permissioned data. Scheduled monitoring and dashboards remain roadmap. |

[Architecture discussion](https://github.com/rishab2114/Company-graphing/blob/a44667341a0c0cabb5a50c6fbfe3e6e32ada0c2b/DISCUSSION.md) · [Scanner draft](https://github.com/rishab2114/Company-graphing/blob/a44667341a0c0cabb5a50c6fbfe3e6e32ada0c2b/docs/specs/product1-scanner-v0.1.md) · [Schema draft](https://github.com/rishab2114/Company-graphing/blob/a44667341a0c0cabb5a50c6fbfe3e6e32ada0c2b/docs/specs/stratos-schema-v0.2.md)

## One-page paid brief format

**Company and decision** · [Company, market, decision to fund and as-of date]

| Label | What goes on the brief |
|---|---|
| Verified fact | A narrow claim checked against the primary source, with source URL, date, exact excerpt or locator and a checksum where captured. |
| Calculated result | A number recomputed from listed ledger inputs. Include units, scope and checker status. Illustrative Fabrica example: operator share at partner break-even is about 49.9%. |
| Assumption | An input supplied for the scenario, with its basis. Illustrative Fabrica example: annual gross billings of $12,600. |
| Discovered hypothesis | A lead and the reason to investigate it. Illustrative example: joint sealing as a possible capability transfer. |
| Unverified information | A claim awaiting a source or clarification. Illustrative example: the reported CITF listing ID `PA26-121`, pending a current registry receipt. |

**Decision and next check** · [Fund, defer or investigate, with one deciding piece of evidence, owner and date]

The approved memo proposes 15 buyer conversations by December 18 and a $500 ask. The later Experiment 1 record replaces the old graph-only decision rule and calls for stopping software work after the pilot if nobody agrees to pay $500 by December 31. An agreement to pay and three completed payments are separate milestones. The user’s direction holds enterprise infrastructure until three buyers pay. I found no verified buyer payments or real experiment outcomes in the audited revision. [Demand memo](https://github.com/rishab2114/Company-graphing/blob/a44667341a0c0cabb5a50c6fbfe3e6e32ada0c2b/docs/memos/stratos-demand-discovery.md) · [Later experiment decisions](https://github.com/rishab2114/Company-graphing/blob/a44667341a0c0cabb5a50c6fbfe3e6e32ada0c2b/docs/plans/exp1-blinded-error-catching.md#final-gate-owner-decisions-5-dec-2026)

## Work and instruction log

1. User requested a complete audit of Company Graph on their GitHub and a plain-language inventory of what the product can do. User supplied a pre-revenue architecture split, three-buyer build gate, truth rule and five output labels, and asked to log the work and their instructions. I interpreted the trailing “in a m” as a local Markdown file.
2. I found the repository on the connected account. A direct HTTPS clone failed through the Cloud proxy. The GitHub connector gave access to both branch trees, draft PR metadata, both versions of the project discussion, release status and Actions run history.
3. I reconstructed the draft head from all 57 tracked files and checked each blob hash against the GitHub tree. I read the implementation, docs and tests and inventoried the data and fixtures. Connector requests for some repository settings and deployment metadata were unavailable.
4. I used the Cloud Runtime skill for workspace and package guidance. Pytest was absent from both available Python installations, and the first install attempt failed. An isolated installation from PyPI in the workspace succeeded. The suite first passed with an unrelated auto-loaded plugin warning, then passed cleanly with plugin autoload disabled.
5. I ran the prototype against bundled data, exercised benchmark and key commands with synthetic audit inputs, reproduced certificate and scoring gaps, and wrote this audit and the one-page brief format. Scope was the named repo and audit fixtures. Live policies, real buyer commitments, separate repositories and company financials were outside verification.
6. I kept the audit local. The GitHub repository and draft PR were left untouched.

## Follow-up log — data ingestion, laws, news and competitors

7. User asked what the system ingests, how it gets current country tax and compliance rules, how news is mapped to companies and competitors, and whether there is an underlying document or case-study corpus.
8. I rechecked the pinned source, seed graph and Experiment 1 source packs. The graph contains one company, one product, three capabilities, four problems, thirteen industries, one policy, one organisation and one scenario event. All 31 edges have **zero attached evidence records in total**. Five of 24 Experiment 1 case files contain eight URL entries marked collected. The entries are references, without bundled source documents or an automated fetch path. The committed Fabrica discussion is a worked example, and the historical benchmark includes templates rather than a populated collection of historical decisions.
9. Current input is local structured JSON supplied by a human or an external process. Country laws, tax, compliance, news, research and competitor mapping are not continuously collected or updated by Company-graphing. The public-source registry describes a future workflow. The CLI can filter records by supplied dates, validate submitted metadata and traverse prewritten links. No new source data, implementation or GitHub changes were made in this follow-up.

## Build log — minimal hybrid ingestion

10. User provided the eight-theme taxonomy and requested the zero-external-infrastructure SQLite/FTS5 prototype, Federal Register and OpenAlex adapters, URL/PDF cache, offline tests, an implementation prompt, support for laws across India and every state, and cross-department mapping based on company work. Enterprise database and vector infrastructure remain behind the demand gate.
11. I cloned the draft PR branch into `/workspace/Company-graphing` at `a446673`. I added the four core implementation files, CLI entry points, package data, gitignore, tests and a runbook with the theme mapping and paste-ready prompt. SHA-256 bodies are shared across URLs through an auxiliary blob table while each URL keeps its own receipt history. The evidence gate is called from the new CLI. Existing JSON graph commands are unchanged.
12. I added scope support for India and all 28 states and 8 union territories. The activity lookup combines Union and selected state or territory candidates while their evidence contexts stay separate. I manually linked the live Maharashtra construction demo to PARIVESH, CBIC GST, Maharashtra Pollution Control Board and the Maharashtra Urban Development Department. These are screening routes to investigate, with no project-specific applicability, tax rate or permit determination inferred.
13. I ran 77 offline tests, built a wheel and confirmed it included the schema. I exercised the Federal Register API live, downloaded and extracted a govinfo PDF with the optional system tool, fetched and indexed Indian government HTML, verified a TTL cache hit, and queried the four construction links. OpenAlex returned HTTP 429 live. The Maharashtra GST portal returned HTTP 503 and an MPCB PDF and MoEFCC fetch had DNS failures. I used public CBIC, PARIVESH and state department pages for the screening demo. No comprehensive legislation corpus or recurring crawl was built.
14. I kept the local checkout and its demo DBs in the workspace. No changes were sent to GitHub.

## Fix and push log

15. User requested certificate currency, atom-ID, evidence and viability fixes, stricter Experiment 1 precision and sealed-key checks, OpenAlex contact and retries, structured live-fetch failures, regression tests and a clean push to draft PR #1. User asked to pause further feature work pending buyer interviews.
16. I implemented and tested those fixes, including the local run-history schema upgrade and ignore rules for SQLite caches and sidecars. Sealed scoring now requires both the digest and the private manifest. OpenAlex retries 429 twice at most. Fetch regressions use mocked HTTP, timeout and DNS failures.
17. All 99 tests passed with plugin autoload disabled. I checked the staged file types and confirmed that database caches and the private key are excluded. I committed and pushed `22458122ac8c6c6d9fcc11f718d7e725fd907606`. GitHub confirmed the SHA on open draft PR #1 and the working tree was clean. Further feature work is paused.

## Four-case pilot log

18. User supplied four case claims, proposed traps and ten official URLs. User requested a local-only run at commit `2245812`, identical frozen packs for later comparison, a sealed key, structured evidence and a gate coverage report. I used `.git/info/exclude` so the pilot folder is ignored without changing tracked files.
19. All ten URLs were attempted with the real CLI. Eight produced usable text and the two EUR-Lex URLs returned empty bodies. I supplemented those with official Commission pages. A Service Desk 429 was logged and its source recovered on retry. I also used an official CBAM FAQ PDF, its page 39, 26 USC §48E and the legacy MRA page. The fetch manifest tracks all attempts and pack inclusions.
20. I reviewed 26 evidence atoms, checked and sealed the supplied key with source-based corrections, verified the digest, froze and checked four packs, and ran 11 metadata probes on analyst-structured claims. Nine raised a flag and two returned compatible. The asset-financing certificate was inapplicable. I recorded the simple financial checks separately. These are unblinded local diagnostics. The fresh LLM arm and independent reviewer labels remain pending.
21. I verified the SQLite database and its foreign keys, pack checksums, local ignore rules and clean Git status. Nothing was committed or pushed during the pilot.

## Fresh-chat baseline log

22. User requested four isolated GPT or Claude chats, a two-minute check and an unsafe-accept comparison against STRATOS. I ran the baseline in four empty signed-out ChatGPT conversations. Each accepted one case prompt with its matching frozen source blocks. The first CBAM draft picked up another case draft and yielded no usable response, so I discarded it and verified a fresh CBAM-only chat.
23. I observed all four finished within 43 seconds of their respective submissions. The baseline matched eight of nine STRATOS gate flags and all named thresholds and deposit/stacking checks. It missed Singapore's January 1 claim window but still rejected the funding claim. I found no costly unsafe accept that STRATOS caught. The EU response's extra Annex I countdown was one day short, outside the tested metadata checks. I wrote the comparison in the ignored pilot directory. Formal blind scoring and an input-without-packs comparison were not run.

## Controlled three-arm follow-up

24. User named `pilot4-live-2026` and asked for eight fresh chats, keeping the structured prompt fixed between live search and frozen-source modes. User asked to save raw replies before seeing the sealed key or scoring. I prepared and kept eight exact input files. I adapted only the common source-access instruction for the two modes.
25. I submitted four signed-out live-search chats and four frozen-source chats. Several pages became unresponsive during response capture, at least one live draft carried over text from another case, and the last frozen attempt displayed the signed-out message limit. No complete, valid response set was recovered and no scores were computed. The failed attempts are logged in the ignored run folder.

## Completed exact-rubric Arm 1 retry

26. User specified four exact live-web prompts, new signed-out chats and zero attachments, then asked to resume. I opened and submitted each case separately, cleared a carried draft before sending, checked Web search selection and verified that each resulting conversation contained exactly one matching user message. I saved all four responses and their rendered source URLs under the ignored `pilot4-live-2026/exact-rubric-retry` directory and verified the copies.
27. All four live chats found the named 2026 development and returned REJECT. Material gaps included an incorrect US energy-storage cost ratio, omission of the EU Article 27 trigger, and omission of Singapore's January 1 claim opening. The CBAM response covered the core tested claims. I logged a descriptive comparison without opening the sealed key or computing blind scores.

## Standalone product closeout

28. User supplied the 7 December 2026 Pilot 4 evaluation and decided to archive standalone STRATOS development, stop software/infrastructure work and end the planned paid reviewer benchmark. The five-label analyst checklist and financing checks remain available. Any follow-up on passage- and table-level verification belongs in the separate research tracks.
29. I recorded the closeout in the local `Company-graphing/DISCUSSION.md` and linked it from the top of that document. I used section 10 because section 9 already contains the dated additions. I distinguished the live chat's displayed work time (19–58 seconds) from observed completion (66–105 seconds) and kept the comparison descriptive. I did not change the GitHub repository or PR state or send the local pilot artifacts to GitHub.

## GitHub closeout publication

30. The owner asked to add the closeout and records to GitHub. The archive includes the audit and work log, pilot reports, verified live-search replies, structured results, source receipts and checksums. The private answer key and full source cache stay in the local workspace.
