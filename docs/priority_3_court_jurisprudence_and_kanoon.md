# Priority 3 · Court precedent retrieval

**Checkpoint (26 December 2026)** The 56-case Supabase catalog is live and verified in Jurista chat. Authenticated Indian Kanoon support is deployed and awaits approval of the project's non-commercial API application. Priority 3 implementation is paused at this handoff.

[Live chat](https://jurista408.web.app/chat) · [Render deployment](https://dashboard.render.com/web/srv-d97jt7naqgkc73elrev0/deploys/dep-dcnlb1e1egvs73ajmb0g) · [Backend runbook](../backend/README.md#landmark-precedent-catalog)

## What shipped

1. [Migration 003](../backend/migrations/003_landmark_precedents.sql) creates the server-only `landmark_precedents` table and `match_landmark_precedents` RPC. The [curated catalog](../backend/fixtures/landmark_precedents.json) contains 56 Supreme Court judgments with citations, decision years, reviewed holdings, and direct judgment URLs. The [seeder](../backend/seed_precedents.py) generates 768-dimensional Gemini Embedding 2 vectors and upserts by case slug.
2. Intelligent and forced-search chat look for relevant precedents through [`precedents.py`](../backend/precedents.py). The lookup tries case names, citations, or text first and can use semantic matching for eligible queries. Saved chat uses the same retrieval path for its corresponding modes.
3. On a catalog miss, [`indian_kanoon.py`](../backend/indian_kanoon.py) tries the authenticated search and document endpoints when `INDIAN_KANOON_API_TOKEN` is configured. It can also try public Indian Kanoon search and scoped search indexes. Index excerpts can identify a judgment, with limits on what they establish about its holding.
4. [`intelligent_search.py`](../backend/intelligent_search.py) supplies the available evidence to Gemini and adds direct judgment links to the Markdown answer and the chat's existing source chips. When retrieval supplies no judgment, chat can report that the holding could not be verified.

## Verification at the pause

| Check | Result |
| --- | --- |
| Supabase catalog | All 56 citation lookups returned the expected case and direct judgment link from the live RPC. Topic and semantic lookups were also checked. |
| Production chat from Supabase | *Lalita Kumari v. Government of Uttar Pradesh*, `(2014) 2 SCC 1`, displayed the direct judgment PDF in the answer and the source chip. |
| Indian Kanoon outside production | Local live-provider testing returned the expected direct URL for *Arjun Panditrao Khotkar v. Kailash Kushanrao Gorantyal*. Offline tests cover the authenticated API using mocked responses. |
| Indian Kanoon from Render | The public search returned HTTP 403 and the tested search indexes yielded no usable judgment. The production answer reported that the holding could not be verified. The authenticated path still needs a live check with an approved token. |

The final backend deployment at this checkpoint was [`85b5c5f`](https://github.com/Rishav408/Jurista/commit/85b5c5fbe37760aee1b131d5c20d5fbab4c9dd52). Regression coverage is in [`test_precedents.py`](../backend/test_precedents.py) and [`test_reasoning.py`](../backend/test_reasoning.py).

## Resume after approval

1. Generate a shared API token in the [Indian Kanoon API portal](https://api.indiankanoon.org/). Put the raw token in the `jurista-backend` Render environment as `INDIAN_KANOON_API_TOKEN`, then select **Save and deploy**. Keep the token on the server and out of Git and chat.
2. Run the [Priority 3 live checks](demonstration_flow.md#verify-priority-3). Use a fresh chat for each source so the evidence from the two requests is easy to distinguish.
3. Record the authenticated fallback result here and in the [task board](tasks.md#priority-3-court-jurisprudence--indian-kanoon-grounding) once the direct link has been verified in production.
