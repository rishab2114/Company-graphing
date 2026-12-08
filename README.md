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
* `graph.as_of(date)` removes edges, nodes and evidence that were not known on
  that date. Each edge and node carries `asserted_on` (when it was first
  claimed). Undated hypotheses can't be placed in time, so they are left out
  of every cut. A "verified" edge stays verified only if its verification
  (`verified_on`) and all its evidence predate the cut. Every CLI command
  works on a cut (default: today, so expired links drop out).
* Duplicate edges are rejected: merge their evidence into one edge.
* Paths with fewer hypothesis edges always rank first, and each opportunity
  lists its unverified links (`evidence_gaps`).
* Threats follow direction: only "X substitutes <what the company sells>" is
  a threat. The company's own product substituting something is not.
* External LLM rankings declare a knowledge cutoff. Cases decided on or
  before it are reported as contaminated and left out of their score. Their
  rankings are cleaned (duplicates and non-candidates dropped and counted),
  and the internal rankers are re-scored on the same clean cases, so the
  comparison is paired. Empty scores are `null`, not zero.

## How scoring works (and its limits)

* Edge confidence comes from its verification status (hypothesis 0.3,
  source-backed 0.7 rising slightly with extra sources up to 0.85,
  verified 1.0).
* Path confidence is the product of its edge confidences. Paths to one
  target are combined with a noisy-OR over edge-disjoint paths only, so
  routes that share a link are not counted twice.
* These weights are ordinal placeholders. DISCUSSION.md asks us to avoid
  arbitrary probabilities: replace or calibrate them before quoting a score.
* Path search is exhaustive (capped at depth 6 and 200,000 paths). It will
  not scale to a global graph; a best-first top-k search is needed first.
* Spillover transmissions are placeholder defaults until they are calibrated,
  for example from input-output tables at sector level. Spillover keeps only
  the strongest path per node, so opposing effects can be hidden.

## Known limitations (open)

* Node descriptions are not versioned: the text-similarity baseline sees
  today's descriptions in historical tests.
* Evidence has no "refutes" stance, and dates don't separate announcement,
  enactment and effective date (both required by DISCUSSION.md).
* Upstream/downstream labels don't yet tell a customer's other suppliers
  (peers) apart from the company's own suppliers.
* Web-browsing LLM baselines know facts up to their run date: set their
  `knowledge_cutoff` to that date.

Scores rank hypotheses. They are **not** probabilities of commercial success.

## Layout

```
stratos/      schema, graph, discovery, spillover, baselines, benchmark, cli
data/         fabrica_seed.json (all-hypothesis seed graph)
benchmarks/   templates for historical cases and external rankings
docs/         PROPOSAL.md
tests/        pytest suite (synthetic fixtures only)
```

## Local hybrid ingestion

Run `python -m stratos ingest --help` for the SQLite prototype. It supports
on-demand Federal Register, OpenAlex and public URL imports, SHA-256 receipts,
BM25 search and source-linked activity and authority checks. See the
[setup, theme taxonomy and India workflow](docs/specs/minimal-hybrid-ingestion.md).
