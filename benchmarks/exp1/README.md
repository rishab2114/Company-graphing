# Experiment 1 dataset and harness

Blinded error-catching benchmark. Plan: `docs/plans/exp1-blinded-error-catching.md`.
Everything here is public (tier 1). A test fails if any JSON file in this folder lacks
`public_repo_allowed: true`.

## Layout
- `cases/*.json`: one question per file (`exp1-case/1`). File name = case id. No answers or traps.
- `examples/`: Fabrica certificate ledger and the CITF gate example.
- `key.template.json`: the shape of the error key. The real `key.json` is git-ignored.
- `key.sha256`: (later) the sealed key hash, committed before any arm runs.
- `scores/`: (later) reviewer labels in `exp1-scores/1` form.

## Growing the dataset
1. Copy a case file, change `id` (file name must match), `sector` (any lower-case slug),
   `template` (Q1–Q5), `jurisdictions` (ISO codes), `question`.
2. Add sources to `source_pack` with `status`: `to_collect`, `collected`, `verified` or
   `unreachable`. Collected/verified sources need `retrieved_on`.
3. Run `python -m stratos exp1 validate benchmarks/exp1/cases`.
4. Run `python -m stratos exp1 coverage benchmarks/exp1/cases --min-per-cell 2` and fill the
   listed sector × template gaps first, so the set grows evenly.
5. Owner's own examples (Fabrica) go in `set: pilot` with `primary_eligible: false`.

Seed (5 Dec 2026): 24 cases, 6 sectors, all 12 markets, 4 pilot + 20 main.
Most source packs are still empty: filling them is the next data task, and B, C and D
must use the same pack.

## Running the key and scoring
```
python -m stratos exp1 seal-key key.json > benchmarks/exp1/key.sha256   # key author, before runs
python -m stratos exp1 score scores.json --key-sha benchmarks/exp1/key.sha256 --key key.json \
    --cases benchmarks/exp1/cases --report report.md
python -m stratos exp1 verify-key key.json benchmarks/exp1/key.sha256   # after scoring
python -m stratos exp1 certify benchmarks/exp1/examples/fabrica_ledger.json \
    --atoms benchmarks/exp1/examples/citf_atoms.json
```

Sealed scoring requires the private key file to verify its exact bytes and bind every
scored case, trap ID, trap classification and card label to that manifest. Keep
the manifest out of Git. Reviewers can submit their labels while blinded, then
the key holder runs the scorer locally. Keep post-seal adjudicated discoveries
in a separate exploratory analysis. The go decision requires at least six paired
precision scores as well as the recall and unsafe-accept gates.
