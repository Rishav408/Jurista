# Jurista — Original Idea & Genesis of the Project

**Document:** `docs/original_idea_of_project.md`  
**Project:** Jurista (formerly NyayaAI)  
**Domain:** AI-Powered Indian Legal Research & Statutory Intelligence  
**Status:** Completed Baseline + Active Evolutionary Roadmap  
**Target Audience:** Advocates, Law Students, Legal Researchers, Judicial Aspirants, and Litigants  

This document records the original direction and proposed scope. See the [current roadmap](../README.md#roadmap) for release status and verified features.

---

## 1. Executive Summary & Genesis

The Indian legal system is one of the largest and most complex in the world, with over 50 million pending cases across various tiers of the judiciary. Legal research in India is traditionally gated behind exorbitant subscription databases (e.g., SCC Online, Manupatra) or hindered by archaic, difficult-to-navigate government repositories. Furthermore, in July 2024, the Indian Parliament enacted a historic transition by replacing century-old colonial-era penal and procedural codes with new criminal statutes:
- **Indian Penal Code (IPC, 1860)** $\rightarrow$ **Bharatiya Nyaya Sanhita (BNS, 2023)**
- **Code of Criminal Procedure (CrPC, 1973)** $\rightarrow$ **Bharatiya Nagarik Suraksha Sanhita (BNSS, 2023)**
- **Indian Evidence Act (IEA, 1872)** $\rightarrow$ **Bharatiya Sakshya Adhiniyam (BSA, 2023)**

This statutory transition created massive operational disruption across police stations, trial courts, and bar associations nationwide. Lawyers, judges, police officers, and common citizens suddenly needed to navigate concordances, re-mapped section numbers, and altered procedural requirements (such as changes in preliminary inquiries, electronic summons, and police custody durations).

**Jurista was conceived to solve this exact dual problem:**
1. **Democratize Legal Knowledge:** Enable common citizens and law students to query complex Indian statutory provisions in plain English and receive clear, structured, and legally sound explanations.
2. **Accelerate Professional Legal Research:** Provide practicing advocates with instant statutory section mapping (IPC $\leftrightarrow$ BNS), document parsing (charge-sheets, agreements, FIRs), and intelligent synthesis of real-time legal precedents.

---

## 2. Core Problem Statements

| Problem Dimension | Real-World Manifestation | Jurista's Solution |
|---|---|---|
| **High Barrier to Entry** | Legal jargon (*mens rea*, *estoppel*, *caveat emptor*) alienates non-lawyers. | Layered explanation model: direct teacher-style summary first, followed by professional statutory breakdown. |
| **The 2024 Criminal Code Shift** | Advocates and police struggled to map old FIR sections to new BNS/BNSS provisions. | Automated concordance mapping and comparative analysis between IPC and BNS. |
| **Expensive Research Tools** | Enterprise databases cost ₹30,000–₹80,000/year, inaccessible to solo practitioners and students. | Free, web-accessible assistant powered by Google Gemini and live legal web synthesis. |
| **AI Hallucination Risk** | General LLMs (ChatGPT) often hallucinate Indian section numbers or US court rulings. | Strict system persona instruction, context injection, and dual-mode intelligent search validation. |
| **Static Context Limitation** | Standard chatbots cannot evaluate private case contracts or police complaints. | Integrated document loader supporting `.pdf`, `.docx`, and `.txt` up to 10MB for grounded Q&A. |

---

## 3. The Evolutionary Journey: NyayaAI $\rightarrow$ Jurista

The project originally began under the working title **NyayaAI** (as evidenced by earlier legacy technical reports and poster drafts). 

### What Was Kept from NyayaAI:
- Commitment to **Indian Jurisprudence** as the core anchor (Constitution of India, Bare Acts, Supreme Court & High Court rulings).
- LangChain orchestration with Google Gemini as the central intelligence engine.
- Dual-target user design: Accessible enough for a citizen filing an RTI, rigorous enough for a lawyer drafting a bail petition.

### What Was Radically Re-engineered in Jurista:
1. **Frontend Architecture:** Replaced legacy prototypes with a bespoke, Harvey-AI styled dark/light single-page application built on React 18, Vite 6, Tailwind CSS 3, and Framer Motion.
2. **Intelligent Search Routing:** Moved from static LLM querying to an automated router that analyzes query intent and selectively triggers web search synthesis when recent judicial developments or amendments are queried.
3. **Session Management & UI Polish:** Introduced client-side thread management, prompt suggestion chips, source citation cards, and markdown rendering.
4. **Cloud-Native Deployment:** Decoupled architecture into Firebase Hosting (frontend) and Render Cloud WSGI Service (backend).

---

## 4. Locked Project Decisions

| Architectural Area | Locked Decision | Rationale |
|---|---|---|
| **Infrastructure Budget** | **100% Free Tiers Only** | Designed for accessibility, student projects, and zero-overhead maintenance (Firebase Hosting + Render Free Web Service + Gemini Free API). |
| **Primary Intelligence** | **Google Gemini 2.5 Flash** | Selected for legal chat, document context, and operation within the project's free-tier budget. |
| **Orchestration Layer** | **LangChain (Python)** | Standardized prompt templates, memory abstractions, and modular tool chains. |
| **Search Engine** | **DuckDuckGo Search (targeted synthesis)** | Privacy-respecting, zero-cost, requires no paid API keys (like SerpAPI or Google Custom Search). |
| **Document Ingestion** | **Temporary text extraction** (PyPDF2, python-docx) | The deployed upload flow extracts text for the active chat. It is designed around temporary processing. |
| **Tone & Ethics** | **Mandatory Legal Disclaimer** | Every response strictly reinforces educational intent and disclaims official attorney-client privilege. |

---

## 5. Evolutionary pillars

These four priorities describe the move beyond the original prototype. See the [task board](tasks.md) for current status and scope.
1. **Deployed · Reviewed FAQ caching and persistent chat history.** Supabase `pgvector` matches scoped public FAQs, and Supabase Auth supports owner-scoped history across device sessions. [Release record](priority_1_semantic_caching_and_storage.md)
2. **Live · Single-pass multi-perspective legal reasoning.** Surface relevant competing positions and a balanced synthesis in one final generation for eligible questions. [Release record](priority_2_judicial_multi_perspective_reasoning.md)
3. **Court Jurisprudence & Indian Kanoon Grounding:** Direct vector grounding on the top 500 landmark Supreme Court rulings combined with scoped Kanoon search.
4. **Legal Knowledge Graph (GraphRAG):** Relational entity network mapping sections to exceptions, precedents, and procedural remedies.
