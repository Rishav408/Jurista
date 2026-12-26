# Jurista — Codebase Directory & Folder Structure

**Document:** `docs/folder_structure.md`  
**Project:** Jurista  
**Domain:** AI-Powered Indian Legal Assistant  
**Status:** Completed Baseline + Cleaned Documentation Structure  
**Primary References:** Root directory, `backend/`, `frontend/`, `docs/`  

---

## 1. High-Level Workspace Architecture

The workspace is organized into a clean, decoupled full-stack layout:

```text
Jurista/
├── .firebase/                  # Firebase hosting configuration cache
├── .firebaserc                 # Firebase project mapping configuration
├── .gitignore                  # Git tracking exclusion rules
├── firebase.json               # Firebase static hosting deployment configuration
├── README.md                   # Primary project overview, setup, and run instructions
├── requirements.txt            # Root-level requirements reference
├── test_connection.html        # Quick standalone diagnostic client
│
├── docs/                       # Comprehensive project documentation suite (active source of truth)
│   ├── Documentation-old/      # Archived legacy documentation & NyayaAI artifacts (PPTX, DOCX, PDFs)
│   │   ├── Images/             # Legacy architectural diagrams and posters
│   │   ├── NyayaAI_Technical_Report.md
│   │   ├── NyayaAI_System_Architecture.md
│   │   └── ... (legacy DOCX and PPTX files)
│   │
│   ├── architecture.md         # End-to-end system architecture & topology
│   ├── demonstration_flow.md   # Step-by-step evaluator & viva demonstration script
│   ├── design.md               # UI/UX design system, Tailwind tokens, and layouts
│   ├── features.md             # Complete catalogue of baseline & upcoming features
│   ├── folder_structure.md     # Codebase directory layout & file responsibilities
│   ├── IDE_Context.md          # Master context file for AI agents & developers
│   ├── memory.md               # Guest history, account ownership, and saved conversations
│   ├── original_idea_of_project.md # Origin story, Indian legal problems, and decisions
│   ├── prd.md                  # Product Requirements Document & API contracts
│   ├── rules.md                # Engineering standards, safety guards & code conventions
│   ├── tasks.md                # Master task board (Completed Baseline + v2.0 Roadmap)
│   ├── tech_stack.md           # Deep technical specifications & dependency manifests
│   │
│   ├── priority_1_semantic_caching_and_storage.md            # Priority 1: Supabase + Semantic Cache
│   ├── priority_2_judicial_multi_perspective_reasoning.md    # Priority 2: Single-Pass Judicial Bench
│   ├── priority_3_court_jurisprudence_and_kanoon.md          # Priority 3: Court Precedents & Kanoon
│   └── priority_4_legal_knowledge_graph_rag.md               # Priority 4: Legal Knowledge Graph (GraphRAG)
│
├── backend/                    # Python Flask 3 REST API & LangChain Orchestration
│   ├── .env                    # Local environment (ignored by Git)
│   ├── .env.example            # Template for environment configuration
│   ├── .python-version         # Pinned Python version (3.11)
│   ├── config.py               # Environment-backed configuration via dotenv
│   ├── document_loader.py      # Document text extraction (PDF, DOCX, TXT)
│   ├── faq_cache.py            # Reviewed FAQ eligibility, embedding, and lookup
│   ├── fixtures/               # Reviewed landmark judgments and reasoning fixtures
│   ├── gemini_chain.py         # Gemini LLM initialization, prompt templates, memory
│   ├── indian_kanoon.py        # Case search, authenticated API, and public search fallback
│   ├── intelligent_search.py   # Search routing, evidence collection, and response citations
│   ├── main.py                 # Flask app factory, blueprint registration, CORS, error handlers
│   ├── migrations/            # Supabase FAQ, owner-scoped history, and landmark judgment schemas
│   ├── precedents.py          # Supabase judgment lookup and case-scope checks
│   ├── Procfile                # Gunicorn startup command for Render web service
│   ├── render.yaml             # Render infrastructure-as-code deployment configuration
│   ├── requirements.txt        # Backend Python production dependencies
│   ├── routes.py               # REST API endpoints (/api/chat, /intelligent, /upload, /memory)
│   ├── saved_chat.py           # Authenticated chat, owner-scoped context, and saved turns
│   ├── seed_faq_cache.py       # Publish the reviewed FAQ catalog
│   ├── seed_precedents.py      # Embed and publish the reviewed landmark catalog
│   ├── run.py                  # CLI runner with pre-flight configuration validation
│   ├── runtime.txt             # Cloud runtime specification (python-3.11.9)
│   ├── search_tool.py          # DuckDuckGo search integration & result extraction
│   ├── test_backend.py         # Running-API smoke checks
│   ├── test_faq_cache.py       # Offline FAQ regressions
│   ├── test_precedents.py      # Judgment retrieval, API fallback, and direct-link checks
│   └── test_saved_chat.py      # Offline authenticated chat regressions
│
├── frontend/                   # React 18 Single-Page Application (Vite + Tailwind)
│   ├── .env.example            # Public Supabase client configuration template
│   ├── index.html              # HTML entry point with root DOM mount
│   ├── package.json            # Node dependencies and scripts (dev, build, preview)
│   ├── postcss.config.js       # PostCSS plugins for Tailwind CSS
│   ├── tailwind.config.js      # Tailwind theme extensions, dark mode, color tokens
│   ├── vite.config.js          # Vite build config with localhost API proxy
│   │
│   └── src/                    # React application source code
│       ├── App.jsx             # Root layout with React Router configuration
│       ├── index.css           # Global Tailwind utilities, custom scrollbars, markdown styles
│       ├── main.jsx            # React root initialization and context provider wrapper
│       │
│       ├── components/         # Reusable UI component modules
│       │   ├── about/          # About page components (AboutHero, Roadmap, TechStack, Team)
│       │   ├── chat/           # Core chat workspace components
│       │   │   ├── AccountControl.jsx # Account sign-in and sign-out
│       │   │   ├── ChatArea.jsx        # Main chat scroll container & message stream
│       │   │   ├── ChatInput.jsx       # Textarea, file upload button, force-search toggle
│       │   │   ├── ChatSidebar.jsx     # Collapsible thread history sidebar
│       │   │   ├── MessageBubble.jsx   # Markdown message card with legal disclaimer
│       │   │   ├── QuickActions.jsx    # Pre-built legal prompt suggestions
│       │   │   ├── SourceChips.jsx     # Web search citations and external source links
│       │   │   ├── ThreadItem.jsx      # Individual thread list item with rename/delete
│       │   │   ├── TypingIndicator.jsx # Animated pulse indicator during inference
│       │   │   └── WelcomeScreen.jsx   # Empty-state screen with introductory prompts
│       │   ├── contact/        # Contact page components (ContactForm, ContactInfo, FAQ)
│       │   ├── features/       # Feature showcase slide deck components
│       │   ├── home/           # Landing page components (HeroSection, FeatureCards, LiveDemo)
│       │   ├── layout/         # Shell layouts (Navbar, Footer, PageLayout)
│       │   └── ui/             # Atomic design elements (Button, Card, Badge, JuristaMark)
│       │
│       ├── contexts/           # React Context Providers
│       │   ├── ChatContext.jsx # Global chat state, message flow, upload status
│       │   └── ThemeContext.jsx# Dark/Light theme mode manager with localStorage sync
│       │
│       ├── hooks/              # Custom React Hooks
│       │   ├── useAuth.js          # Supabase auth session state
│       │   ├── useChat.js          # Direct consumer hook for ChatContext
│       │   ├── useChatApp.js       # High-level chat orchestrator
│       │   ├── useCloudThreads.js  # Owner-scoped thread and message access
│       │   ├── useConnection.js    # Backend /health heartbeat and cold-start detector
│       │   ├── useScrollReveal.js  # Framer motion viewport reveal triggers
│       │   ├── useTheme.js         # Theme toggle consumer hook
│       │   └── useThreads.js       # Browser-local guest threads
│       │
│       ├── lib/                # Shared utilities & API clients
│       │   ├── api.js          # Fetch client for Flask endpoints
│       │   ├── constants.js    # Backend URL resolution (localhost vs deployed Render)
│       │   ├── supabase.js     # Supabase Auth and browser Data API client
│       │   └── utils.js        # Helper functions (time formatting, text truncation)
│       │
│       └── pages/              # Routed view containers
│           ├── AboutPage.jsx   # Project mission, problem statement, team
│           ├── ChatPage.jsx    # Full-featured Harvey-AI style legal research workspace
│           ├── ContactPage.jsx # Contact form and legal research FAQ
│           ├── FeaturesPage.jsx# Interactive feature showcase slide deck
│           └── HomePage.jsx    # Primary landing page
│
└── frontend-old/               # Optional local archive of the legacy frontend (ignored)
```

---

## 2. Directory Responsibilities & Boundary Rules

### 2.1 Backend Separation of Concerns
- **`routes.py`**: Must strictly handle HTTP request extraction, Pydantic validation, status codes, and JSON responses. It must contain zero raw LLM prompt text.
- **`gemini_chain.py`**: Encapsulates LLM logic, model configurations, memory buffers, and LangChain prompt templates.
- **`intelligent_search.py`**: Encapsulates decision criteria for triggering web search vs static LLM knowledge.
- **`document_loader.py`**: Pure utility module; extracts text from file buffers without knowing about Flask or Gemini.

### 2.2 Frontend Separation of Concerns
- **`pages/`**: Only responsible for page-level composition and layout structure.
- **`components/chat/`**: Self-contained chat sub-system; communicates with the backend exclusively through `ChatContext` and `lib/api.js`.
- **`lib/constants.js`**: Centralized URL resolver that ensures smooth transitions between local development (`http://localhost:5000`) and the deployed production Render URL.
