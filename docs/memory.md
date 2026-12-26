# Conversation history and ownership

[Priority 1 release](priority_1_semantic_caching_and_storage.md) · [Architecture](architecture.md) · [Migration](../backend/migrations/002_persistent_chat_history.sql)

## Guest workspace

[`useThreads.js`](../frontend/src/hooks/useThreads.js) stores browser history under `jurista_threads` and the selected thread under `jurista_active_thread`. It supports the legacy `nyaya_*` keys. Guest history survives a refresh in that browser. Flask can use a temporary LangChain buffer keyed by session while generating guest replies. That runtime context is lost when the API process resets.

The guest workspace stays separate from the account workspace. Signing in does not import local chats, and signing out returns to the guest workspace for that browser.

## Account workspace

1. [`useAuth.js`](../frontend/src/hooks/useAuth.js) observes the Supabase Auth session. The chat workspace remounts when the account changes.
2. [`useCloudThreads.js`](../frontend/src/hooks/useCloudThreads.js) lists threads and loads messages under the signed-in user's database policies. A separate device signed into the same account can restore the conversation and sources.
3. [`saved_chat.py`](../backend/saved_chat.py) sends the user bearer token to `jurista_get_chat_context`. The RPC returns a snapshot only for a thread owned by the authenticated user. Flask builds the answer with recent saved turns and the selected mode.
4. The service-only `jurista_save_chat_turn` RPC locks the thread and appends the question and final answer together. It accepts a repeat turn ID for the same saved question and rejects an outdated thread revision. The response metadata includes sources when available.

## Data boundaries

| Object | What it owns |
| --- | --- |
| `jurista_chat_threads` | Thread ID, owner, title, revision, and timestamps. Owners can read, rename, and delete their threads under row-level security. |
| `jurista_chat_messages` | Ordered user and assistant messages, turn IDs, and response metadata. Owners can read messages under row-level security. The chat service writes completed turns. Thread deletion cascades to the messages. |
| `jurista_faq_cache` | Reviewed public answers, official citations, vectors, model and catalog version, and expiry. Separate service-only access. |
| `landmark_precedents` | Reviewed public judgments with citations, direct judgment URLs, holdings, and vectors. The backend searches the catalog through a server-only RPC. |

Temporary extracted document context is available for the current request and remains outside the stored turn fields. The actual user prompt and assistant reply may contain quotations. Supabase server credentials stay in the backend. Browser code uses a publishable or legacy anon key and a Supabase user access token.

## Restore and deletion checks

Use two independent sessions signed into the same account. Save a conversation on one, restore it on the other, and verify message order and citations. Check that a different account cannot read or delete that thread. Delete it as the owner from either session and refresh the other. Verify that the messages are gone and a pending write cannot recreate the deleted thread.

The live flow and a user walkthrough are recorded in the [Priority 1 release notes](priority_1_semantic_caching_and_storage.md#release-verification).
