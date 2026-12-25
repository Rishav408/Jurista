# Jurista demonstration and verification

Use the [live workspace](https://jurista408.web.app/chat) or a local build configured from the [root README](../README.md). For account checks, use two provisioned test accounts, a second device or browser profile, and synthetic questions or documents.

## Demonstrate the workspace

1. Open the chat workspace and try a straightforward statutory question or a starter card.
2. Turn on **Web Search** and ask where to read the Right to Information Act, 2005. Open the India Code chip and compare the answer with the official record.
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

## Verify Priority 2

| Check | Action | Expected result |
| --- | --- | --- |
| Competing positions | With **Web Search** on, ask what a purchaser and supplier could each argue under the Indian Contract Act, 1872 after a missed delivery date when timing was ambiguous. | The answer explains both positions, identifies which facts matter, and links to the official Act. |
| Usable citation | Open the source chip. | The matching India Code record opens. |
| Saved citation | Run the same check while signed in, then open the thread in a second sign-in. | The answer and source chip restore together. |

For the other questions tested on Render and the technical checks, see the [Priority 2 release record](priority_2_judicial_multi_perspective_reasoning.md#production-verification).
