# Jurista — Master Engineering Task Board

**Document:** `docs/tasks.md`  
**Project:** Jurista  
**Domain:** AI-Powered Indian Legal Assistant  
**Status:** Phase 1–3 Complete (Production Baseline) | Phase 4 Active (v2.0 Roadmap)  
**Primary References:** `docs/prd.md`, `docs/architecture.md`  

---

## 1. Task Board Overview & Status Legend

- `[x]` **Completed & Verified** (In active production / baseline)
- `[/]` **In Progress**
- `[ ]` **Backlog / Next Iteration**

---

## 2. Phase 1: Core Backend & LangChain Pipeline (Completed)

- [x] **TASK-B01: Environment Configuration & Python Pinning**
  - Pin Python 3.11 via `backend/.python-version` and `backend/runtime.txt`.
  - Build `config.py` with Pydantic validation for `GEMINI_API_KEY`, `PORT`, and `CORS_ORIGINS`.
- [x] **TASK-B02: LangChain Google Gemini Integration**
  - Implement `GeminiChainManager` in `gemini_chain.py` wrapping `ChatGoogleGenerativeAI`.
  - Author the comprehensive Indian Legal Assistant system prompt template.
  - Implement per-session `ConversationBufferMemory`.
- [x] **TASK-B03: In-Memory Document Ingestion Pipeline**
  - Implement `document_loader.py` supporting `.pdf`, `.docx`, and `.txt`.
  - Enforce in-memory parsing (zero disk persistence).
  - Truncate oversize documents safely to respect LLM context bounds.
- [x] **TASK-B04: Real-Time Web Search Tool**
  - Integrate `duckduckgo-search` in `search_tool.py`.
  - Implement HTML cleaning, snippet extraction, and URL structuring.
- [x] **TASK-B05: Intelligent Decision-Routing Chain**
  - Build `IntelligentSearchManager` in `intelligent_search.py`.
  - Create the LLM prompt classifier that determines `YES/NO` for live web search requirement.
  - Build the synthesis chain combining web search snippets with Gemini statutory reasoning.
- [x] **TASK-B06: RESTful API Blueprints & Validation**
  - Implement `routes.py` with `chat_bp`, `search_bp`, and `upload_bp`.
  - Validate all requests via Pydantic (`ChatRequest`, `SearchRequest`, `MemoryRequest`).
  - Add `/health` diagnostic endpoint with model availability ping.

---

## 3. Phase 2: Frontend & Professional UI/UX (Completed)

- [x] **TASK-F01: Vite 6 + React 18 Project Foundation**
  - Initialize project with React Router DOM v6 and Tailwind CSS 3.
  - Configure Vite dev proxy (`localhost:3000/api` $\rightarrow$ `localhost:5000/api`).
- [x] **TASK-F02: Harvey-AI Style Design System & Theming**
  - Implement `ThemeContext` supporting Dark and Light themes with `localStorage` persistence.
  - Build custom Tailwind color tokens (`zinc-950` dark slate and parchment light mode).
- [x] **TASK-F03: Split-Pane Chat Workspace**
  - Build `ChatArea.jsx` with full auto-scroll and markdown message stream.
  - Build `ChatSidebar.jsx` with thread search, new thread creation, and thread deletion.
  - Build `ChatInput.jsx` with expanding textarea, paperclip upload, and search toggle.
- [x] **TASK-F04: Markdown Rendering & Citation UI**
  - Integrate `react-markdown` and `remark-gfm` in `MessageBubble.jsx`.
  - Implement `SourceChips.jsx` to render verified web search citations.
  - Add one-click copy response with animated toast feedback.
- [x] **TASK-F05: Quick Action Starter Templates**
  - Build `QuickActions.jsx` and `WelcomeScreen.jsx` with pre-built prompt cards (IPC vs BNS, Bail rights, Contract review).
- [x] **TASK-F06: Multi-Thread LocalStorage State Management**
  - Implement `useThreads.js` to manage multi-turn thread arrays stored in `localStorage`.
- [x] **TASK-F07: Marketing & Informational Pages**
  - Build `HomePage.jsx` with Hero, Stats Ticker, Feature Cards, and Live Demo preview.
  - Build `AboutPage.jsx`, `FeaturesPage.jsx`, and `ContactPage.jsx`.

---

## 4. Phase 3: Deployment & Production Engineering (Completed)

- [x] **TASK-D01: Cloud Production Server Configuration**
  - Create `backend/Procfile` with Gunicorn production workers.
  - Create `backend/render.yaml` for Render Web Service deployment.
