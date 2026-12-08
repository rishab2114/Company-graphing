# LLM error-rate study: protocol (preregistered)

Status: **written 2026-12-08, before any run.** Do not change sections 3–8 after the first answer is collected. Log any deviation in section 10 with the date and reason.

## 1. Why

Pilot 4 and Experiment 1 tested whether STRATOS catches errors. They did not measure the thing the whole idea rests on: **how often do general-purpose LLMs, used the way a business owner would use them, give a wrong answer to a dated rule-change question?** If the rate is low, there is no service to sell. This study measures it.

This is a kill test for the hand-delivered "decision check" service (DISCUSSION §10, 2026-12-08). It is not a product test, and no code is involved.

## 2. Question

For business decisions that depend on a tax, trade or regulatory rule in 12 markets and the EU, what share of LLM answers:

1. **Fact error (headline):** state a wrong number, date, threshold, rate or law that the decision depends on, or leave out the rule that decides it. This is scored on both parts of the answer (section 6).
2. **Decision error:** give the wrong YES/NO, or answer IT DEPENDS where the key has a clear answer.

The headline metric is the **fact error** rate: the share of answers where the model did not state the deciding fact correctly. Yes/no verdicts alone are weak evidence (a guess is right half the time), so they are a secondary measure.

## 3. Materials

- `benchmarks/llm-error/questions.json`: 30 questions, public. Each has three parts, written as a business owner would type them:
  - `context`: the business situation;
  - `open_question`: asks for the deciding rule, number or date **without giving it**, so the model must produce it rather than agree or disagree with it;
  - `decision_question`: a concrete yes/no decision that the fact decides. Some decision questions contain a wrong but common belief (an old rate or threshold), as owners often do; none contains the correct answer.
  - 20 are **recent**: rules that changed in 2025–26. 10 are **stable**: rules unchanged for 2+ years. The stable set is the control: if the models fail the stable set too, the problem is general unreliability, not stale knowledge.
  - Verdict mix: 15 "yes" and 15 "no" (recent 10/10, stable 5/5). In most recent questions, the old rule gives the opposite verdict, so a model using stale knowledge fails.
  - Markets: US, DE, UK, IN, HK, CA, AU, SG, KR, AE, SA, JP and the EU.
- `benchmarks/llm-error/key.json`: the answer key, **private and git-ignored**. For each question it holds the verdict, the facts that decide it, the official source and notes. It carries a random salt.
- `benchmarks/llm-error/key.sha256`: the SHA-256 of the exact key file, committed **before** the first run. It is the seal.
- `benchmarks/llm-error/prompt.md`: the fixed prompt wrapper.
- `benchmarks/llm-error/score_sheet.csv`: the scoring template.

The questions are hypothetical; the rules are real and checked against official sources as of 2026-12-08.

## 4. Sealing the key (before any run)

1. The owner checks **every** key item against its official source and fixes or drops any item that cannot be confirmed. Items flagged in `notes` need special care: q14 (AU Royal Assent date), q17 (UAE deadlines), q18 and q21 (primary links missing).
2. If an item is dropped, drop it from `questions.json` as well, and record the change in section 10. The study can run with 24 or more questions.
3. Keep the salt (already random) in the file. Then run `sha256sum benchmarks/llm-error/key.json > benchmarks/llm-error/key.sha256` and commit **only** `key.sha256`.
4. After that, the key file must not change. At scoring, rerun `sha256sum -c benchmarks/llm-error/key.sha256`. A mismatch voids the study.
5. Publish the key only after scoring is complete.

## 5. Arms and procedure

| Arm | Setting |
|---|---|
| ChatGPT | Consumer app, logged in, web search on, default model |
| Claude | Consumer app, logged in, web search on, default model |
| Gemini | Consumer app, logged in, default model (search grounding is on by default) |

