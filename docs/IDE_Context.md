# Jurista developer handoff

Start with the [root README](../README.md), then check [architecture](architecture.md) and the [engineering task board](tasks.md). This file points to the current build and the next implementation slice.

## Current build

The production app is served on [Firebase](https://jurista408.web.app/chat), with Flask on Render and Supabase for Auth, account-owned history, reviewed FAQs, and 56 landmark judgments. Priorities 1 and 2 and the Priority 3 Supabase path are verified in production. [Priority 1 release](priority_1_semantic_caching_and_storage.md) · [Priority 2 release](priority_2_judicial_multi_perspective_reasoning.md) · [Priority 3 checkpoint](priority_3_court_jurisprudence_and_kanoon.md)

## Daily development

| Task | Where | Command or reference |
| --- | --- | --- |
| Run Flask | `backend/` | `python run.py` using Python 3.11 |
| Run React | `frontend/` | `npm ci` and `npm run dev` using Node.js 22 or newer |
| Build frontend | `frontend/` | `npm run build` |
| Run offline regressions | `backend/` | `python -m unittest -v test_search_sources test_reasoning test_faq_cache test_saved_chat test_precedents` |
| Probe local backend | Any directory | `GET http://localhost:5000/health` |
| Smoke-test provider paths | `backend/` | `python test_backend.py` against a running API |

[Backend configuration and API contracts](../backend/README.md) · [Frontend configuration](../frontend/README.md) · [Live verification checklist](demonstration_flow.md)

## Guardrails for the next change

- Guests use browser-local history. Signed-in chat verifies ownership through Supabase before reading persisted context or writing a turn. Preserve both paths while touching prompt and response code.
- Treat uploads as temporary context and keep the raw extracted attachment outside the persisted turn. Keep keys, access tokens, user messages, and document excerpts out of application logs and test output.
- Maintain the reviewed FAQ fast path for eligible public questions. Use the normal answer path for follow-ups, documents, forced search, and near-misses.
- Preserve the Markdown and source contracts used by the frontend. Keep the free-tier focus and measure provider calls and warm latency without assuming fixed quotas.

## Resume Priority 3

Implementation is paused while Indian Kanoon reviews the non-commercial API application. Once approved, add `INDIAN_KANOON_API_TOKEN` on Render and verify the authenticated fallback using the [live checklist](demonstration_flow.md#verify-priority-3). The Supabase migration and seed are already in production.

## Frontend discussion

- Review the index page and hero together with the chat workspace. Keep the Jurista identity and its purpose as an AI-assisted Indian legal research tool clear. Use actual research workflows and examples to show what the product does.
- Decide how to present reviewed FAQ answers, saved history, multi-perspective reasoning with official statutory citations, and landmark judgment links. Treat the authenticated Indian Kanoon fallback and Priority 4 knowledge graph according to their [roadmap status](../README.md#roadmap).
- Review [`HomePage.jsx`](../frontend/src/pages/HomePage.jsx), [`HeroSection.jsx`](../frontend/src/components/home/HeroSection.jsx), and [`ChatPage.jsx`](../frontend/src/pages/ChatPage.jsx) before deciding on architecture or design changes. Preserve guest and signed-in history, document uploads, Markdown answers, and direct citations during the redesign.
