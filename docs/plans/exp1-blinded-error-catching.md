# Plan: Experiment 1, blinded error-catching review

<!-- Supersedes docs/plans/benchmark-20-case.md (historical ranking benchmark).
     That plan's CEO review found the clean LLM comparison infeasible by 2027-01-31
     (decisions after the model's cutoff with known 3-year outcomes barely exist: UC1).
     The owner chose on 2026-12-05 to replace it with this experiment. -->

## Implementation plan

### Goal
Answer the go/no-go question in DISCUSSION.md §8.3 with data:

> On real expansion questions, do STRATOS cards (qualified evidence atoms + one
> certified unit-economics check) **catch more eligibility, context and financial
> errors** than the alternatives on the same budget, **or** give comparable
> decision quality with clearly **less analyst verification time**?

If neither holds, STRATOS stays internal research/consulting tooling and the
"qualified evidence" claim is dropped from the pitch.

This runs alongside, and never before, the demand test in the approved memo
(15 conversations by 2026-12-18). Deadline for the result: **2027-01-31**.

### Why this design (and not the old ranking benchmark)
- It needs no historical outcomes, so model knowledge cutoffs do not spoil it.
- It tests the claimed value directly: the Fabrica case's useful findings were
  context errors (DISCUSSION §8.2 item 2), not discoveries.
- It includes the strongest cheap rival: **the same LLM given a structured-evidence
  prompt**. If that matches STRATOS, the value is the method (copyable), not the
  software.

### Arms (4), same question, same budget
| Arm | What it is |
|---|---|
| A. Deep Research | Claude and GPT research modes, fixed prompt, web on. |
| B. Structured prompt | Same models, prompt that demands per-claim jurisdiction, entity role, segment, unit/basis, period, ownership model, source, plus a payback calculation with stated assumptions. |
| C. Hybrid retrieval | Retrieval over a fixed public source set + LLM answer (no graph, no gate). |
| D. STRATOS | Evidence atoms with context keys, the verification gate, one certified unit-economics check, rendered as a card. |

Budget per arm per case: at most 60 analyst minutes and USD 10 model spend.
Every output is rewritten into one **neutral card format** (claims list,
numbers with units, recommendation) by a script or a person who does not score,
so reviewers cannot tell arms apart by style.

### Cases
- **12 expansion questions**, each a (company or company type) × (market or
  segment) × (jurisdiction) triple in industrial/construction robotics.
- Public sources only (tier_1_public). Customers named by role or initials
  (DISCUSSION §0). Fabrica is allowed as one case, not more.
- Mix: at least 4 cases with a grant/tax/eligibility angle, at least 4 with a
  unit-economics angle (ownership model, utilisation, price per unit).

### Error key (ground truth)
- Before any arm runs, a **key author** who does not operate arm D writes, per
  case, the errors a careful analyst must catch ("traps"): wrong entity role,
  wrong segment, wrong unit/basis, stale period, ownership-model cash-flow sign,
  ineligible grant, and similar. Target 3–5 per case.
- The key is committed as a SHA-256 hash only (`benchmarks/exp1/key.sha256`);
  the plain key is committed after scoring.
- After scoring, reviewers may propose **new** errors that some arm found and the
  key missed. A blinded adjudicator accepts or rejects each; accepted ones are
  scored for all arms, and reported separately from the pre-written key.
- If one person must be both key author and arm-D operator, the report says so as
  the main limitation, and results count as "pilot", not as the go/no-go.

### Reviewers and scoring
- 2 reviewers, blinded to arm. Each card: for every key error, `caught`
  (flagged and correctly explained), `missed`, or `asserted` (the card states the
  wrong thing as true). Also count **unsupported claims** and record
  **verification minutes** (time to check the card's numbers and sources).
- Inter-reviewer agreement (Cohen's kappa) is reported; disagreements are settled
  by the adjudicator.

### Primary and secondary measures (preregistered)
- Primary: **key-error recall** per case = caught / key errors. Paired by case,
  arm D vs arm B (the strongest rival). Bootstrap 90% CI on the mean paired
  difference, 10,000 resamples, seed 0; sign test with ties dropped.
- Secondary: recall vs A and C; `asserted` rate; unsupported claims; verification
  minutes; model cost.
- Decision rule:
  - **Pass (a):** D − B recall CI excludes 0 in D's favour.
  - **Pass (b):** D is non-inferior on recall (CI lower bound above −0.10) **and**
    median verification time is at least 30% lower than B.
  - Otherwise **fail** → internal tooling only. With n = 12 the most likely result
    is "inconclusive"; that counts as fail for the go/no-go, and is reported as such.

### Build scope (minimal, only what the experiment needs)
1. `benchmarks/exp1/PREREGISTRATION.md`: everything above, committed before the key
   hash and before any arm runs.
2. `stratos/evidence.py`: `EvidenceAtom` with context keys (spec
   `docs/specs/stratos-schema-v0.2.md` §3), `check_context(atom, question) ->
   match | wrong_context | unverified`, with the per-key results.
3. `stratos/certificate.py`: one unit-economics calculation (annual cash flow and
   payback for a robot fleet under an ownership model and revenue split), an
   assumptions ledger, input hashes, and an independent re-computation written
   separately (different code path) that must agree within 1 cent.
4. `stratos/card.py` + CLI `python -m stratos card <case.json>`: renders the neutral
   card (Markdown) from atoms, gate results and the certificate.
5. `stratos/exp1.py` + CLI `python -m stratos exp1 score <scores.json>`: recall per
   arm, paired comparison, kappa, timing, written to `--report out.md`.
6. Data: `benchmarks/exp1/cases/*.json`, `benchmarks/exp1/prompts/{deep_research,structured}.md`,
   `benchmarks/exp1/sources/` (URLs + retrieval dates, no copied paywalled text).
7. Result appended to DISCUSSION.md §9 (dated additions) whatever it shows.

### Out of scope
Graph ranking, spillover, ingestion pipelines, the full 8-type ontology, tiers 2–3,
any UI, SaaS. The existing graph code is untouched except for imports.

### Files touched (estimate)
New: `stratos/evidence.py`, `stratos/certificate.py`, `stratos/card.py`,
`stratos/exp1.py`, `benchmarks/exp1/**`, `tests/test_exp1.py`.
Changed: `stratos/cli.py`, `DISCUSSION.md`.

### Tests
- Gate: CITF example gives `wrong_context` on `entity_role`; an atom with a
  missing key gives `unverified`; all-match gives `match`.
- Certificate: the Fabrica partner-fleet example reproduces the sign of the
  reported −$1,902/yr result from its stated ledger; both calculation paths agree;
  changing one assumption changes `input_hashes`.
- Public-repo guard: a case file with `public_repo_allowed: false` fails to load.
- Scoring: known toy scores give the expected recall, paired difference, kappa,
  and "inconclusive" at n < 6.
- Existing 25 tests stay green.

### Timeline
- By 2026-12-12: preregistration, key hash, prompts, 12 case questions.
- By 2026-12-31: code items 2–5 with tests; all arms run.
- By 2027-01-20: blinded scoring and adjudication.
- By 2027-01-31: report and DISCUSSION.md entry.
If fewer than 8 cases are scored by 2027-01-20, report the true n as a pilot.

### Update 2026-12-05 (owner request: sector-agnostic, multi-sector)
- Cases span 6 sectors and 12 markets; template Q5 (certified unit economics) added to Q1–Q4.
- Built ahead of the hand-run pilot at the owner's request: `stats`, `evidence` (gate + guard), `certificate`, `exp1` scoring and CLI. The E2 pilot gate still controls any further product code (card renderer, graph changes).
- Seed: 24 cases (4 pilot including 2 Fabrica-derived, 20 main). The plan's 12-case main set is now up to 20, which helps power; the person-hours estimate rises with it.

## Review record

### CEO phase (2026-12-05, native reviewer; Codex unavailable)
Verdict: approve with changes. Premises: right question (P1); keeps the letter of
the memo gate but strains its spirit (P2); build not minimal (P3); replaces the
memo's 2027-01-31 graph-ranker kill rule, which the owner must record (P4).

Cherry-picks: E1 buyer preference check (S), **accepted**. E2 hand-run pilot before code (S), **accepted**.
E3 blinding check (S), **accepted**. E4 second D operator (M), deferred. E5 20 cases (M–L), deferred.

<!-- autoplan-accepted:ceo -->
These amendments supersede the Implementation plan wording where they conflict:
- **Time box and gate (F1, F9):** the preregistration states a person-hours estimate
  (rough: 100+ h for the full run). No arm runs until 10 of the 15 memo conversations
  are logged. If no one agrees to pay $500 by 2026-12-31, stop at the 4-case pilot
  and write no more code.
- **Pilot first (E2):** run arm D by hand on 4 pilot cases (spreadsheet ledger; the
  only code is the certificate checker and the scoring). Write `evidence.py`,
  `card.py` and the `card` CLI only if pilot D recall beats B by at least 0.15.
  Pilot cases are not reused in the main 12.
- **Over-flagging (F2):** every card is also scored for **false flags** (a flag on a
  claim that was right). Primary measure = key-error recall, with the condition
  that D's precision is not lower than B's (paired CI lower bound above −0.10).
- **Key circularity (F3):** at least 1 trap per case lies outside the ontology's
  context keys (market size, competitor, licence, arithmetic). Recall is reported
  separately for in-ontology and out-of-ontology traps.
- **Builder bias (F4):** Fabrica is excluded from the primary analysis (may be a
  pilot case). The preregistration names the roles: key author, 2 reviewers,
  adjudicator, card normaliser, D operator (by role or initials in this repo).
- **Blinding (F5, E3):** the normaliser rewrites gate words into plain prose and
  gives every arm a ledger slot. Reviewers guess the arm for each card; guess
  accuracy above 50% is reported as a blinding failure.
- **Fair budget (F6):** every arm gets the same 60 analyst minutes, including
  editing B's and A's output. B, C and D use the same fixed source pack; A browses,
  and its run date is recorded.
- **Power (F7):** the preregistration states that only about +0.15 recall can pass
  at n = 12 (the sign test needs 10 of 12 wins). A t-interval is reported next to
  the bootstrap as a check.
- **Buyer measure (E1, F8):** 3–5 people from the demand conversations each
  blind-compare a D card and a B card for the same case: "Which would you pay $500
  for, and why?" Reported next to the go/no-go, not part of it.
<!-- /autoplan-accepted:ceo -->

### Eng phase (2026-12-05, native reviewer; Codex unavailable)
Verdict: approve with changes. Corrects one plan assumption: `stratos/benchmark.py`
has **no** bootstrap, sign test or kappa (checked); only its `None`-not-0 metric
convention, `as_dict` rounding and loader style are reused.

```
case.json --guard(fail-closed)--+
sources/*.json (schema.Evidence) -> atoms -> gate [by hand in pilot]
ledger.json -canon-sha256-> path 1 (Decimal, annuity formula) --+
                         +-> path 2 (float, month-by-month loop) +- |diff|<=0.01 -> certificate.json
                         +-> key author's spreadsheet (blind) ---+   (checker_status)
atoms+gate+cert -> D card (by hand) --+
A/B/C outputs ------------------------+-> normaliser -> neutral cards -> 2 blind reviewers -> scores.json
key.json -sha256-> key.sha256 (committed first; re-checked at scoring) ---------------------+
scores.json -> exp1 score: validate -> final labels -> per-case recall/precision
             -> paired D-B -> bootstrap + t + sign, kappa, blinding -> report.md
```

<!-- autoplan-accepted:eng -->
- **New `stratos/stats.py`** (pure functions, stdlib only): bootstrap with
  `random.Random(0)` and `int(rng.random()*n)` draws, percentile method fixed, Python
  version recorded; sign test via `math.comb`, ties dropped, n_eff stated; Cohen's
  kappa (`None` plus raw agreement when expected agreement is 1); two-sided 90%
  t-interval from a hardcoded table for df 1–30.
- **Checker independence:** path 1 = `Decimal` annuity formula; path 2 = float
  month-by-month loan loop; agreement `abs(a-b) <= 0.01`. `checker_status=passed`
  only after the key author (not the D operator) recomputes from the ledger in a
  spreadsheet without seeing code output. Record `checker: {method, by_role}`.
  Golden tests against DISCUSSION §5: −$1,902/yr partner cash, 27.7-month payback,
  $0.385/m² fee.
- **Rounding:** the ledger states compounding (monthly, rate/12) and the rounding
  stage. Canonical policy: full precision inside, `ROUND_HALF_EVEN` to cents only
  at output; the doc's −1,902 (rounded payment) is a golden check within $1.
- **Hashing:** `key.sha256` is the hash of the exact key file bytes; the key file
  includes a random `salt`. `input_hashes` use
  `json.dumps(sort_keys=True, separators=(",",":"), ensure_ascii=False)`. Money is
  stored as strings; JSON floats and NaN in ledgers are rejected.
- **Payback:** annual cash flow <= 0 gives `payback=None, reason="never"`.
- **Public-repo guard** in a shared loader now (not deferred with `evidence.py`):
  fails closed when the field is missing, requires `public_repo_allowed is True`,
  checks nested records, rejects `tier_3_enterprise_permissioned`. A pytest scans
  every file under `benchmarks/exp1/**`.
- **Blinding test:** binomial test of reviewer arm guesses against chance 0.25
  (4 arms), plus the rate D is identified. Replaces "above 50%".
- **Edge cases:** n < 6 → `inconclusive`, no CI; a case with 0 key errors → recall
  `None`, excluded with reason logged; a missing `final` label raises; kappa uses
  only items both reviewers scored; median minutes excludes nulls and reports the
  count.
- **scores.json** schema `exp1-scores/1` as proposed in review (roles by initials,
  per-card arm, minutes, cost as string, arm guesses, per-trap labels R1/R2/final,
  false flags, unsupported claims; traps tagged `key|adjudicated` and `in_ontology`).
- **Defaults taken (owner may override):** precision is `None` when a card flags
  nothing; the primary measure is the mean of per-case recall, with pooled recall
  as secondary; the bootstrap CI governs, and the sign test is reported only; the
  spreadsheet recompute is required for `passed`.
- **CLI:** nested `exp1` subparser with `score`, `certify` and `verify-key`, reusing
  the existing ValueError→SystemExit handling.
- **Layout:** `stratos/{certificate,stats,exp1}.py`, `tests/test_exp1.py`;
  `benchmarks/exp1/{PREREGISTRATION.md,key.sha256,pilot/,cases/,ledgers/,scores/,prompts/,sources/}`.
- **Tests:**
  - Certificate golden values and rounding policy; path 1 and path 2 agree;
    `never` payback; float input rejected; key-order-invariant hash.
  - Guard cases plus the repo scan.
  - Stats: seed reproducibility; all ties; n = 5; 10/12 sign test gives p ≈ 0.039;
    one-category kappa; t-table lookup.
  - Scoring exclusions and splits.
  - CLI subcommands.
  - The 25 existing tests stay green.
<!-- /autoplan-accepted:eng -->

### Second-family review (Gemini, 5 Dec 2026; reported by the owner)
Run by the owner outside this session and pasted in. Not run through gstack's outside-voice
runner, so this session cannot verify it; it is logged as the owner reported it.
- Agrees with the CEO and Eng amendments: structured-prompt baseline, false-alarm scoring,
  at least 1 out-of-schema error per case, Fabrica excluded from the main score, salted key
  hash, independent human spreadsheet recompute, and the labelling of cross-repo numbers.
  Those numbers are GRAPH-main +0.212 and Biomed-main 7/15 vs 6/15. They are labelled "from
  local snapshots inspected 5 Dec 2026; not re-executed in Company-graphing".
- **Amendment A (accepted):** the 4-case pilot gate is no longer "+0.15 recall", which is too
  noisy at about 12–16 errors. It becomes a mechanism sanity gate:
  - (a) no unsafe accepts (`asserted`) by STRATOS on key traps;
  - (b) false flags per card no worse than the structured-prompt arm;
  - (c) at least 1 key error caught by STRATOS that the structured-prompt arm missed.

  The +0.15 recall threshold stays for the full run. Implemented as `pilot_gate` in
  `stratos/exp1.py`, with tests.
- **Amendment B (accepted):** the pilot uses the deterministic context-key gate and the
  unit-economics checker (`stratos/evidence.py`, `stratos/certificate.py`), not purely manual
  review, so it tests automated checking rather than operator skill. Both are already built.

<!-- autoplan-accepted:final-gate -->
### Final gate: owner decisions (5 Dec 2026)
1. **Graph kill rule replaced.** Graph discovery is dropped as the default differentiator.
   Experiment 1 is the formal go/no-go.
2. **Roles.**
   - Pilot: the owner writes the salted error key; unpaid peers do sanity checks. Because the
     key author is also the STRATOS operator, pilot results are labelled "operator-authored
     key" and only feed the pilot gate.
   - Full run: 2 paid independent analysts and 1 referee are recruited, but only if both the
     pilot gate and the demand gate pass.
3. **Hard stop.** If nobody agrees to pay $500 by 2026-12-31, software stops after the pilot.
   With zero $500 commitments from 10–15 interviews, STRATOS is archived as
   research/consulting tooling.
4. **"Inconclusive" = fail** for standalone SaaS. It is acceptable only for internal
   consulting/research use.
5. **Primary metric.**
   - Catching high-cost errors comes first, with zero unsafe accepts.
   - Verification time is secondary.
   - In code (`stratos/exp1.py`), `go` is true only when the result is `pass_a` **and**
     STRATOS has 0 unsafe accepts on primary cases. `pass_b` (time only) is reported but is
     not a go.

Scope held: `docs/specs/stratos-schema-v0.2.md` (renamed from `ontology-v0.1.md`) stays a
paper spec beyond the gate and certificate. No ontology store, company-profile validator,
scanner-card code or graph work until the 2026-12-31 demand gate passes.
<!-- /autoplan-accepted:final-gate -->
