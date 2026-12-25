# Jurista developer handoff

Start with the [root README](../README.md), then check [architecture](architecture.md) and the [engineering task board](tasks.md). This file points to the current build and the next implementation slice.

## Current build

The production app is served on [Firebase](https://jurista408.web.app/chat), with Flask on Render and Supabase for Auth, account-owned history, and the reviewed FAQ cache. Priorities 1 and 2 are verified. [Priority 1 release](priority_1_semantic_caching_and_storage.md) · [Priority 2 release](priority_2_judicial_multi_perspective_reasoning.md)

## Daily development

| Task | Where | Command or reference |
| --- | --- | --- |
| Run Flask | `backend/` | `python run.py` using Python 3.11 |
| Run React | `frontend/` | `npm ci` and `npm run dev` using Node.js 22 or newer |
| Build frontend | `frontend/` | `npm run build` |
| Run offline regressions | `backend/` | `python -m unittest -v test_search_sources test_reasoning test_faq_cache test_saved_chat` |
| Probe local backend | Any directory | `GET http://localhost:5000/health` |
| Smoke-test provider paths | `backend/` | `python test_backend.py` against a running API |

[Backend configuration and API contracts](../backend/README.md) · [Frontend configuration](../frontend/README.md) · [Live verification checklist](demonstration_flow.md)

## Guardrails for the next change

- Guests use browser-local history. Signed-in chat verifies ownership through Supabase before reading persisted context or writing a turn. Preserve both paths while touching prompt and response code.
- Treat uploads as temporary context and keep the raw extracted attachment outside the persisted turn. Keep keys, access tokens, user messages, and document excerpts out of application logs and test output.
- Maintain the reviewed FAQ fast path for eligible public questions. Use the normal answer path for follow-ups, documents, forced search, and near-misses.
- Preserve the Markdown and source contracts used by the frontend. Keep the free-tier focus and measure provider calls and warm latency without assuming fixed quotas.

## Handoff to Priority 3

Start with the [court precedent retrieval plan](priority_3_court_jurisprudence_and_kanoon.md). The current retrieval path looks up named central Acts in [`india_code.py`](../backend/india_code.py), then uses general web search when there is no matching record. Use the [Priority 2 fixtures and release checks](priority_2_judicial_multi_perspective_reasoning.md#release-checks) as the regression baseline when adding precedent sources.
