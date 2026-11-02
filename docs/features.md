# Jurista — Features Catalogue & Capabilities

**Document:** `docs/features.md`  
**Project:** Jurista  
**Domain:** AI-Powered Indian Legal Assistant  
**Status:** Completed Baseline + Roadmap Specification  
**Primary References:** `docs/prd.md`, `frontend/src/components/chat/`, `backend/routes.py`  

---

## 1. Feature Matrix & Maturity Status

| Feature ID | Feature Name | Layer | Status | Primary Component / Module |
|---|---|---|---|---|
| **FEAT-01** | Multi-Turn Legal Chat | Full-stack | **Production** | `ChatArea.jsx`, `gemini_chain.py` |
| **FEAT-02** | Intelligent Search Router | Backend | **Production** | `intelligent_search.py`, `search_tool.py` |
| **FEAT-03** | Force-Search Toggle | Full-stack | **Production** | `ChatInput.jsx`, `/api/chat/force-search` |
| **FEAT-04** | In-Memory Document Upload | Full-stack | **Production** | `document_loader.py`, `/api/chat/upload` |
| **FEAT-05** | Thread Management | Frontend | **Production** | `useThreads.js`, `ChatSidebar.jsx` |
| **FEAT-06** | Quick Action Templates | Frontend | **Production** | `QuickActions.jsx`, `WelcomeScreen.jsx` |
| **FEAT-07** | Dual Theming (Dark/Light) | Frontend | **Production** | `ThemeContext.jsx`, `Navbar.jsx` |
| **FEAT-08** | Real-Time Source Chips | Full-stack | **Production** | `SourceChips.jsx`, `search_tool.py` |
| **FEAT-09** | Backend Health Heartbeat | Full-stack | **Production** | `useConnection.js`, `main.py (/health)` |
| **FEAT-10** | Semantic Caching | Backend | *Planned (P1)* | `Supabase + pgvector` |
| **FEAT-11** | Judicial Multi-Perspective | Backend | *Planned (P2)* | `gemini_chain.py` |
| **FEAT-12** | Indian Kanoon Precedents | Backend | *Planned (P3)* | `search_tool.py`, `pgvector` |
| **FEAT-13** | Legal Knowledge Graph | Backend | *Planned (P4)* | Relational Graph traversal engine |

---

## 2. In-Depth Feature Breakdown

### FEAT-01: Conversational Legal Engine
- **Core Function:** Conducts sophisticated legal dialogs grounded strictly in Indian law (Constitutional, Penal, Civil, Commercial, and Procedural).
- **Dual Explanation Model:**
  1. *Executive Summary:* Direct, teacher-like explanation for non-lawyers.
  2. *Statutory Foundation:* Detailed citations to Bare Acts, relevant sections, ingredients of offenses, and exceptions for legal practitioners.
- **Session Memory:** Retains multi-turn conversation context using LangChain `ConversationBufferMemory` keyed to a unique `session_id`.

### FEAT-02: Intelligent Search Routing
- **Core Function:** Dynamically determines whether a legal query requires live web search or can be answered reliably from Gemini's training knowledge.
- **Decision Criteria:** Queries involving recent judgments (2024–2026), ongoing litigation, newly notified rules, or time-sensitive legal developments automatically route to web search.
- **Synthesis:** Scrapes top DuckDuckGo search results, strips irrelevant HTML, passes the search snippets into Gemini's synthesis chain, and produces an integrated response with citations.

### FEAT-03: Force-Search Manual Override
- **Core Function:** Gives the user total control over search behavior.
- **UI Trigger:** A prominent search toggle icon inside `ChatInput.jsx`.
- **Backend Flow:** Bypasses the decision gate and routes directly to `/api/chat/force-search`, guaranteeing that real-time web results are fetched and synthesized.

### FEAT-04: In-Memory Document Analysis (RAG Baseline)
- **Supported Formats:** `.pdf`, `.docx`, and `.txt` files up to **10 MB**.
- **Security & Privacy:** Documents are streamed into memory, parsed with `PyPDF2` / `python-docx`, and returned as sanitized text to the frontend. No customer document is saved to disk or permanent storage.
- **Context Injection:** When a document is attached, subsequent queries pass the document text as context to `/api/chat`, allowing users to ask:
  - *"Summarize the liability obligations in clause 14."*
  - *"Does this FIR establish the ingredients of Section 420 IPC?"*
  - *"Are there any unilateral termination clauses in this agreement?"*

### FEAT-05: Thread Management & Local Persistence
- **Capabilities:**
  - Create new research threads with unique IDs.
  - Automatically title threads based on the user's opening prompt.
  - Rename threads inline.
  - Delete threads with instant state cleanup.
- **Persistence:** Saved in `localStorage` under `jurista_chat_threads`, ensuring that refreshing or closing the browser preserves the user's entire legal research history.

### FEAT-06: Legal Action Chips & Quick Prompts
Curated pre-built prompt templates designed for high-frequency legal workflows:
- **Statutory Comparison:** *"Compare Section 302 IPC with Section 103 BNS."*
- **Constitutional Rights:** *"What are my legal protections during police arrest under Article 22?"*
- **Contract Risk Analysis:** *"Analyze the uploaded agreement for non-compete validity in India."*
- **Procedural Steps:** *"What is the step-by-step procedure to file a Consumer Court complaint?"*

### FEAT-07: Light & Dark Theme System
- Complete dark mode palette optimized for night reading and document review.
- Crisp light mode styled after clean legal parchment.
- System preference auto-detection with persistent manual toggle.

### FEAT-08: Real-Time Source Chips & Citation Grounding
- Whenever web search is synthesized, extracted sources are structured into clickable citation pills below the message.
- Shows publishing source (e.g., LiveLaw, Bar and Bench, Supreme Court Observer) and opens clean outbound links.

### FEAT-09: Connection Heartbeat & Render Wake-Up Handling
- Render free tier spins down idle instances. Jurista’s `useConnection.js` hook monitors `/health`.
- The UI reflects connection state dynamically: displays a subtle wake-up banner while the server container boots, preventing silent request drops.
