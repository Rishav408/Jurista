# Jurista — System Architecture

**Document:** `docs/architecture.md`  
**Project:** Jurista  
**Domain:** AI-Powered Indian Legal Research Assistant  
**Status:** Completed Baseline + Target v2.0 Blueprint  
**Primary References:** `docs/prd.md`, `README.md`, `backend/routes.py`  

---

## 1. High-Level Architecture Topology

Jurista is structured as a decoupled two-tier web application consisting of a React Single-Page Application (SPA) frontend and a Python Flask REST API backend, orchestrated with LangChain and Google Gemini.

```text
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                CLIENT TIER (Browser)                                   │
│                                                                                        │
│   ┌────────────────────────────────────────────────────────────────────────────────┐   │
│   │                                React 18 SPA                                    │   │
│   │  • Vite 6 Build Tool                • Tailwind CSS 3 Design System             │   │
│   │  • React Router v6 Navigation       • Framer Motion Transitions & Animations   │   │
│   │  • Lucide React Icons               • react-markdown + GitHub Flavored CSS     │   │
│   │  • LocalStorage Session Storage     • Context API (ChatContext, ThemeContext)  │   │
│   └───────────────────────────────────────┬────────────────────────────────────────┘   │
└───────────────────────────────────────────┼────────────────────────────────────────────┘
                                            │ HTTP / JSON REST
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                              API GATEWAY & PROXY LAYER                                 │
│                                                                                        │
│   Development: Vite Dev Proxy (localhost:3000/api ──▶ localhost:5000/api)             │
│   Production:  Direct HTTPS (Firebase Hosting ──▶ Render Web Service)                  │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                BACKEND TIER (Flask 3)                                  │
│                                                                                        │
│   ┌────────────────────────────────────────────────────────────────────────────────┐   │
│   │                               Flask WSGI Engine                                │   │
│   │  • routes.py: REST Endpoints (/api/chat, /intelligent, /force-search, /upload)  │   │
│   │  • Pydantic Request Models: ChatRequest, SearchRequest, MemoryRequest          │   │
│   │  • Flask-CORS Middleware & Global Exception Handler                            │   │
│   └──────┬──────────────────────┬──────────────────────┬───────────────────┬───────┘   │
│          │                      │                      │                   │           │
│          ▼                      ▼                      ▼                   ▼           │
│   ┌───────────────┐     ┌───────────────┐     ┌────────────────┐    ┌──────────────┐   │
│   │ gemini_chain  │     │ intelligent_  │     │  search_tool   │    │  document_   │   │
│   │    .py        │     │  search.py    │     │      .py       │    │  loader.py   │   │
│   │               │     │               │     │                │    │              │   │
│   │ LangChain LLM │     │ Decision Tree │     │ DuckDuckGo     │    │ PyPDF2       │   │
│   │ Conversation  │     │ Synthesis     │     │ Scraper        │    │ python-docx  │   │
│   │ Memory Buffer │     │ Chain         │     │ Result Parser  │    │ BeautifulSoup│   │
│   └──────┬────────┘     └───────┬───────┘     └────────┬───────┘    └──────┬───────┘   │
└──────────┼──────────────────────┼──────────────────────┼───────────────────┼───────────┘
           │                      │                      │                   │
           ▼                      ▼                      ▼                   │
┌────────────────────────────────────────────────────────────────────────┐   │
│                         EXTERNAL SERVICES LAYER                        │   │
│                                                                        │   │
│   ┌────────────────────────────────┐    ┌──────────────────────────┐   │   │
│   │     Google Gemini 2.5 Flash    │    │    DuckDuckGo Search     │   │   │
│   │     • ChatCompletions API      │    │    • Live HTML / API     │   │   │
│   │     • In-context Grounding     │    │    • Legal Web Scraper   │   │   │
│   └────────────────────────────────┘    └──────────────────────────┘   │   │
└────────────────────────────────────────────────────────────────────────┘   │
                                                                             │
                                                                             ▼
                                                                     Uploaded Files
                                                                  (In-memory buffer)
```

---

## 2. Frontend Architectural Details

### 2.1 State Management & Context Architecture
The frontend avoids heavy external state libraries (e.g. Redux) in favor of lightweight, native React Contexts and custom hooks:
- **`ThemeContext` / `useTheme`**: Persists system or user-toggled `light`/`dark` mode in browser `localStorage`.
- **`ChatContext` / `useChat`**: Holds active messages, current loading status, streaming states, attached document metadata, search toggle state, and active session ID.
- **`useThreads`**: Manages the collection of chat threads (create, rename, delete, switch) stored in `localStorage` key `jurista_chat_threads`.
- **`useConnection`**: Periodically checks `/health` endpoint to reflect backend readiness and Render wake-up states.

