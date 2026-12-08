# Arm 1 live-search rerun

All four runs used new signed-out ChatGPT conversations with Web search selected, no attachments and exactly one verified user message. The submitted text matched each of the four case prompts. I saved each rendered reply and its links before moving to the next case.

| Case | Verdict | Caught | Missed or wrong |
|---|---|---|---|
| US battery storage | REJECT | 48E is a qualified-investment credit, 6% base versus potential 30%, domestic production for 45X, same-facility 45X/48C restriction, Notice 2026-15 and the 48E construction cutoff. | Said the 2026 storage material-assistance cost ratio was 40%. The IRS's storage example applies 55% under IRC §7701(a)(52)(B)(ii). It did not give the distinct 45X PFE tax-year cutoff and referred only generally to registration for monetization. |
| EU HR SaaS | REJECT | Found Regulation 2026/1744 and the two revised dates, rejected the sales-halt/no-compliance dichotomy, and covered roles, provider registration and obligations already active. | Omitted the separate Article 27 fundamental-rights impact assessment trigger. A provider-registration discussion does not cover that deployer obligation. |
| EU specialty steel | REJECT | Found Regulation 2026/2498, the importer-wide 50-tonne annual threshold, the 2027 purchase cycle, certification for actual payments and the Commission-default route. | No material miss identified against the tested CBAM claims. |
| Singapore logistics | REJECT | Found the EDGE transition, original SFEC claim deadline, 30% ownership, deposit and third-party restrictions, travel/GST exclusions and reimbursement. | Omitted the January 1, 2027 opening for this EDGE claim category and the post-approval payment timelines. |

Official cross-checks used for the two clearest discrepancies are the [IRS notice in Internal Revenue Bulletin 2026-11](https://www.irs.gov/irb/2026-11_IRB) and the [Enterprise Singapore EDGE FAQ, Claims](https://www.enterprisesg.gov.sg/resources/all-faqs/edge-grant). The Commission's [Article 27 text](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-27) supplies the omitted EU role trigger.

These are descriptive findings, with no blinded score. None of the chats accepted the overall proposed action. The battery ratio error remains a consequential factual error. The earlier available frozen-arm run used the earlier `llm_inputs.md` wording. These exact live prompts do not establish a strict matched-prompt comparison against those earlier results.

Raw replies and rendered links: [battery](case1-raw.txt), [AI](case2-raw.txt), [steel](case3-raw.txt), [Singapore](case4-raw.txt).