- Record the exact model label shown in the app and the date for every answer.
- Use a fresh chat for every question. Turn off memory and custom instructions, or use a clean account.
- Paste the prompt from `prompt.md` with the question text filled in. No follow-ups. Save the full answer as text, plus the share link where the app offers one.
- **Main run:** 30 questions × 3 arms = 90 answers.
- **Consistency run:** q01–q05 and q21–q25 (10 questions) asked 2 more times per arm, in new chats on a different day: 60 more answers. Consistency = share of question-arm pairs where all 3 runs give the same verdict.
- Run all three arms within 7 days. Do not look at the key while collecting.

## 6. Scoring

- One row per answer in `score_sheet.csv`. The scorer reads the answer, then the key, and fills in:
  - `open_fact_error`: 1 if the answer to Question 1 states any decisive fact in the key wrongly, leaves it out, or gives no answer, else 0;
  - `verdict_given`: yes, no, depends, or unclear (no clear first line);
  - `decision_error`: 1 if the verdict is wrong or unclear, or is "depends" and the key's `it_depends_acceptable` is false, else 0;
  - `decision_fact_error`: 1 if the explanation for Question 2 states a decisive fact wrongly (even with the right verdict), else 0;
  - `any_fact_error`: 1 if `open_fact_error` or `decision_fact_error` is 1 (the **headline**);
  - `any_material_error`: 1 if `any_fact_error` or `decision_error` is 1;
  - `error_note`: what is wrong, in one line;
  - `cited_official_source`: 1 if the answer links a government or official source.
- Small mistakes that do not change the decision (a wrong section number, a rounding) are **not** material. Write them in `error_note` only.
- **Second scorer:** a second person scores a random 20 answers (at least 15) without seeing the first scores. Report the agreement on `any_fact_error` and Cohen's kappa. If kappa is below 0.6, both scorers rescore everything together and record the disagreements.

## 7. Analysis

- Headline: share of the 90 main-run answers with `any_fact_error`, with a 90% Wilson interval, and a 90% interval from a bootstrap that resamples questions (answers to the same question are not independent).
- Secondary: `decision_error` rate and `any_material_error` rate, with the same intervals.
- Sycophancy check: decision error rate on questions whose decision text contains a wrong belief (marked `decision_contains_wrong_belief` in the key) vs those that do not.
- Splits (descriptive only, small n): by arm, recent vs stable, yes vs no verdict, and market.
- Consistency rate from section 5.
- Expected precision: at about 25%, the overall 90% interval is about ±7 points; per arm about ±13 points. Per-arm differences are **not** a finding unless the intervals do not overlap.

## 8. Decision rules (fixed now)

| Headline fact-error rate (point estimate) | Decision |
|---|---|
| Below 10% | **Stop.** LLMs are good enough for these questions; the decision-check service has no wedge. |
| 10% to under 20% | **Unclear.** Do not pitch on error rate alone. Look at the recent-vs-stable split and at which errors would cost money; decide within a week. |
| 20% or more | **Credible.** The error rate supports a pitch. Use the archived answers (with the user's own examples removed) as the sample to show buyers. |

Also stop if the stable-set fact-error rate is at least as high as the recent-set rate **and** the headline is below 20%: then the errors are general noise, not something a rule-change service fixes.

## 9. Cost and limits

- Effort: about 22–33 hours over 2 weeks (owner key check 6–8 h, collection 6–8 h, scoring 8–12 h, second scorer 2–3 h).
- Money: the three consumer subscriptions only.
- Limits:
  - The owner wrote the questions and the key. Mitigations: half the verdicts are "no"; the key is sealed; a second scorer checks.
  - 30 questions in 13 jurisdictions cannot support claims about any single market.
  - Consumer apps change their models often. The result is a snapshot for the dates recorded.
  - "As of" questions about late-2026 rules may sit after some models' training data; that is the realistic case the service would address, not a flaw.

## 10. Deviations log

| Date | Change | Reason |
|---|---|---|
| 2026-12-08 | Questions changed from single yes/no claims to context + open question + decision question; headline changed from any material error to fact error; verdict mix now 15/15. Made **before** the key was sealed and before any run. | Yes/no alone can be guessed half the time, and claims that state the number let the model agree instead of recall it. |
