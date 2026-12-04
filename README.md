# STRATOS: Strategic Opportunity & Expansion Intelligence (prototype)

An evidence-carrying commercial knowledge graph that discovers cross-industry
opportunities and threats for a company, traces trickle-down effects of
external events, and benchmarks itself against simple baselines and LLM
research tools.

**Status:** early prototype. The only dataset is the Fabrica AI seed graph.
Every edge in it is an unverified hypothesis from our internal discussion.
No result produced here is evidence that the approach works. That is what
the benchmark is for. See [`docs/PROPOSAL.md`](docs/PROPOSAL.md) for the
product direction and review notes.

## Quick start

```bash
python -m stratos validate  data/fabrica_seed.json
python -m stratos discover  data/fabrica_seed.json fabrica
python -m stratos threats   data/fabrica_seed.json fabrica
python -m stratos spillover data/fabrica_seed.json evt_automation_subsidy --company fabrica
python -m stratos benchmark <graph.json> <cases.json> --external <llm_ranking.json>
python -m pytest
```

No third-party dependencies. Python 3.10+.

## Rules the code enforces

* An edge marked `source_backed` or `verified` must cite evidence.
* Eligibility for a programme (`eligible_for`) can only be `verified` by a
  company-specific eligibility determination. A policy announcement is not
  enough.
* `graph.as_of(date)` removes edges and evidence that were not public on that
  date. Historical tests run on that cut.
* Paths that rest on hypotheses are always ranked below evidence-backed
  paths, and each opportunity lists its unverified links (`evidence_gaps`).
* External LLM rankings declare a knowledge cutoff. Cases decided on or
  before it are reported as contaminated and left out of their score.

## How scoring works (and its limits)

* Edge confidence comes from its verification status (hypothesis 0.3,
  source-backed 0.7 rising slightly with extra sources up to 0.85,
  verified 1.0).
* Path confidence is the product of its edge confidences. Several paths to
  one target are combined with a noisy-OR.
* Known bias: noisy-OR rewards densely connected nodes. A heavily annotated
  part of the graph can outrank a better-supported but sparse one. The
  benchmark should tell us whether this matters.
* Spillover transmissions are placeholder defaults until they are calibrated,
  for example from input-output tables at sector level.

Scores rank hypotheses. They are **not** probabilities of commercial success.

## Layout

```
stratos/      schema, graph, discovery, spillover, baselines, benchmark, cli
data/         fabrica_seed.json (all-hypothesis seed graph)
benchmarks/   templates for historical cases and external rankings
docs/         PROPOSAL.md
tests/        pytest suite (synthetic fixtures only)
```
