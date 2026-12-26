# Jurista — Features Catalogue & Capabilities

**Document:** `docs/features.md`  
**Project:** Jurista  
**Domain:** AI-Powered Indian Legal Assistant  
**Status** The production baseline, Priorities 1 and 2, and the Priority 3 landmark catalog are live. The authenticated Indian Kanoon check is pending.

**Primary References:** `docs/prd.md`, `frontend/src/components/chat/`, `backend/routes.py`  

---

## 1. Feature Matrix & Maturity Status

| Feature ID | Feature Name | Layer | Status | Primary Component / Module |
|---|---|---|---|---|
| **FEAT-01** | Multi-Turn Legal Chat | Full-stack | **Production** | `ChatArea.jsx`, `gemini_chain.py` |
| **FEAT-02** | Intelligent Search Router | Backend | **Production** | `intelligent_search.py`, `search_tool.py` |
| **FEAT-03** | Force-Search Toggle | Full-stack | **Production** | `ChatInput.jsx`, `/api/chat/force-search` |
| **FEAT-04** | Document Upload and Extraction | Full-stack | **Production** | `document_loader.py`, `/api/chat/upload` |
| **FEAT-05** | Guest Thread Management | Frontend | **Production** | `useThreads.js`, `ChatSidebar.jsx` |
| **FEAT-06** | Quick Action Templates | Frontend | **Production** | `QuickActions.jsx`, `WelcomeScreen.jsx` |
| **FEAT-07** | Dual Theming (Dark/Light) | Frontend | **Production** | `ThemeContext.jsx`, `Navbar.jsx` |
| **FEAT-08** | Real-Time Source Chips | Full-stack | **Production** | `SourceChips.jsx`, `search_tool.py` |
| **FEAT-09** | Backend Health Heartbeat | Full-stack | **Production** | `useConnection.js`, `main.py (/health)` |
| **FEAT-10** | Reviewed FAQ Cache | Backend | **Production (P1)** | `faq_cache.py`, Supabase `pgvector` |
| **FEAT-11** | Single-Pass Multi-Perspective Reasoning | Backend | **Production (P2)** | `gemini_chain.py`, `intelligent_search.py` |
| **FEAT-12** | Court Precedent Lookup | Full-stack | **Catalog live (P3)** · Indian Kanoon verification pending | `precedents.py`, `indian_kanoon.py`, Supabase `pgvector` |
| **FEAT-13** | Legal Knowledge Graph | Backend | *Planned (P4)* | Relational Graph traversal engine |
| **FEAT-14** | Account Sign-in and Saved History | Full-stack | **Production (P1)** | Supabase Auth, `useCloudThreads.js`, `/api/chat/saved` |

---

## 2. In-Depth Feature Breakdown

### FEAT-01: Conversational Legal Engine
- **Core Function:** Conducts sophisticated legal dialogs grounded strictly in Indian law (Constitutional, Penal, Civil, Commercial, and Procedural).
- **Dual Explanation Model:**
  1. *Executive Summary:* Direct, teacher-like explanation for non-lawyers.
  2. *Statutory Foundation:* Detailed citations to Bare Acts, relevant sections, ingredients of offenses, and exceptions for legal practitioners.
- **Session Memory:** Guest sessions use temporary LangChain context. Signed-in chats load recent messages from the owner's saved thread.

### FEAT-02: Intelligent Search Routing
- **Core Function:** Dynamically determines whether a legal query requires live web search or can be answered reliably from Gemini's training knowledge.
- **Decision Criteria:** The routing prompt considers recent judgments, ongoing litigation, and time-sensitive developments.
- **Retrieval and synthesis** Named central Acts use India Code. DuckDuckGo and Yahoo provide general web fallback. The final Gemini answer uses available excerpts and the workspace exposes their links as source chips.

### FEAT-03: Force-Search Manual Override
- **Core Function:** Gives the user total control over search behavior.
- **UI Trigger:** A prominent search toggle icon inside `ChatInput.jsx`.
- **Backend Flow:** Bypasses the search decision gate. Guest chat uses `/api/chat/force-search` and saved chat uses `force_search` mode. The assistant can fall back if search fails.

### FEAT-04: Document Analysis
- **Supported Formats:** The workspace accepts `.pdf`, `.docx`, and `.txt` files up to **10 MB**.
- **Processing:** The API uses a temporary file for extraction and attempts cleanup afterward. It returns extracted text to the workspace.
- **Context Injection:** While a document is attached, the composer sends extracted text to guest or saved document chat as context. Examples include:
  - *"Summarize the liability obligations in clause 14."*
  - *"Does this FIR establish the ingredients of Section 420 IPC?"*
  - *"Are there any unilateral termination clauses in this agreement?"*

### FEAT-05: Thread Management & Local Persistence
- **Capabilities:**
  - Create new research threads with unique IDs.
  - Automatically title threads based on the user's opening prompt.
  - Rename threads inline.
  - Delete threads with instant state cleanup.
- **Persistence:** Guest threads are saved in browser storage under `jurista_threads`. They return in the same browser after a refresh or signing out of an account.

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

### FEAT-10: Reviewed FAQ Cache

Eligible standalone first-turn questions about Articles 14 and 21 can reuse curated answers with official sources. Exact matches use the catalog directly. Paraphrases use Gemini Embedding 2 and Supabase `pgvector`. [Scope and release checks](priority_1_semantic_caching_and_storage.md)

### FEAT-11 · Single-pass multi-perspective reasoning

Eligible disputes receive a direct answer, the relevant positions, and a synthesis that describes how the facts could change the outcome. For search-backed questions, retrieval precedes the single final generation. Signed-in turns preserve the resulting source links. [Priority 2 release and coverage](priority_2_judicial_multi_perspective_reasoning.md)

### FEAT-12 · Court precedent lookup

Chat can retrieve 56 reviewed Supreme Court judgments by case name, citation, or topic. The answer and source chips link directly to the judgment. The authenticated Indian Kanoon fallback is deployed and awaits API approval and live verification. [Priority 3 checkpoint](priority_3_court_jurisprudence_and_kanoon.md)

### FEAT-14: Account Sign-in and Saved History

Existing or provisioned accounts can sign in, restore chats and citations across devices, and rename or delete owned threads. The account workspace is separate from browser-local guest history. Database policies enforce ownership. [Memory and isolation](memory.md)