### 2.2 Component Hierarchy
```text
App.jsx (React Router v6)
 ├── PageLayout
 │    ├── Navbar (Logo, Navlinks, ThemeToggle, MobileDrawer)
 │    └── Footer (Branding, Legal Disclaimer, Github link)
 └── Routes:
      ├── HomePage (Hero, FeatureCards, StatsTicker, HowItWorks, LiveDemo)
      ├── ChatPage
      │    ├── ChatSidebar (ThreadList, NewThreadButton, SearchBar)
      │    └── ChatArea
      │         ├── WelcomeScreen (QuickAction chips, legal prompt guides)
      │         ├── MessageList (MessageBubble, MarkdownRenderer, SourceChips)
      │         ├── TypingIndicator
      │         └── ChatInput (Textarea, FileUpload, ForceSearchToggle, SendBtn)
      ├── AboutPage (AboutHero, ProblemSection, SolutionSection, Roadmap, Team)
      ├── FeaturesPage (SlideDeck, FeatureSlides, CTASlide)
      └── ContactPage (ContactForm, ContactInfo, FAQ)
```

---

## 3. Backend Architectural Details

### 3.1 RESTful Routing Layer (`routes.py`)
Flask organizes API endpoints via `Blueprint` modules:
- **`chat_bp`**: Handles conversational turns (`/api/chat`, `/api/chat/intelligent`, `/api/chat/force-search`, `/api/chat/memory`).
- **`search_bp`**: Direct search and multi-query endpoints (`/api/search`, `/api/search/multi`).
- **`upload_bp`**: Multipart document handling (`/api/chat/upload`).

Each endpoint validates incoming payloads using **Pydantic models**:
- Strict type checking on `query: str`, `session_id: Optional[str]`, `context: Optional[str]`.
- Automatic return of HTTP 400 Bad Request with descriptive JSON error payloads on validation failure.

### 3.2 LangChain & Gemini Pipeline (`gemini_chain.py`)
- **LLM Engine**: `ChatGoogleGenerativeAI` configured with model `gemini-2.5-flash`, temperature `0.3`, and `max_tokens=4096`.
- **System Persona**: Injected via a specialized `PromptTemplate` establishing Jurista's role as a senior Indian Legal Assistant, mandating structured prose, statutory citations, and an educational disclaimer.
- **Session Memory**: Uses LangChain's `ConversationBufferMemory(return_messages=True)` mapped to individual `session_id`s in a server-side dictionary cache.

### 3.3 Intelligent Routing & Synthesis Engine (`intelligent_search.py`)
Jurista does not blindly query the web for every question (which wastes latency and causes rate limits). Instead, it implements a **two-step decision tree**:
1. **Decision Gate**: The user's query is analyzed by a fast evaluator chain with prompt instructions categorizing the query:
   - *Search Required:* Recent amendments, ongoing trials, new judgments post-2023, evolving regulations.
   - *Search Not Required:* Static statutory provisions (e.g., Article 21, IPC Section 300, Indian Contract Act Section 10).
2. **Synthesis Gate**: If search is required (or if forced by user), `search_tool.py` retrieves DuckDuckGo results, formats them into a curated context block, and passes them to Gemini's synthesis chain.

### 3.4 In-Memory Document Parser (`document_loader.py`)
- Supports `.pdf` (PyPDF2), `.docx` (python-docx), and `.txt`.
- Extracts clean text, removes non-printable unicode artifacts, and enforces character bounds to prevent context window overflow.
- **Zero-Disk Retention:** Files are parsed from byte streams in RAM and never written to permanent disk storage, preserving privacy and adhering to Render ephemeral container limitations.

---

## 4. Deployment Topology

```text
                                  ┌─────────────────────────────┐
                                  │      User Browser           │
                                  └──────────────┬──────────────┘
                                                 │
                        ┌────────────────────────┴────────────────────────┐
                        │                                                 │
                        ▼                                                 ▼
             [Firebase Hosting CDN]                             [Render Free Web Service]
             • Global edge points                               • Flask 3 + Gunicorn 21
             • Serves static React bundle                       • 512MB RAM container
             • /index.html fallback for SPA                     • Ephemeral filesystem
                        │                                                 │
                        └───────────────── Direct REST ───────────────────┘
```

---

## 5. Target v2.0 Architecture (Upcoming Blueprint)

```mermaid
flowchart TD
    Client[React Frontend] -->|HTTP Request| APIGateway[Flask REST Gateway]
    
    subgraph Priority 1: Persistent Cache Layer
        APIGateway --> CacheCheck{Semantic Cache Hit?}
        CacheCheck -->|Similarity >= 0.94| CachedResponse[Return Supabase Cache <20ms]
        CacheCheck -->|Cache Miss| LLMOrchestrator[Orchestration Engine]
    end

    subgraph Priority 2 & 3: Retrieval & Reasoning
        LLMOrchestrator --> KanoonSearch[Indian Kanoon & Landmark Cases]
        LLMOrchestrator --> MultiPerspective[Single-Pass Judicial Bench Prompt]
    end

    subgraph Priority 4: Relational Knowledge
        LLMOrchestrator --> GraphRAG[Legal Knowledge Graph: Statutes <-> Exceptions]
    end

    KanoonSearch & MultiPerspective & GraphRAG --> Generator[Gemini 2.5 Flash]
    Generator --> DBWrite[Write to Supabase pgvector & History]
    DBWrite --> Client
```
