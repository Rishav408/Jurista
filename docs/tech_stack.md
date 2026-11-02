# Jurista — Technical Stack & Engineering Specifications

**Document:** `docs/tech_stack.md`  
**Project:** Jurista  
**Domain:** AI-Powered Indian Legal Assistant  
**Status:** Working Production Baseline (v1.0) + Target v2.0  
**Primary References:** `frontend/package.json`, `backend/requirements.txt`, `backend/.python-version`  

---

## 1. Stack Overview

| Layer | Primary Technology | Version | Purpose |
|---|---|---|---|
| **Frontend Framework** | React | `^18.3.1` | Component-driven UI rendering |
| **Frontend Build Tool** | Vite | `^6.0.0` | Ultra-fast HMR and bundle optimization |
| **Styling & Design System** | Tailwind CSS | `^3.4.1` | Utility-first responsive dark/light styling |
| **Client Routing** | React Router DOM | `^6.28.0` | Client-side page navigation & layout routing |
| **Animation Engine** | Framer Motion | `^11.11.0` | UI transitions, typing indicator, modal reveals |
| **Icons** | Lucide React | `^0.460.0` | Professional legal and interface iconography |
| **Markdown Rendering** | react-markdown + remark-gfm | `^9.0.0` | Renders statutory markdown tables and lists |
| **Backend Runtime** | Python | `3.11.x` | Core backend execution runtime |
| **Web Server Framework** | Flask | `^3.0.0` | REST API routing and Blueprint orchestration |
| **WSGI Server** | Gunicorn | `^21.2.0` | Production HTTP process manager for Render |
| **Data Validation** | Pydantic | `^2.5.0` | Request model validation and type enforcement |
| **AI / LLM Orchestration** | LangChain | `^0.1.9` | Prompt templating, memory buffers, chain execution |
| **Foundation Model** | Google Gemini 2.5 Flash | via Google GenAI SDK | High-speed, 1M context legal inference |
| **Search Engine** | DuckDuckGo Search | `^5.1.0` | Privacy-centric real-time legal web search |
| **Document Parsers** | PyPDF2, python-docx, BS4 | Latest 3.x/1.x | In-memory text extraction for PDF, DOCX, TXT |
| **Frontend Hosting** | Firebase Hosting | Production CDN | Global edge delivery of static assets |
| **Backend Hosting** | Render Web Service | Free Tier | Managed cloud container execution |

---

## 2. Technology Rationale & Selection Criteria

### 2.1 Why React 18 + Vite 6?
- **Sub-second HMR:** Instant developer feedback compared to legacy Webpack.
- **Vite Proxy:** Seamless local proxying of `/api` requests to Flask, eliminating CORS friction in local development while maintaining single-origin semantics.
- **Code Splitting:** Configured chunking for `vendor` (React, Router), `motion` (Framer Motion), and `markdown` chunks, ensuring low initial bundle weight.

### 2.2 Why Flask 3 (over Django or FastAPI)?
- **Lightweight Footprint:** Render's free tier provides 512 MB of RAM. Flask has virtually zero memory overhead (~40 MB base memory), leaving maximum headroom for document text extraction and LangChain chains.
- **Simplicity:** Clean Blueprint architecture (`chat_bp`, `search_bp`, `upload_bp`) without unnecessary ORM bloat for the baseline stage.

### 2.3 Why Google Gemini 2.5 Flash?
- **Massive Context Window:** Up to 1M tokens, essential for reading entire legal acts, lengthy contracts, and charge-sheets without chunk truncation.
- **Generous Free Quota:** 15 RPM / 1M TPM, providing 100% cost-free operation for student portfolios and production demos.
- **Low Latency:** Faster Time-To-First-Token compared to standard GPT-4 class models.

### 2.4 Why DuckDuckGo Search (`duckduckgo-search`)?
- Zero API subscription fees (unlike SerpAPI, Google Custom Search, or Tavily).
- Directly scrapes search result titles, snippets, and source URLs.
- Privacy-compliant: does not log IP addresses or store legal query trails.

---

## 3. Dependency Manifests

### 3.1 Backend Dependencies (`backend/requirements.txt`)
```text
flask>=3.0.0,<4.0
flask-cors>=4.0.0,<5.0
langchain>=0.1.9,<0.2
langchain-core>=0.1.9,<0.2
langchain-community>=0.0.20,<0.1
langchain-google-genai>=1.0.1,<2.0
google-generativeai>=0.3.2,<1.0
duckduckgo-search>=5.1.0,<6.0
PyPDF2>=3.0.1,<4.0
python-docx>=1.1.0,<2.0
beautifulsoup4>=4.12.0,<5.0
lxml>=5.1.0
pydantic>=2.5.0,<3.0
python-dotenv>=1.0.0,<2.0
requests>=2.31.0,<3.0
structlog>=23.2.0,<25.0
gunicorn>=21.2.0,<23.0
```

### 3.2 Frontend Key Dependencies (`frontend/package.json`)
```json
{
  "dependencies": {
    "clsx": "^2.1.1",
    "framer-motion": "^11.11.17",
    "lucide-react": "^0.460.0",
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-markdown": "^9.0.1",
    "react-router-dom": "^6.28.0",
    "remark-gfm": "^4.0.0",
    "tailwind-merge": "^2.5.4"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.4",
    "autoprefixer": "^10.4.20",
    "postcss": "^8.4.49",
    "tailwindcss": "^3.4.15",
    "vite": "^6.0.1"
  }
}
```

---

## 4. Upcoming Stack Additions (v2.0)

| Tool / Service | Target Layer | Purpose |
|---|---|---|
| **Supabase (PostgreSQL)** | Persistent Storage | Cross-device chat thread persistence (Free 500MB tier) |
| **`pgvector`** | Vector Storage | Semantic Caching & Indian Case Precedent indexing |
| **`text-embedding-004`** | Embedding Model | Google Gemini vector embeddings (Free 1500 RPM) |
| **NetworkX / Graph Engine**| Relational Knowledge | In-memory statutory graph representation (BNS/IPC/BNSS) |
