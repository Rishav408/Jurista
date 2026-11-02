# Jurista — Master Developer & IDE Context Guide

**Document:** `docs/IDE_Context.md`  
**Project:** Jurista  
**Domain:** AI-Powered Indian Legal Research Assistant  
**Status:** Active Source of Truth for Developers & AI Coding Agents  
**Primary References:** All files under `docs/`, `backend/`, and `frontend/`  

---

## 1. Project Identity & Purpose

**Jurista** is a specialized, production-ready AI legal research assistant designed specifically for **Indian Law**. It bridges the gap between complex Indian statutory frameworks (Constitution, Bharatiya Nyaya Sanhita, Bharatiya Nagarik Suraksha Sanhita, Bharatiya Sakshya Adhiniyam, IPC, CrPC) and conversational accessibility for legal practitioners, researchers, students, and citizens.

The application combines:
- **Google Gemini 2.5 Flash** for rapid, high-context legal reasoning.
- **LangChain** for prompt formatting and multi-turn conversational memory.
- **Intelligent Search Routing** via DuckDuckGo for live legal developments.
- **In-Memory Document Ingestion** for grounded legal Q&A on contracts, FIRs, and petitions.
- A **Harvey-AI style React 18 SPA** with responsive split-pane navigation and dual-theme persistence.

---

## 2. Essential Commands Cheat-Sheet

### 2.1 Backend Operations (`cd backend`)
```powershell
# Create & activate virtual environment (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\activate

# Install production dependencies
pip install -r requirements.txt

# Configure environment variables
copy .env.example .env
# Edit .env and supply GEMINI_API_KEY=your_key_here

# Run development server with pre-flight checks (port 5000)
python run.py

# Run directly via main.py
python main.py

# Run automated backend test suite
python test_backend.py
```

### 2.2 Frontend Operations (`cd frontend`)
```powershell
# Install Node dependencies
npm install

# Start Vite development server with API proxy (port 3000)
npm run dev

# Run ESLint validation
npm run lint

# Compile production bundle to dist/
npm run build

# Preview production build locally
npm run preview
```

### 2.3 Diagnostic Verification
- Backend Health Probe: `curl http://localhost:5000/health` $\rightarrow$ `{"status":"healthy"}`
- Web Frontend: Open `http://localhost:3000` in browser.

---

## 3. Environment Variables Reference

Stored in `backend/.env` (never committed to version control):

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `GEMINI_API_KEY` | **Yes** | None | Google AI Studio Gemini API key |
| `GEMINI_MODEL` | No | `gemini-2.5-flash` | Gemini model name |
| `GEMINI_TEMPERATURE`| No | `0.3` | Low temperature for consistent statutory reasoning |
| `GEMINI_MAX_TOKENS` | No | `4096` | Output token generation limit |
| `PORT` | No | `5000` | Port for Flask web server |
| `FLASK_ENV` | No | `development` | Environment mode (`development` / `production`) |
| `CORS_ORIGINS` | No | `*` | Allowed CORS origins (comma-separated) |

---

## 4. API Endpoints Specification

### Base URL: `/api`

| Endpoint | Method | Payload Type | Description |
|---|---|---|---|
| `/health` | `GET` | None | System health check & Gemini connectivity check |
| `/api/chat` | `POST` | JSON (`ChatRequest`) | Standard multi-turn chat with optional document context |
| `/api/chat/intelligent`| `POST` | JSON (`ChatRequest`) | Auto-evaluates if web search is needed; synthesizes search results |
| `/api/chat/force-search`| `POST` | JSON (`ChatRequest`) | Mandatory live web search synthesis regardless of query type |
| `/api/chat/upload` | `POST` | Multipart form (`file`) | In-memory text extraction for `.pdf`, `.docx`, `.txt` |
| `/api/chat/memory` | `POST` | JSON (`MemoryRequest`)| Inspect (`get_history`) or reset (`clear`) session memory |
| `/api/search` | `POST` | JSON (`SearchRequest`)| Direct search utility with optional synthesis |

---

