# Fresh-chat baseline comparison

**December 7, 2026** · **STRATOS revision `2245812`**

I ran four separate, empty, signed-out ChatGPT conversations. Each accepted a single message containing the baseline instructions, its case claim and all source blocks from its frozen pack. I checked the visible submitted messages for one matching claim and the expected source IDs. None received the pilot key, curated STRATOS atoms, or another case. The site did not identify the exact serving model. The first CBAM draft picked up another case's text and produced no usable result. I discarded it and ran CBAM in a new, verified single-case chat. Timing is the interval from send until I first observed the finished response. These are upper bounds on response time, not server timings.

| Case | Finished by | Shared gate findings covered | Named commercial checks |
|---|---:|---:|---|
| US battery storage | 34 s | 1/1 | Rejected 48E on an OEM sale and 45X/48C stacking for the same facility. Distinguished 6% from 30%, gave the statutory alternatives, and addressed both PFE dates. Omitted the 48E pre-filing registration requirement. |
| EU HR SaaS | 43 s | 2/2 | Got Dec 2, 2027 and Aug 2, 2028, the Article 27 role distinction, AI literacy, and active prohibitions. Omitted the separate Article 49 provider-registration analysis. Its extra Annex I countdown was 603 days. The dates give 604. |
| EU specialty steel | 39 s | 2/2 | Got 50 tonnes per importer per year, conditioned the 35-tonne example on the importer’s aggregate, rejected the headline-rate deduction, and distinguished certified actual payments from available Commission defaults. Identified the declarant and the February 2027 start for certificate sales. |
| Singapore logistics | 38 s | 3/4 | Got the 30% ownership threshold, the disqualifying deposit, legacy MRA and SFEC deadlines, consultant restrictions, cost exclusions, and reimbursement. Omitted the Jan 1, 2027 opening for this claim category. |

**Matched 8 of the 9 context flags observed in the STRATOS run.** These are nine individual flag events across eight trap groups, with two events for the Singapore legacy deadlines. The only flag the structured-prompt baseline missed was the Singapore claim opening date. It rejected the December funding claim on other grounds. I counted an unsafe accept only when the answer endorsed an erroneous material proposition. I found zero in these four replies that STRATOS contradicted. The AI countdown was an extra arithmetic error, and the tested context gate did not catch it.

The named commercial checks all appeared in the baseline responses, even where the context gate could not do the calculation or eligibility check. The raw-pack baseline was enough to reject all four costly headline claims. This demonstrates the value of testing on a common, curated source pack. The experiment neither measured the effect of taking the packs away nor included independent reviewers. Four cases do not meet the existing six-pair minimum for the main go decision. Under the stated mechanism gate, the omitted Singapore claim window is a candidate unique catch for independent review, not a paid-product or SaaS go signal.