- [x] **TASK-D02: Frontend CDN Deployment**
  - Configure `firebase.json` with single-page app rewrites (`/index.html`).
  - Deploy frontend to Firebase Hosting CDN.
- [x] **TASK-D03: Dynamic Backend URL Resolution**
  - Build `frontend/src/lib/constants.js` to automatically target `localhost:5000` during local development and Render in production.
- [x] **TASK-D04: Render Cold-Start Heartbeat Monitor**
  - Build `useConnection.js` to poll `/health` and display non-blocking wake-up indicators.

---

## 5. Phase 4: The 4 Prioritized Evolutionary Enhancements (v2.0 Roadmap)

Detailed implementation blueprints are fully documented in dedicated specification files:
- **Priority 1 Specification:** [`docs/priority_1_semantic_caching_and_storage.md`](file:///D:/College/Secondary/Projects/Jurista/docs/priority_1_semantic_caching_and_storage.md)
- **Priority 2 Specification:** [`docs/priority_2_judicial_multi_perspective_reasoning.md`](file:///D:/College/Secondary/Projects/Jurista/docs/priority_2_judicial_multi_perspective_reasoning.md)
- **Priority 3 Specification:** [`docs/priority_3_court_jurisprudence_and_kanoon.md`](file:///D:/College/Secondary/Projects/Jurista/docs/priority_3_court_jurisprudence_and_kanoon.md)
- **Priority 4 Specification:** [`docs/priority_4_legal_knowledge_graph_rag.md`](file:///D:/College/Secondary/Projects/Jurista/docs/priority_4_legal_knowledge_graph_rag.md)

### Priority 1: Semantic Caching & Persistent Chat Memory
*Full guide: [`docs/priority_1_semantic_caching_and_storage.md`](file:///D:/College/Secondary/Projects/Jurista/docs/priority_1_semantic_caching_and_storage.md)*
- [x] **TASK-P1.1: Supabase Free-Tier Provisioning**
  - Apply the reviewed FAQ schema with `pgvector` and the account-owned chat tables.
- [x] **TASK-P1.2: Embedding Integration**
  - Use Gemini Embedding 2 with 768 dimensions for reviewed public FAQ matches.
- [x] **TASK-P1.3: Reviewed FAQ Cache**
  - Serve exact and semantic matches for eligible first-turn FAQs with their sources.
  - Fall back to live chat for ambiguous, contextual, and out-of-scope questions.
- [x] **TASK-P1.4: Supabase Auth and Persistent Chat History**
  - Keep guest conversations in browser storage. Save signed-in turns to owner-scoped Supabase tables.
  - Restore chat history on a second session, cascade thread deletion, and verify isolation with another account.

### Priority 2: Single-Pass Multi-Perspective Judicial Reasoning
- [ ] **TASK-P2.1: Judicial Bench Prompt Formulation**
  - Update `gemini_chain.py` prompt template to structure responses through 3 distinct lenses:
    1. *Prosecution/State Stance:* Strongest statutory violations.
    2. *Defense Rebuttal:* Exceptions, mitigating circumstances, procedural violations.
    3. *Judicial Synthesis:* Balanced conclusion with remedies and Bare Act citations.
- [ ] **TASK-P2.2: Rate-Limit Friendly Testing**
  - Verify that the multi-perspective response executes within 1 single API call without increasing token latency significantly.

### Priority 3: Court Jurisprudence & Indian Kanoon Grounding
- [ ] **TASK-P3.1: Landmark 500 Precedent Vector Store**
  - Compile structured summaries of the top 500 landmark Supreme Court rulings (Constitution, Criminal, Civil).
  - Batch-embed and store them in Supabase `pgvector` (`landmark_precedents` table).
- [ ] **TASK-P3.2: Scoped Indian Kanoon Search Integration**
  - Update `search_tool.py` to support targeted search queries: `site:indiankanoon.org {legal_topic}`.
  - Extract and structure official case citations (e.g., *AIR 2024 SC 112*).

### Priority 4: Relational Legal Knowledge Graph (GraphRAG)
- [ ] **TASK-P4.1: Statutory Entity & Relationship Modeling**
  - Define relational mappings: `Section` $\rightarrow$ `Exceptions` $\rightarrow$ `Bail Provisions` $\rightarrow$ `Landmark Precedents`.
  - Store entity-relationship tuples in Supabase or an in-memory NetworkX graph structure.
- [ ] **TASK-P4.2: Graph-Augmented Retrieval Hook**
  - When a query references a specific section (e.g., Section 103 BNS), retrieve connected nodes (e.g., Section 100 Exception 1 and Section 480 BNSS) before passing context to Gemini.
