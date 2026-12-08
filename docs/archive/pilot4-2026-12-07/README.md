# STRATOS Pilot 4 closeout record

The owner archived standalone commercial development on 7 December 2026. This
directory preserves the four-case pilot and the history of the prototype at
`2245812`. The comparison was descriptive, with different prompt wording across
the two LLM arms and no independent blinded reviews.
[Closeout decision](../../../DISCUSSION.md#10-pilot-4-empirical-evaluation--archive-decision-7-december-2026)

## Reports and work log

- [Audit and chronological work log](company-graph-audit.md)
- [Pilot setup, source and trap coverage, and STRATOS results](pilot_report.md)
- [Frozen-pack ChatGPT comparison](baseline_comparison.md)
- [Initial controlled-run attempt and capture failures](pilot4-live-2026/run.md)
- [Successful live-search rerun and links to all four raw replies](pilot4-live-2026/exact-rubric-retry/summary.md)

## Supporting records

- [Case claims and original baseline instructions](llm_inputs.md)
- [Fetch manifest](fetch_manifest.json) and [ingestion run log](ingestion-runs.tsv)
- [Original URL list](sources.tsv) and [supplemental URL list](supplemental.tsv)
- STRATOS gate outputs for the [US](arm_stratos_case1.json), [EU AI](arm_stratos_case2.json), [EU steel](arm_stratos_case3.json) and [Singapore](arm_stratos_case4.json) cases, with separate [financial checks](financial_checks.json)
- Evidence context and receipt records for the [US](case1_evidence_atoms.json), [EU AI](case2_evidence_atoms.json), [EU steel](case3_evidence_atoms.json) and [Singapore](case4_evidence_atoms.json) cases
- [Frozen pack checksums](packs.sha256), [sealed key digest](pilot4_key.sha256) and [raw live reply checksums](pilot4-live-2026/exact-rubric-retry/responses.sha256)

The public archive stores source URLs, receipts and hashes. The exact source
snapshots, full frozen source text, combined prompts that duplicate it, local
runner, SQLite cache and private answer key are in the workspace pilot folder.
The evidence records here preserve each excerpt's hash and locator. The earlier
frozen-arm replies survive in the comparison notes. Four full frozen-arm
transcripts were not saved. The complete raw replies in this archive belong to
the successful live-search rerun.
