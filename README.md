<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="frontend/public/brand/jurista-logo-dark.svg">
    <img src="frontend/public/brand/jurista-logo-light.svg" width="360" alt="Jurista">
  </picture>
  <h1>Jurista</h1>
  <p><strong>An AI-assisted research workspace for Indian law</strong></p>
  <p>
    <a href="https://jurista408.web.app/chat"><strong>Try Jurista</strong></a> ·
    <a href="#quick-start">Quick start</a> ·
    <a href="docs/architecture.md">Architecture</a> ·
    <a href="#roadmap">Roadmap</a>
  </p>
</div>

[![The Jurista chat workspace with research starters, thread navigation, and the Web Search toggle](docs/assets/jurista-workspace.png)](https://jurista408.web.app/chat)

## What you can do

| In the workspace | How it helps |
| --- | --- |
| **Research a legal question** | Ask in plain language. For eligible disputes, see the relevant positions, what each depends on, and a balanced assessment. |
| **Follow official sources** | Turn on **Web Search** to look up named central Acts in India Code. Open the source chips to read the underlying records. |
| **Ask about a document** | Attach a text-based PDF, DOCX, or TXT file up to 10 MB and ask about its wording or clauses. |
| **Keep a research thread** | Guest chats stay in the browser. Sign in with a provisioned account to restore and manage saved chats across devices. |
| **Get a reviewed FAQ answer** | Eligible first questions about Articles 14 and 21 can return a reviewed answer with its source. |

> **Try this with Web Search on**
>
> A supplier missed a delivery date. Under the Indian Contract Act, 1872, what could each party argue if it is unclear whether the date was essential?

## How it works

```mermaid
flowchart LR
    Web["React workspace<br/>Firebase Hosting"] --> API["Flask API<br/>Render"]
    API --> Sources["India Code<br/>Web search fallback"]
    API --> Gemini["Gemini 2.5 Flash<br/>Single final answer"]
    API <--> Data["Supabase<br/>Saved chats and reviewed FAQs"]
    Web --> Local["Browser-local guest history"]
```

The API checks eligible FAQ turns before generation. When search runs, Jurista can use the retrieved evidence in one final Gemini answer. India Code covers named central Acts. Other searches use the general web fallback, and answers can still be generated when retrieval finds no usable sources. [Architecture and API flows](docs/architecture.md) · [Priority 2 release](docs/priority_2_judicial_multi_perspective_reasoning.md)

## Quick start

Use **Python 3.11**, **Node.js 22 or newer**, and a [Gemini API key](https://aistudio.google.com/apikey). The Gemini key is sufficient for local guest chat.

**1. Start the API** from the repository root in PowerShell.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `GEMINI_API_KEY` in `backend/.env`, then run `python run.py`. On macOS or Linux, use `source .venv/bin/activate` and `cp .env.example .env` for the activation and copy steps. Flask serves [localhost:5000/health](http://localhost:5000/health) by default.

**2. Start the web app** in a second terminal at the repository root.

```sh
cd frontend
npm ci
npm run dev
```

Open [localhost:3000/chat](http://localhost:3000/chat). To enable accounts and the reviewed cache locally, apply the Supabase migrations and configure the environment templates. [Backend setup](backend/README.md#supabase-setup) · [Frontend account setup](frontend/README.md#account-configuration)

## Roadmap

| Priority | Status | Scope |
| --- | --- | --- |
| [1 · Cache and history](docs/priority_1_semantic_caching_and_storage.md) | **Live and verified** | Reviewed FAQ matches, Supabase Auth, and account-owned chat history. |
| [2 · Legal reasoning](docs/priority_2_judicial_multi_perspective_reasoning.md) | **Live and verified** | Single-pass answers for eligible questions and official India Code citations. |
| [3 · Court precedents](docs/priority_3_court_jurisprudence_and_kanoon.md) | Planned | Landmark judgment retrieval and Indian Kanoon grounding. |
| [4 · Legal knowledge graph](docs/priority_4_legal_knowledge_graph_rag.md) | Planned | Relationships between statutes, exceptions, remedies, and cases. |

## Develop and contribute

| Need | Where to go |
| --- | --- |
| Backend tests | Run `python -m unittest -v test_search_sources test_reasoning test_faq_cache test_saved_chat` from `backend/`. |
| Frontend build | Run `npm run build` from `frontend/` to generate `frontend/dist`. |
| Release and smoke checks | [Backend runbook](backend/README.md#deployment) · [Firebase deployment](frontend/README.md#build-and-deploy) · [Demo checklist](docs/demonstration_flow.md) |
| Implementation details | [Backend](backend/README.md) · [Frontend](frontend/README.md) · [Developer handoff](docs/IDE_Context.md) · [Task board](docs/tasks.md) |

For a pull request, include the change summary and verification commands. Use the commit format `Update - <version> - <description>`.

## Legal use and license

Jurista is for research and education. Verify legal authorities independently and consult a qualified advocate for advice on a specific matter. This repository currently has no published open-source license.
