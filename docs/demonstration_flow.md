# Jurista — Demonstration Flow & Evaluator Walkthrough Script

**Document:** `docs/demonstration_flow.md`  
**Project:** Jurista  
**Domain:** AI-Powered Indian Legal Assistant  
**Status:** Validated Demonstration Script for Viva / Hackathons / Academic Demos  
**Primary References:** `frontend/src/pages/ChatPage.jsx`, `backend/routes.py`  

---

## 1. Demonstration Objective

The objective of this walkthrough is to demonstrate how **Jurista** serves both as an accessible legal explainer for citizens and as an advanced statutory research assistant for legal professionals, highlighting:
1. Multi-turn legal reasoning with context retention.
2. The 2024 Indian Criminal Law transition (IPC $\rightarrow$ BNS).
3. Document analysis without server-side file persistence.
4. Intelligent routing between static LLM knowledge and real-time legal web search.
5. Persistent thread management and responsive professional UI.

---

## 2. Pre-Demo Checklist

| Step | Action | Expected State |
|---|---|---|
| **1. Backend Health** | Open `http://localhost:5000/health` (or deployed Render URL `/health`) | `{"status": "healthy"}` |
| **2. Frontend Dev Server** | Run `npm run dev` in `frontend/` | Running on `http://localhost:3000` |
| **3. API Key Active** | Verify `GEMINI_API_KEY` in `backend/.env` | Valid Google Gemini key |
| **4. Test Document Ready** | Have a sample PDF/DOCX (e.g., an agreement or sample FIR) on desktop | $\le 10$ MB |

---

## 3. Step-by-Step Walkthrough Script

### Act 1: The Landing Page & Professional Presentation (1 minute)
1. **Show Landing Page (`http://localhost:3000`)**:
   - Highlight the clean typography and Harvey-AI style aesthetic.
   - Point out the **Stats Ticker** and **How It Works** section.
   - Toggle **Dark Mode / Light Mode** in the top navbar to show instant persistence.
2. **Click "Start Legal Research"**:
   - Smooth transition into the core split-pane chat interface (`/chat`).

---

### Act 2: Citizen Scenario — Plain-Language Legal Explanation (2 minutes)
**Prompt to Enter:**
> *"What are my fundamental rights if I am detained by the police without an FIR in India?"*

**What to Highlight to Evaluators:**
- **Teacher-First Clarity:** The answer begins with a clear 2-sentence direct answer.
- **Constitutional Grounding:** Cites **Article 21** (Right to Life and Personal Liberty) and **Article 22(1) & 22(2)** (Right to be informed of grounds of arrest and produced before a magistrate within 24 hours).
- **Procedural Safeguards:** Cites landmark Supreme Court guidelines in ***D.K. Basu v. State of West Bengal*** (memo of arrest, right to inform a relative, medical examination).
- **Legal Disclaimer:** Scroll to the bottom to show the automated legal disclaimer.

---

### Act 3: Advocate Scenario — 2024 Criminal Law Transition (IPC $\leftrightarrow$ BNS) (2 minutes)
**Prompt to Enter:**
> *"My client is accused of cheating in a business transaction. Compare Section 420 IPC with the new provisions of the Bharatiya Nyaya Sanhita (BNS)."*

**What to Highlight to Evaluators:**
- **Section Concordance:** Explains that cheating (formerly Section 420 IPC) is now codified under **Section 318 BNS (2023)**.
- **Sub-Section Nuance:** Highlights that Section 318(4) BNS covers aggravated cheating with up to 7 years imprisonment and fine.
- **Procedural Transition:** Mentions that if the alleged offense occurred before July 1, 2024, IPC applies; if on or after July 1, 2024, BNS applies.

---

### Act 4: Document Analysis — In-Memory Grounded Q&A (2 minutes)
1. **Attach File:** Click the paperclip icon (📎) in `ChatInput`. Select a sample PDF (e.g., an employment or NDA contract).
2. **Observe UI Feedback:** A pill appears above the input showing the filename, byte size, and an animated green checkmark.
3. **Prompt to Enter:**
   > *"Analyze this document. Are there any clauses that violate Section 27 of the Indian Contract Act regarding restraint of trade?"*
4. **What to Highlight to Evaluators:**
   - **In-Memory Parsing:** Emphasize that the document was parsed directly in RAM using `PyPDF2` without saving any client data to the server disk.
   - **Contextual Grounding:** The LLM quotes the specific clause numbers directly from the uploaded file and evaluates their enforceability under Indian law.

---

### Act 5: Real-Time Legal Search & Source Grounding (2 minutes)
1. **Trigger Intelligent Search:**
   **Prompt:**
   > *"What did the Supreme Court recently decide regarding digital evidence certificate requirements under Section 65B vs Section 63 BSA?"*
2. **Force-Search Toggle Demonstration:**
   - Enable the **Search Toggle** button inside the chat input (turns amber/active).
   - Show how the backend bypasses the static model and executes live web search synthesis.
3. **What to Highlight to Evaluators:**
   - The UI displays **Source Chips** (e.g., LiveLaw, Bar and Bench).
   - Clicking a chip shows the citation reference snippet and verifies that the model did not hallucinate recent judgments.

---

### Act 6: Thread Management & Resilience (1 minute)
1. **New Thread:** Click `+ New Research` in the left sidebar.
2. **Thread History:** Show multiple distinct threads titled automatically by their opening question.
3. **Persistence Proof:** Refresh the browser completely (`F5`).
   - The active thread, chat history, and theme remain intact, proving client-side state resilience.

---

## 4. Evaluator Q&A Defense & Common Questions

### Q1: "How do you prevent the AI from hallucinating fake Supreme Court cases?"
*Answer:* 
> *"We use three guardrails: First, our system prompt explicitly forbids inventing case citations. Second, for queries requiring recent case law, our intelligent routing layer queries DuckDuckGo for live legal reporting and injects actual verified articles as context. Third, in our v2.0 roadmap, we are adding a direct citation validator against the Indian Kanoon database."*

### Q2: "Why use Flask instead of FastAPI or Django?"
*Answer:* 
> *"Our production deployment runs on Render's 512MB free tier container. Django introduces heavy ORM overhead, while Flask gives us a sub-40MB base memory footprint, leaving maximum RAM available for parsing 10MB PDF documents in-memory and running LangChain chains without triggering out-of-memory container crashes."*

### Q3: "What happens if two people ask the exact same legal question?"
*Answer:* 
> *"Currently, both calls hit the Gemini API. However, in our prioritized Phase 2 roadmap, we are introducing **Semantic Caching via Supabase `pgvector`**, which will detect cosine similarity $\ge 0.94$ and serve the cached answer in less than 20 milliseconds at zero API token cost."*
