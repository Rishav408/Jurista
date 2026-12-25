# Priority 1 · Reviewed FAQ cache and persistent chat history

**Status** Live and verified on Firebase, Render, and Supabase. The account-history release is [`b93eca5`](https://github.com/Rishav408/Jurista/commit/b93eca5927619e242f50036a00d666706a9e326d).

[Architecture](architecture.md) · [History and ownership](memory.md) · [Operational setup](../backend/README.md#supabase-setup) · [Priority 2 release](priority_2_judicial_multi_perspective_reasoning.md)

## Deployed scope

| Capability | Implementation |
| --- | --- |
| Reviewed FAQ catalog | Two sourced answers about Articles 14 and 21 of the Constitution of India, seeded into `jurista_faq_cache`. |
| Exact and semantic matching | Normalized exact matches skip embedding. Eligible paraphrases use Gemini Embedding 2 with 768 dimensions and cosine similarity in `pgvector`. The production threshold is `0.93` for this catalog and model. |
| Guest workspace | Thread and message history is stored in the current browser. Flask can hold temporary conversational context for guest replies. |
| Signed-in workspace | Supabase Auth provides email/password sign-in. Owner-scoped PostgreSQL threads and ordered messages restore across devices and after API restarts. |
| Deletion and retries | Deleting a cloud thread cascades to its messages. An idempotent turn ID prevents duplicate saved replies, and a revision check rejects concurrent writes against stale history. |

### Cache path

1. An eligible request asks a standalone public question in a fresh thread. The guest UI opts in on the first normal message. For signed-in chats, Flask checks the saved conversation history.
2. The question must pass the article-specific eligibility check in [`faq_cache.py`](../backend/faq_cache.py). Forced searches, document context, follow-ups, and out-of-scope questions follow the normal pipeline.
3. Flask calls the service-only `jurista_lookup_faq` function. For semantic matching, candidates must be in the same article scope, use the configured embedding model and catalog version, and be within their expiry.
4. A hit returns the reviewed response and source links. A miss, an expired entry, or a provider error falls through to normal chat. Live generated answers and user-specific conversations do not populate the shared FAQ catalog.

### History path

Signed-in chat is served by [`POST /api/chat/saved`](../backend/saved_chat.py). Flask uses the user access token to read owned context through Supabase row-level security before generating an answer. A separate service-only RPC appends the completed user and assistant messages in one transaction. The assistant's response retains citation metadata. Extracted attachment context stays outside the persisted turn fields, although a saved question or answer can quote the document.

The Guest and account workspaces use separate stores. Signing in does not import guest chats. The production UI exposes sign-in for existing or provisioned accounts, with public signup controlled independently through the frontend build configuration and Supabase confirmation email.

## Database migrations

| Migration | Scope |
| --- | --- |
| [`001_faq_cache.sql`](../backend/migrations/001_faq_cache.sql) | Enables `pgvector` and adds the curated FAQ table and service-only lookup. |
| [`002_persistent_chat_history.sql`](../backend/migrations/002_persistent_chat_history.sql) | Adds owner-scoped threads, messages, guest-independent access policies, and the two saved-chat RPCs. |

Use [`seed_faq_cache.py`](../backend/seed_faq_cache.py) for reviewed entries. The deployed seed set expires at **2027-03-25 00:00 UTC**. Review the sources and reseed before that date if the catalog remains current. See the [backend runbook](../backend/README.md#reviewed-faq-cache) for the command and environment variables.

## Release verification

- The calibration sample covered 12 eligible paraphrases and 13 near-misses. The exercised near-misses were rejected before embedding. This sample applies to the two deployed topics.
- Live Firebase chats exercised both an exact match and a paraphrase. Render responses confirmed `cached: true` with the official citation, while Article 21A and negated Article 21 questions bypassed the cache.
- Independent sign-ins restored the same account's saved conversation and source metadata. Another account could not read, send to, or delete that thread. Deleting the thread from the second session removed its messages and rejected a late send.
- The user also confirmed the live workspace's sign-in, history behavior, and response experience after rollout.

Run `python -m unittest -v test_faq_cache test_saved_chat` from `backend/` for the repeatable regression checks. Use the [demo walkthrough](demonstration_flow.md) for a live verification with provisioned test accounts.

## Priority 2 compatibility

Priority 2 adds multi-perspective analysis to eligible generated answers. Production verification confirmed that exact FAQ hits, saved source links, cross-session restore, account isolation, and deletion still work. [Priority 2 production checks](priority_2_judicial_multi_perspective_reasoning.md#production-verification)
