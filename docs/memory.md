# Jurista — Memory Architecture & State Management

**Document:** `docs/memory.md`  
**Project:** Jurista  
**Domain:** AI-Powered Indian Legal Assistant  
**Status:** Baseline Memory (Production) + Target Vector Persistence Architecture  
**Primary References:** `backend/gemini_chain.py`, `frontend/src/hooks/useThreads.js`  

---

## 1. Memory Architecture Overview

Jurista operates a two-tiered memory architecture:
1. **Client-Tier Memory:** Browser-level thread persistence for session restoration.
2. **Backend-Tier Memory:** LangChain `ConversationBufferMemory` for multi-turn conversational grounding during an active session.

```text
┌────────────────────────────────────────────────────────────────────────┐
│                        CLIENT MEMORY (Browser)                         │
│                                                                        │
│   localStorage Key: 'jurista_chat_threads'                             │
│   ┌────────────────────────────────────────────────────────────────┐   │
│   │ [                                                              │   │
│   │   {                                                            │   │
│   │     "id": "thread-17936284",                                   │   │
│   │     "title": "BNS Section 318 vs IPC 420",                     │   │
│   │     "createdAt": "2026-11-02T12:00:00Z",                       │   │
│   │     "messages": [                                              │   │
│   │       { "role": "user", "content": "Compare 420 and 318..." }, │   │
│   │       { "role": "assistant", "content": "Under Indian Law..." }│   │
│   │     ]                                                          │   │
│   │   }                                                            │   │
│   │ ]                                                              │   │
│   └────────────────────────────────┬───────────────────────────────┘   │
└────────────────────────────────────┼───────────────────────────────────┘
                                     │ Query + session_id: "thread-17936284"
                                     ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        BACKEND MEMORY (Flask)                          │
│                                                                        │
│   In-Memory Dict: self.memories = { "thread-17936284": <BufferMemory> }│
│   ┌────────────────────────────────────────────────────────────────┐   │
│   │ LangChain ConversationBufferMemory(return_messages=True)       │   │
│   │ • HumanMessage: "Compare 420 and 318..."                       │   │
│   │ • AIMessage: "Under Indian Law..."                             │   │
│   │ • Injected into {chat_history} variable in prompt template     │   │
│   └────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Current Implementation Details

### 2.1 Backend LangChain Session Buffer (`gemini_chain.py`)
- In `GeminiChainManager`, conversational history is isolated by `session_id`.
- When `/api/chat` is invoked:
  1. If `session_id` exists in `self.memories`, the existing buffer is reused.
  2. If not, a new `ConversationBufferMemory(memory_key="chat_history", return_messages=True)` is instantiated.
  3. The prompt template passes `{chat_history}` directly into the Gemini LLM context.
- **Memory Management Endpoint (`/api/chat/memory`)**:
  - `action="clear"`: Wipes memory for the given `session_id`.
  - `action="get_history"`: Extracts and returns the message list formatted as JSON.

### 2.2 Client-Side Thread Store (`useThreads.js`)
- Threads are managed with React state and synced to `localStorage`.
- When switching threads, the active `session_id` is updated, and the chat area re-renders the conversation without triggering network round-trips.

---

## 3. Current Limitations

1. **Ephemeral Server Memory on Render:**
   - Because Render's free tier spins down containers after 15 minutes of inactivity or recycles Gunicorn workers, backend memory buffers in RAM are erased.
   - While the user's frontend still retains the chat text from `localStorage`, the backend loses its internal chain buffer if an idle period occurs.
2. **No Cross-Device Sync:**
   - Because history is tied to the browser's `localStorage`, a user cannot access their research threads across different computers or mobile devices.
3. **No Semantic Caching:**
   - Identical statutory queries asked across different sessions trigger duplicate Gemini API calls, unnecessarily consuming free-tier RPM limits.

---

## 4. Target Architecture: Supabase `pgvector` Persistent Memory (v2.0)

To resolve the above limitations without exceeding the free-tier budget, Jurista will transition to **Supabase PostgreSQL with `pgvector`**.

```text
┌───────────────────────────┐         ┌─────────────────────────────────┐
│     User Submits Query    │ ──────▶ │ Fast Embedding text-embed-004   │
└───────────────────────────┘         └────────────────┬────────────────┘
                                                       │
                                                       ▼
                                      ┌─────────────────────────────────┐
                                      │   Supabase `query_cache` Table  │
                                      │   (Vector Cosine Check >= 0.94) │
                                      └────────────────┬────────────────┘
                                                       │
                           ┌───────────────────────────┴───────────────────────────┐
                           │                                                       │
                           ▼ (Hit: >= 0.94)                                        ▼ (Miss: < 0.94)
            ┌─────────────────────────────┐                         ┌─────────────────────────────┐
            │ Return Cached Response      │                         │ Run Full Gemini Chain       │
            │ • Latency < 20ms            │                         │ • Inject DB Chat History    │
            │ • 0 Gemini tokens spent     │                         │ • Write result to DB & Cache│
            └─────────────────────────────┘                         └─────────────────────────────┘
```

### 4.1 Proposed Database Schema

```sql
-- 1. Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- 2. Chat Threads Table
CREATE TABLE chat_threads (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 3. Chat Messages Table
CREATE TABLE chat_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id TEXT REFERENCES chat_threads(session_id) ON DELETE CASCADE,
    role TEXT CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    sources JSONB DEFAULT '[]'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 4. Semantic Cache Table
CREATE TABLE query_cache (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    query_text TEXT NOT NULL,
    query_embedding vector(768), -- Gemini text-embedding-004 dimension
    response_text TEXT NOT NULL,
    sources JSONB DEFAULT '[]'::jsonb,
    domain_tag TEXT DEFAULT 'indian_law',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 5. HNSW Vector Index for Instant Lookup
CREATE INDEX idx_query_cache_embedding ON query_cache 
USING hnsw (query_embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);
```

### 4.2 Architectural Benefits
- **Zero Memory Loss:** Container cold-starts on Render will no longer wipe conversation memory.
- **Instant Response Times:** Frequently queried questions (e.g., *"What is Article 21?"*, *"Bail rules under 439"*) are served in <20ms.
- **100% Free-Tier Compliant:** Supabase's 500MB free database easily stores hundreds of thousands of messages and cached embeddings.
