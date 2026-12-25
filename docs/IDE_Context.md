# Jurista developer handoff

Start with the [root README](../README.md), then check [architecture](architecture.md) and the [engineering task board](tasks.md). This file points to the current build and the next implementation slice.

## Current build

The production app is served on [Firebase](https://jurista408.web.app/chat), with Flask on Render and Supabase for Auth, guest-independent account history, and the reviewed FAQ cache. The Priority 1 release is verified. See the [release record](priority_1_semantic_caching_and_storage.md) and [memory architecture](memory.md).

## Daily development

| Task | Where | Command or reference |
| --- | --- | --- |
| Run Flask | `backend/` | `python run.py` using Python 3.11 |
| Run React | `frontend/` | `npm ci` and `npm run dev` using Node.js 22 or newer |
| Build frontend | `frontend/` | `npm run build` |
| Run offline regressions | `backend/` | `python -m unittest -v test_faq_cache test_saved_chat` |
| Probe local backend | Any directory | `GET http://localhost:5000/health` |
| Smoke-test provider paths | `backend/` | `python test_backend.py` against a running API |

[Backend configuration and API contracts](../backend/README.md) · [Frontend configuration](../frontend/README.md) · [Live verification checklist](demonstration_flow.md)

## Guardrails for the next change

- Guests use browser-local history. Signed-in chat verifies ownership through Supabase before reading persisted context or writing a turn. Preserve both paths while touching prompt and response code.
- Treat uploads as temporary context and keep the raw extracted attachment outside the persisted turn. Keep keys, access tokens, user messages, and document excerpts out of application logs and test output.
- Maintain the reviewed FAQ fast path for eligible public questions. Use the normal answer path for follow-ups, documents, forced search, and near-misses.
- Preserve the Markdown and source contracts used by the frontend. Keep the free-tier focus and measure provider calls and warm latency without assuming fixed quotas.

## Start Priority 2 here

1. Select synthetic fixtures and document expected behavior for eligible scenarios, plain questions, documents, and saved follow-ups.
2. Trace `gemini_chain.py`, `intelligent_search.py`, and `saved_chat.py` before choosing where the new reasoning format enters the pipeline.
3. Add one final reasoning generation for an eligible answer. Check classifier and search activity separately, and run the existing Priority 1 tests alongside the new quality checks.

[Priority 2 implementation and release criteria](priority_2_judicial_multi_perspective_reasoning.md)
