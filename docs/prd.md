# Jurista — Product Requirements Document (PRD)

**Document:** `docs/prd.md`  
**Project:** Jurista  
**Domain:** AI-Powered Indian Legal Assistant  
**Status** The baseline, Priorities 1 and 2, and the landmark catalog in Priority 3 are live. The authenticated Indian Kanoon production check is pending.

**Primary References:** `docs/original_idea_of_project.md`, `README.md`  

---

## 1. Product Overview & Vision

Jurista is an AI-powered legal assistant specialized in **Indian Law**. It bridges the divide between archaic, high-friction legal research and intuitive conversational AI. 

The platform allows users to:
1. Conduct multi-turn conversational queries on Indian statutory law (Constitution, IPC/BNS, CrPC/BNSS, IEA/BSA, Cyber Law, Labor Law, Corporate Law).
2. Upload legal documents (FIRs, charge-sheets, contracts, plaints, notices) and conduct grounded contextual analysis.
3. Automatically leverage real-time web search for recent amendments, evolving case laws, and High Court / Supreme Court orders.
4. Seamlessly transition between layperson explanations and professional jurisprudential breakdowns.

---

## 2. Target User Personas

```text
┌────────────────────────────────────────────────────────────────────────┐
│                        TARGET USER PERSONAS                            │
├────────────────────┬────────────────────┬──────────────────────────────┤
│ 1. The Citizen     │ 2. The Law Student │ 3. The Practicing Advocate   │
│                    │                    │                              │
│ Needs plain-text   │ Needs conceptual   │ Needs statutory section      │
│ understanding of   │ clarity, case      │ numbers, BNS/BNSS cross-     │
│ legal rights, FIR  │ briefs, historical │ references, and contract     │
│ procedures, and    │ precedents, and    │ clause vulnerability         │
│ consumer remedies. │ doctrinal debates. │ analysis in minutes.         │
└────────────────────┴────────────────────┴──────────────────────────────┘
```

### Persona 1: Common Citizen / Litigant
- **Goal:** Understand a legal notice received, check tenant/landlord rights, or learn bail procedure.
- **Pain Point:** Intimidated by Latin maxims and complex Bare Act language.
- **Jurista Solution:** Two-stage answers starting with high-clarity summaries before statutory details.

### Persona 2: Law Student / Judicial Aspirant
- **Goal:** Prepare case summaries, explore comparative provisions between IPC and BNS, understand constitutional doctrines (*Basic Structure*, *Pith and Substance*).
- **Pain Point:** Time-consuming manual cross-referencing across outdated textbooks and uncurated websites.
- **Jurista Solution:** Direct citations to authoritative Indian landmark judgments and statutory sections.

### Persona 3: Practicing Advocate / Legal Consultant
- **Goal:** Rapidly review an uploaded 20-page agreement for non-standard indemnity or arbitration clauses; verify if a section in an FIR has been renamed under BNS.
- **Pain Point:** Need fast document text extraction without uploading client data to insecure, unvetted public portals.
- **Jurista Solution:** In-memory stream parsing, contextual document chat, and instant concordance mapping.

---

## 3. Functional Requirements

### FR-1: Conversational Legal Chat
- **FR-1.1:** The system shall maintain multi-turn context within a conversation session using a unique `session_id`.
- **FR-1.2:** The assistant shall adopt the defined **Jurista Legal Expert Persona**: polite, authoritative, objective, structured, and educational.
- **FR-1.3:** Every response must end with a standard legal disclaimer confirming that the answer does not constitute attorney-client legal advice.
- **FR-1.4:** Responses shall be rendered in full GitHub-flavored Markdown (bold, headings, bullet points, blockquotes, code blocks).

### FR-2: Document Context Ingestion (RAG Baseline)
- **FR-2.1:** Users can upload `.pdf`, `.docx`, and `.txt` files up to **10 MB**.
- **FR-2.2:** The backend extracts text for chat context and cleans up temporary upload files. Raw extracted context remains outside persistent chat storage.
- **FR-2.3:** Subsequent chat queries in the session must ground responses primarily in the uploaded document text.
- **FR-2.4:** The UI must display an attached document pill with a remove button and text truncation warning if the document exceeds processing limits.

### FR-3: Intelligent Search & Force Search
- **FR-3.1:** The backend shall host a decision-routing chain that analyzes queries for temporal sensitivity (e.g., "latest Supreme Court ruling 2025", "recent amendment", "current case status").
- **FR-3.2:** When the query needs live evidence, the system searches for relevant sources and exposes their links. It uses India Code for named central Acts and general web search as a fallback.
- **FR-3.3:** The frontend shall provide a manual **"Force Search"** toggle allowing users to override automatic routing and mandate live search on any query.
- **FR-3.4:** Retrieved web sources must be returned to the frontend as structured chips showing title, snippet, and URL.

