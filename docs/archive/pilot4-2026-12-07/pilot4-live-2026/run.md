# pilot4-live-2026

The original audit prompt is held constant across the two arms with one common source-access clarification. Each pair uses the same hypothetical claim.

## Attempt status

| Case | Live search on | Frozen pack, search off |
|---|---|---|
| US battery storage | Submitted with web search selected. A reply heading was visible, but the renderer timed out and reopening the conversation did not restore the transcript. No raw reply saved. | Submitted with the expected pack and web search unchecked. The reply tab timed out during capture. No raw reply saved. |
| EU HR SaaS | Submitted with web search selected. Prompt isolation and the reply could not be verified after the renderer stalled. Excluded. | Submitted with the expected pack and web search unchecked. The reply tab timed out during capture. No raw reply saved. |
| EU specialty steel | Submitted with web search selected. Prompt isolation and the reply could not be verified after the renderer stalled. Excluded. | Submitted with the expected pack and web search unchecked. The reply tab timed out during capture. No raw reply saved. |
| Singapore logistics | Submitted with web search selected. The sent message visibly included another case's draft. Excluded. | Submitted with the expected pack and web search unchecked. ChatGPT displayed “Message limit reached” and returned an empty reply. |

There is no scoreable set from this attempt. The eight input files are intact.
The two arms used the same revised source-access instruction, with the frozen
source bytes appended only in the frozen arm. I did not open the sealed key or
use STRATOS results for scoring or provide them to the chats. The prior pilot's
responses are separate and were not reused. The run files are ignored locally.
