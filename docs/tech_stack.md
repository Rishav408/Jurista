# Jurista technology stack

[Architecture](architecture.md) · [API runbook](../backend/README.md) · [Frontend runbook](../frontend/README.md)

## Deployed stack

| Layer | Technology | Role |
| --- | --- | --- |
| Web | React 18, React Router, Vite 6, Tailwind CSS, Framer Motion | SPA routing, chat workspace, and responsive presentation. Node.js 22 or newer for builds. |
| Markdown | `react-markdown` and `remark-gfm` | Render answers and source links in the chat. |
| API | Python 3.11, Flask, Pydantic, Flask-CORS, Gunicorn | Request validation, document extraction, and the chat and search APIs. |
| Generation | Gemini 2.5 Flash in the deployed environment, LangChain 0.1.x integration | Legal answer generation, prompt routing, search synthesis, and conversation context. |
| Search | India Code public catalog, DDGS for DuckDuckGo and Yahoo | Official records for named central Acts and general web fallback for chat and direct search. |
| Document parsing | PyPDF2, python-docx, text parsing | Extract text from supported uploads before sending context to chat. |
| Auth and history | Supabase Auth, PostgreSQL, row-level security | Browser sign-in, owned cloud threads and messages, and scoped database access. |
| Reviewed FAQ matching | Gemini Embedding 2 REST API, 768-dimensional `pgvector` cosine comparison | Same-topic paraphrase matching for the curated FAQ catalog. Exact matches skip embedding. |
| Court precedents | Supabase PostgreSQL full-text search and `pgvector`, with the Indian Kanoon API adapter deployed on Render | Retrieve reviewed landmark judgments and direct links. The authenticated fallback awaits API approval and production verification. |
| Hosting | Firebase Hosting and Render | Serve static frontend assets and the Flask service. |

The [backend requirements](../backend/requirements.txt) and [frontend package manifest](../frontend/package.json) specify dependencies. Use the matching lockfile for your frontend package manager. Flask calls the Supabase Data API through `requests`. The frontend uses the Supabase JavaScript SDK with a public key.

## Planned work

The deployed Priority 2 path uses Gemini and LangChain for one final generation per eligible response. Automatic search classification and retrieval are counted separately. The Priority 3 precedent index is deployed. The Priority 4 graph engine remains planned.

[Priority 2 release](priority_2_judicial_multi_perspective_reasoning.md) · [Priority 3 checkpoint](priority_3_court_jurisprudence_and_kanoon.md) · [Roadmap](tasks.md)
