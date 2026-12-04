# STRATOS: Strategic Opportunity & Expansion Intelligence

Status: **design proposal plus an early prototype**. Nothing here is a
validated result. The master record of the discussion is
[`DISCUSSION.md`](../DISCUSSION.md). This file summarises the direction that
the prototype implements, with review notes that add to that record.

## 1. The question STRATOS answers

> Given what a company currently does, what new opportunities could it
> exploit, where should it expand, whom should it partner with, how should it
> finance expansion, and when should it act?

STRATOS should find commercial opportunities that ordinary research misses.
It is not meant to summarise public information. Fabrica AI (an autonomous
grouting robot) is the first case study.

## 2. Positioning, decided after the GPT/Claude comparison

GPT and Claude can already do most of a "research + dashboard" product: market
research, tax and regulatory lookups, expansion ideas, dashboards and
financial models. On its own, that is not a defensible business. The
differentiation, if there is one, has to come from:

1. **A persistent, evidence-backed economic relationship graph** of
   industries, companies, policies, technologies and resources. Every edge
   carries its source, jurisdiction, dates, conditions and verification
   status.
2. **Quantitative opportunity discovery**: reuse of existing capabilities,
   incremental capital, addressable demand, payback and opportunity cost,
   computed from structured data and not invented by an LLM.
3. **Finding opportunities before they become obvious**, through second- and
   third-order spillovers.
4. **Learning from outcomes**: linking recommendations to what actually
   happened. That feedback dataset is the most likely long-term moat.

**Decision rule:** if the graph engine cannot consistently beat ordinary LLM
research at similar cost, we keep the engines as research tools and do not
build the standalone product.

## 3. Build order

| Product | Internal data needed | Priority |
|---|---|---|
| Global industry relationship graph | None | First |
| Substitute / complement explorer | Low | First |
| Policy and economic spillover engine | None | First |
| Company-specific opportunity discovery | Moderate | Second |
| Internal financial strategy optimisation | High | Third |

There are three levels of company intelligence: public, company-assisted (with
approximate ranges) and deep enterprise. The MVP must not require confidential
company data.

## 4. Industrial ecosystem relationships

| Relationship | What it finds | Fabrica example |
|---|---|---|
| Substitute | Alternatives and threats | Grout-free flooring (threat) |
| Complement | Bundling and cross-selling | Grout and construction chemicals |
| Upstream | Suppliers and components | Robotics components |
| Downstream | Customers and aftermarket | Property maintenance and restoration |
| Adjacent | Transferable technology | Industrial concrete joint sealing |
| Induced | Demand created by adoption | Operator training, equipment financing |
| Indirect | Second/third-order effects | Construction QA and insurance data |
| Underused asset | Monetise what exists | Fabricator design and simulation software |

All of these are hypotheses until evidence is attached.

## 5. Benchmark plan

Methods compared on the same company profiles, information cutoffs and
budgets:

* A: GPT Deep Research
* B: Claude Research
* C: an LLM with structured economic data
* D: Cross Engine with the same data
* E: Cross Engine, GRAPH and economic modelling
* plus **plain concept similarity**. The Cross Engine reverse-tracing
  experiment found that similarity beat graph-path scoring, so it is the
  baseline to beat.

Use successful **and failed** expansions as ground truth, to avoid
survivorship bias.

Proposed targets (development goals, not results): 95% verified factual
accuracy, 80% of recommendations judged actionable, 30% lower research cost
and 20% more useful opportunities than the best baseline.

## 6. Review notes: where the proposal needs correcting

1. **The historical test cannot be used for LLM baselines as described.**
   GPT and Claude were trained on text that reports which expansions worked.
   Asking them to "predict" a 2019 market entry measures memory, not
   foresight. A clean comparison needs decisions made after each model's
   training cutoff, or prospective tests (record predictions now, score them
   later). Point-in-time evidence (DISCUSSION.md) handles leakage through the
   *data*. It does not handle leakage through the *model's memory*.
   `stratos/benchmark.py` enforces this: any case decided on or
   before an external ranker's declared cutoff is reported as contaminated
   and left out of its score.
2. **20 companies cannot show a 20% improvement.** With n = 20, the 95%
   confidence interval on a proportion near 0.5 is about ±0.22, which is
   wider than the effect we want to detect. Use a paired design (every method
   ranks the same candidates), report intervals, and plan for many more cases
   (on the order of 100+ decisions) before claiming superiority.
3. **Input-output tables are too coarse for the claims we want.** OECD and
   national IO tables have tens to a few hundred sectors. They cannot tell
   "prefabricated bathrooms" from "tiling contracting". They can provide
   sector-level priors for spillover strength (`Edge.transmission`), not
   product-level opportunities.
4. **Cross-price elasticities are rarely available for niche B2B markets.**
   For something like robotic grouting there is usually no price and quantity
   series to estimate them from. Substitute and complement edges will mostly
   be evidence-backed qualitative links, and should be labelled as such.
5. **Competitor figures must be sourced before they are quoted.** The figure
   in our discussion ("AlphaSense raised $350M at a $7.5B valuation in June
   2026") was not verified here. Check it against a primary source before it
   goes into any customer-facing material.
6. **Pricing and timelines are hypotheses.** The subscription simulator
   excludes acquisition cost, payroll, data licences and model inference
   cost. The 6-month roadmap assumes engineering resources we have not
   committed.

## 7. What the prototype implements (this repo)

* `stratos/schema.py`: nodes, typed relations and evidence. It enforces:
  no "verified" edge without evidence, and eligibility for a programme can
  only be verified by a company-specific eligibility determination.
* `stratos/graph.py`: the graph and time slicing (`as_of`), so historical
  tests see no information from after the decision date.
* `stratos/discovery.py`: multi-hop opportunity discovery labelled by
  relationship type, plus enablers, evidence gaps and threats.
* `stratos/spillover.py`: trickle-down propagation from an event (signed,
  by order).
* `stratos/baselines.py`: the plain-similarity baseline.
* `stratos/benchmark.py`: the historical harness (precision@k,
  failure@k, hit@k, MRR) with contamination handling for LLM rankings.
* `data/fabrica_seed.json`: the Fabrica case as an all-hypothesis seed graph.

Not implemented yet: data connectors (World Bank, ILOSTAT, OECD, WTO, EDGAR,
OpenAlex, patents, procurement), the business decision engine (unit
economics, financing, make/buy/partner), and outcome feedback.