### FR-4: Thread Management & Session UX
- **FR-4.1:** Users can create multiple parallel chat threads.
- **FR-4.2:** Guest threads persist in the current browser across refreshes. Signed-in threads restore on another device using the same account.
- **FR-4.3:** Users can rename, switch between, and delete chat threads.
- **FR-4.4:** The UI shall display a responsive sidebar (collapsible on desktop, off-canvas drawer on mobile devices).
- **FR-4.5:** Access to signed-in history is scoped to the owner. Deletion removes the thread and its messages, and signing in keeps guest history separate.

### FR-5: Legal Action Chips & Quick Prompts
- **FR-5.1:** Empty chat sessions shall present curated starter cards:
  - *"Explain Article 21 rights during police detention"*
  - *"Compare IPC Section 420 with BNS Section 318"*
  - *"Analyze this employment agreement for restrictive covenants"*
  - *"Summarize landmark judgments on digital privacy in India"*
- **FR-5.2:** Clicking a chip populates the input field or auto-submits the query.

### FR-6: Visual System & Theming
- **FR-6.1:** System shall provide full **Dark / Light theme** toggling.
- **FR-6.2:** Theme selection must persist across sessions via `localStorage`.

### FR-7: Reviewed FAQ answers

Eligible first-turn public FAQ questions can reuse a reviewed answer and source citation. Scope, expiry, and model version checks apply before reuse. Other turns follow the normal chat path.

---

## 4. Non-Functional Requirements

| Metric | Target Specification | Current Status |
|---|---|---|
| **Cost budget** | Operate within the selected free plans | Firebase, Render, Gemini, and Supabase are used for the deployed baseline. |
| **Latency** | Measure warm standard, search, and cache paths separately | Priority 1 validated the cache path. Cold starts and provider latency vary. |
| **File upload** | Up to 10 MB per file in the workspace | The browser enforces the workspace limit. |
| **Responsive layout** | Support mobile and desktop workspace navigation | React and Tailwind implement the layout and sidebar. |
| **Privacy** | Account-scoped history and temporary document processing | Supabase policies protect saved chats. The upload route uses temporary files during extraction. |
| **Browser support** | Current evergreen browsers | Validate representative browser paths during releases. |

---

## 5. API Data Contracts

### POST `/api/chat`
Standard conversation endpoint with optional uploaded document context.
- **Request:**
  ```json
  {
    "query": "What are the essential elements of cheating?",
    "session_id": "thread-179362",
    "context": "Optional extracted document text..."
  }
  ```
- **Response:**
  ```json
  {
    "success": true,
    "data": {
      "response": "Under Indian Law, cheating is defined...",
      "session_id": "thread-179362"
    }
  }
  ```

### POST `/api/chat/intelligent`
Auto-evaluates whether web search is needed before generating the response.
- **Response:**
  ```json
  {
    "success": true,
    "data": {
      "response": "According to the latest Supreme Court decision...",
      "search_used": true,
      "sources": [
        {"title": "LiveLaw Report", "url": "https://..."}
      ],
      "session_id": "thread-179362"
    }
  }
  ```

### POST `/api/chat/upload`
Accepts `multipart/form-data` with `file`.
- **Response:**
  ```json
  {
    "success": true,
    "data": {
      "filename": "chargesheet.pdf",
      "text": "Extracted text content...",
      "truncated": false
    }
  }
  ```

### POST `/api/chat/saved`

Requires a Supabase bearer token and an owned `thread_id`. The body includes a retry-stable `turn_id`, `query`, and optional chat mode and document context. The response contains the saved assistant message and metadata. See the [backend API reference](../backend/README.md#api-reference) for the full route contract.

---

## 6. Next-Generation Roadmap (v2.0)

1. **Deployed** · [Reviewed FAQ caching and owner-scoped chat history](priority_1_semantic_caching_and_storage.md).
2. **Live** · [Single-pass multi-perspective reasoning](priority_2_judicial_multi_perspective_reasoning.md) for suitable legal questions, with official India Code citations and persistent source metadata.
3. **Catalog live** · [Court precedent retrieval](priority_3_court_jurisprudence_and_kanoon.md) links to 56 reviewed Supreme Court judgments. The deployed Indian Kanoon fallback awaits API approval and production verification.
4. **Legal Knowledge Graph (GraphRAG):** Entity-relationship linking between statutes, exceptions, and bail rules.
