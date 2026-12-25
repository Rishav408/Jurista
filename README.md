# Jurista

**An AI-assisted legal research workspace for Indian law.**

Ask legal questions in plain language, examine a document, and follow citations to relevant sources. Jurista combines Gemini-powered chat, optional live search, and a workspace for keeping research threads across devices.

[Open the live workspace](https://jurista408.web.app/chat) · [Project roadmap](docs/tasks.md) · [Architecture](docs/architecture.md)

## What you can do

| Capability | How it works |
| --- | --- |
| **Legal research chat** | Ask follow-up questions and use starter prompts for topics such as constitutional rights and statutory comparisons. |
| **Live search and sources** | Let Jurista decide when a question needs web search, or turn on Web Search yourself. Search sources appear as clickable citations when available. |
| **Document questions** | Attach a text-based PDF, DOCX, or TXT file up to 10 MB in the web workspace and ask about its contents. |
| **Guest and signed-in workspaces** | Guest history stays in the current browser. Sign in to create, rename, restore, and delete account-owned chats across devices. |
| **Reviewed FAQ answers** | Eligible first-turn questions about Articles 14 and 21 can reuse a reviewed answer with an official citation. Other questions proceed through the normal chat pipeline. |

The live workspace supports sign-in for existing or provisioned accounts. Public self-service registration is a separate deployment setting. [Auth setup](backend/README.md#accounts-and-saved-chat-history)

## Project status

| Priority | Status | Scope |
| --- | --- | --- |
| 1 | **Live and verified** | Exact and semantic FAQ matches, Supabase Auth, account-owned history, and browser-local guest history. |
| 2 | **In development** | An opt-in single-pass answer format that presents relevant legal positions and a balanced synthesis. |
| 3 | **Planned** | Landmark precedent retrieval and Indian Kanoon grounding. |
| 4 | **Planned** | A legal knowledge graph for relationships between statutes, exceptions, and remedies. |

[Priority 1 release and verification](docs/priority_1_semantic_caching_and_storage.md) · [Priority 2 implementation plan](docs/priority_2_judicial_multi_perspective_reasoning.md)

## Architecture

| Layer | Stack |
| --- | --- |
| Web workspace | React 18, Vite 6, Tailwind CSS, Firebase Hosting |
| API | Python 3.11, Flask, Pydantic, Gunicorn, Render |
| Answers and search | Gemini 2.5 Flash in the deployed configuration, LangChain, India Code for named central Acts, DuckDuckGo with Yahoo fallback |
| Authentication and history | Supabase Auth, PostgreSQL, and row-level security |
| Reviewed FAQ cache | Supabase `pgvector`, Gemini Embedding 2, and a curated FAQ catalog |

The browser calls Flask for chat and document extraction. For signed-in users, the Supabase access token scopes thread reads to the account owner. Flask writes the completed turn after checking ownership. The reviewed FAQ catalog lives in a separate table and serves eligible requests with their source links.

[Request flows and deployment topology](docs/architecture.md) · [History and ownership](docs/memory.md)

## Run locally

Use **Python 3.11**, **Node.js 22 or newer**, and a [Gemini API key](https://aistudio.google.com/apikey). The guest workspace runs with the Gemini key alone.

### Start the API

Run the following from the repository root in PowerShell.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `GEMINI_API_KEY` in `backend/.env` before starting the server.

```powershell
python run.py
```

On macOS or Linux, activate the environment with `source .venv/bin/activate` and copy the template with `cp .env.example .env`. The API listens on `http://localhost:5000` by default. `GET /health` checks whether Flask is responding.

### Start the frontend

Open a second terminal at the repository root.

```sh
cd frontend
npm ci
npm run dev
```

Open [http://localhost:3000/chat](http://localhost:3000/chat). For the account workspace and FAQ cache, apply the Supabase migrations and configure both environment templates using the [backend runbook](backend/README.md#supabase-setup) and [frontend setup guide](frontend/README.md#account-configuration).

## Test and build

| From | Command | Purpose |
| --- | --- | --- |
| `backend/` | `python -m unittest -v test_reasoning test_faq_cache test_saved_chat` | Offline regressions for reasoning, FAQ routing, and authenticated chat. |
| `backend/` | `python test_backend.py` | Smoke test against a running API. Uses the configured providers. |
| `frontend/` | `npm run build` | Build the production SPA into `frontend/dist`. |

The production frontend uses Firebase Hosting and the API runs on Render. See the [backend deployment runbook](backend/README.md#deployment) and [Firebase release steps](frontend/README.md#build-and-deploy) for environment configuration, migration order, and post-deploy checks.

## Repository guide

| Path | What to read there |
| --- | --- |
| [`backend/`](backend/README.md) | Flask API, Gemini and search orchestration, Supabase migrations, and server configuration. |
| [`frontend/`](frontend/README.md) | React workspace, sign-in, build configuration, and Firebase Hosting. |
| [`docs/`](docs/architecture.md) | Architecture, [product requirements](docs/prd.md), [roadmap](docs/tasks.md), and [developer handoff](docs/IDE_Context.md). |

For contributions, include a short change summary and the verification commands in the PR. The existing commit subject format is `Update - <version> - <description>`.

## Legal use and license

Jurista is for research and education. Verify legal authorities independently and consult a qualified advocate for advice on a specific matter.

This repository currently has no published open-source license.
