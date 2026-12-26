# Jurista architecture

[Public README](../README.md) · [Memory and access control](memory.md) · [Priority 1 release](priority_1_semantic_caching_and_storage.md) · [Priority 2 release](priority_2_judicial_multi_perspective_reasoning.md) · [Priority 3 checkpoint](priority_3_court_jurisprudence_and_kanoon.md)

## Deployed system

```mermaid
flowchart LR
    Hosting["Firebase Hosting"] --> Browser["React workspace"]
    Browser -->|REST chat and uploads| Flask["Flask API on Render"]
    Browser <-->|Sign-in and owner-scoped thread access| Auth["Supabase Auth and PostgreSQL"]
    Flask <-->|Owner-scoped context and server-only turn writes| Auth
    Flask <-->|Reviewed FAQ and landmark judgment lookup| Vector["Supabase pgvector"]
    Flask -->|Answer generation or eligible paraphrase embedding| Gemini["Gemini"]
    Flask -->|Live search where applicable| Search["India Code · DuckDuckGo · Yahoo"]
    Flask -.->|Case fallback · authenticated verification pending| Kanoon["Indian Kanoon"]
    Browser -->|Guest history| Guest["Browser storage"]
```

Firebase serves the web bundle. Render runs Flask behind Gunicorn. Supabase hosts Auth, the account history tables, the reviewed FAQ cache, and the landmark judgment catalog.

## Request flows

| User action | Browser and API behavior |
| --- | --- |
| Guest asks a normal question | React calls `/api/chat/intelligent`. An eligible first turn may hit the reviewed FAQ cache. On a miss, Flask follows the existing Gemini and search routing. Guest history stays in browser storage, and Flask may hold temporary context for the active guest session. |
| Guest attaches a file or forces search | React calls the guest endpoint for document chat or explicit search. The uploader extracts text through `/api/chat/upload` before the browser sends it as context. |
| Signed-in user sends a message | React calls `/api/chat/saved` with the Supabase bearer token, an owned thread ID, and a turn ID. Flask uses row-level security to load the owner's recent context. It serves a qualifying FAQ or generates a response using the requested mode, then saves the completed turn in one transaction. |
| Signed-in user opens, renames, or deletes a thread | React uses Supabase with row-level security. Loading the workspace restores the owner's threads and selected conversation history. Deletion cascades to messages. |

The Flask guest routes return a response in `data.response`. The saved-chat route returns a stored message row with `content` and `metadata`. The UI maps both shapes into Markdown messages with source chips.

## Main modules

| Module | Responsibility |
| --- | --- |
| [`ChatPage.jsx`](../frontend/src/pages/ChatPage.jsx) and [`useAuth.js`](../frontend/src/hooks/useAuth.js) | Resolve authentication and mount the guest or account workspace. |
| [`useThreads.js`](../frontend/src/hooks/useThreads.js) and [`useCloudThreads.js`](../frontend/src/hooks/useCloudThreads.js) | Store guest threads locally or read and manage owner-scoped cloud history. |
| [`routes.py`](../backend/routes.py) and [`saved_chat.py`](../backend/saved_chat.py) | Validate guest and signed-in chat requests, preserve route behavior, and return the applicable response envelope. |
| [`gemini_chain.py`](../backend/gemini_chain.py) | Gemini prompt and conversation chain. Guests use temporary per-session context. Signed-in turns use a request-scoped chain initialized from saved history. |
| [`intelligent_search.py`](../backend/intelligent_search.py) and [`search_tool.py`](../backend/search_tool.py) | Search decision, retrieval, and synthesis. |
| [`india_code.py`](../backend/india_code.py) | Public catalog lookup for named central Acts and their official links. |
| [`faq_cache.py`](../backend/faq_cache.py) | Eligibility gate, Gemini Embedding 2 requests, and the Supabase FAQ lookup. |
| [`precedents.py`](../backend/precedents.py) and [`indian_kanoon.py`](../backend/indian_kanoon.py) | Landmark case lookup, case scope matching, and retrieval of supporting material and direct judgment URLs. |
| [Database migrations](../backend/migrations) | Reviewed catalogs, account history, row-level policies, and RPCs. |

The current upload route uses a temporary file during extraction and attempts cleanup after processing. The signed-in message writer stores the question, response, and citation metadata. It does not persist the raw extracted attachment context in the history tables.

## Deployment

- [Firebase workspace](https://jurista408.web.app/chat) serves `frontend/dist` via [`firebase.json`](../firebase.json).
- [Render health endpoint](https://nyayaai-backend-qwwx.onrender.com/health) checks Flask availability. Provider health needs a functional chat or history check.
- [Supabase setup](../backend/README.md#supabase-setup) documents migration order, review expiry, and public versus server-side keys.

The Vite frontend currently calls `http://localhost:5000` on loopback and the configured Render URL on deployed origins. The published app calls Render cross-origin.

## Priority 2 integration

The single-pass path is live on Render. When search is requested, the API retrieves evidence first and feeds it to one final Gemini generation. Automatic mode can make a separate search decision. Eligible FAQ hits skip generation, and saved turns retain their citations in message metadata. [Implementation and verification](priority_2_judicial_multi_perspective_reasoning.md)

## Priority 3 integration

For eligible case-law requests, the API checks the landmark catalog before Indian Kanoon. The production Supabase response was verified with the same direct judgment URL in the answer and source chip. The authenticated fallback is deployed and awaits Indian Kanoon API approval and a live check. [Retrieval flow and verification](priority_3_court_jurisprudence_and_kanoon.md)