## 5. Architectural Guardrails & Hard Constraints

When making modifications to this codebase, **always adhere to these rules**:

1. **Free-Tier Preservation:**
   - Do NOT introduce paid services. The entire deployment must remain 100% free (Render Free + Firebase Free + Gemini Free + Supabase Free).
   - Keep memory usage under 512 MB to prevent Render out-of-memory container crashes.
2. **Zero-Disk File Retention:**
   - Never write uploaded files to the local disk. Render containers have ephemeral storage. Always read from `file.stream` directly into memory.
3. **No Uncontrolled Agent Loops:**
   - Gemini Free Tier enforces a strict **15 Requests Per Minute (RPM)** limit.
   - Never build recursive multi-agent loops that fire multiple LLM requests per user query. Use single-pass structured prompts or deterministic Python logic instead.
4. **Legal Disclaimer Requirement:**
   - All AI legal output must conclude with the mandatory educational disclaimer to prevent unauthorized practice of law allegations.
5. **Dynamic Frontend URL Resolution:**
   - Never hardcode backend URLs in React. Always consume `API_BASE_URL` from `src/lib/constants.js`.

---

## 6. Active Feature Roadmap (v2.0 Priorities)

The team has finalized four evolutionary additions for the backend. Each has an exhaustive step-by-step implementation guide:

1. **Priority 1: Semantic Caching & Persistent Chat Memory (Supabase + pgvector)**
   - *Blueprint:* [`docs/priority_1_semantic_caching_and_storage.md`](file:///D:/College/Secondary/Projects/Jurista/docs/priority_1_semantic_caching_and_storage.md)
   - Free cloud database to replace ephemeral in-memory dictionary.
   - Cosine similarity threshold $\ge 0.94$ to serve frequent statutory questions in <20ms at 0 token cost.

2. **Priority 2: Single-Pass Multi-Perspective Judicial Reasoning**
   - *Blueprint:* [`docs/priority_2_judicial_multi_perspective_reasoning.md`](file:///D:/College/Secondary/Projects/Jurista/docs/priority_2_judicial_multi_perspective_reasoning.md)
   - Chain refinement in `gemini_chain.py`: analyzes query through Prosecution, Defense, and Bench lenses in 1 single call.

3. **Priority 3: Court Jurisprudence & Indian Kanoon Grounding**
   - *Blueprint:* [`docs/priority_3_court_jurisprudence_and_kanoon.md`](file:///D:/College/Secondary/Projects/Jurista/docs/priority_3_court_jurisprudence_and_kanoon.md)
   - Pre-embedded vector store of top 500 landmark Supreme Court rulings.
   - Scoped search targeting `site:indiankanoon.org` for authentic case citations.

4. **Priority 4: Legal Knowledge Graph (GraphRAG)**
   - *Blueprint:* [`docs/priority_4_legal_knowledge_graph_rag.md`](file:///D:/College/Secondary/Projects/Jurista/docs/priority_4_legal_knowledge_graph_rag.md)
   - Relational entity mapping (Sections $\leftrightarrow$ Exceptions $\leftrightarrow$ Bail Remedies $\leftrightarrow$ Precedents) via NetworkX.

---

## 7. Troubleshooting & Diagnostics Runbook

| Symptom | Probable Cause | Resolution |
|---|---|---|
| `500 Internal Server Error` on chat | Missing or invalid `GEMINI_API_KEY` | Check `backend/.env`. Ensure key is copied without quotes or trailing spaces. |
| `CORS Error` in browser console | Origin mismatch in production | Check `CORS_ORIGINS` in backend; verify `lib/constants.js` resolves correctly. |
| File upload fails with `400` | Unsupported file extension or > 10MB | Verify file is `.pdf`, `.docx`, or `.txt` and under 10 megabytes. |
| Chat response takes 20+ seconds | Render container cold start | Expected behavior on free tier; `useConnection.js` displays non-blocking wake indicator. |
| DuckDuckGo returns empty results | Rate limit or connectivity glitch | `search_tool.py` includes automatic fallback to pure LLM answering. |
