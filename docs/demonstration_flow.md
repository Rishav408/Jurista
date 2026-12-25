# Jurista demonstration and verification

Use the [live workspace](https://jurista408.web.app/chat) or a local build configured from the [root README](../README.md). For account checks, use two provisioned test accounts, a second device or browser profile, and synthetic questions or documents.

## Demonstrate the workspace

1. Open the chat workspace and try a straightforward statutory question or a starter card.
2. Try a recent legal-development query with Web Search enabled. If search results are available, inspect the source chips and compare the answer with the original material.
3. Attach a sample TXT, DOCX, or text-based PDF, ask about a clause, then remove the attachment. Show the document indicator and the switch back to normal chat.
4. Use a guest chat to demonstrate that a browser refresh retains local history.

## Verify Priority 1

| Check | Action | Expected result |
| --- | --- | --- |
| Exact FAQ | Ask `What is Article 21?` as the first question in a new chat. | The reviewed answer appears with the official Constitution source. |
| Semantic FAQ | In a separate new chat ask `What does Article 21 protect under the Constitution of India?` | The same reviewed answer and source appear. |
| Near-miss | In a new chat ask `What is Article 21A?` | The query follows normal chat. It does not reuse the Article 21 FAQ. |
| Guest separation | Create a guest chat, sign in, then sign out again. | The guest chat returns in the same browser and is absent from signed-in history. |
| Account restore | As account A, save a chat and open the same account in a separate browser profile or device. | The original messages and citation are available in both sessions. |
| Account isolation | Open account B in a separate profile or session. | The chat owned by A is absent. |
| Deletion | Delete A's test chat from the second session, then refresh the first. | Both views reflect the deletion. |

For a definitive cache check, inspect `cached: true` in the guest API response or `metadata.cached` on the saved assistant message. The website's citation chips show the source but do not display a cache flag. Measure warm requests separately from Render startup.

[Release record and seed expiry](priority_1_semantic_caching_and_storage.md) · [API runbook](../backend/README.md#verification)

## Discuss what comes next

Priority 2 will add a format for eligible legal scenarios that need competing positions and a balanced synthesis. The deployed demo covers the Priority 1 workflows above. Use the [Priority 2 acceptance checks](priority_2_judicial_multi_perspective_reasoning.md#release-checks) when that work is ready to evaluate.
