# Jurista — Engineering Rules & Operational Guidelines

**Document:** `docs/rules.md`  
**Project:** Jurista  
**Domain:** AI-Powered Indian Legal Assistant  
**Status:** Mandatory Engineering Guidelines  
**Primary References:** `backend/config.py`, `backend/routes.py`, `frontend/src/`  

---

## 1. Backend Engineering Rules (Python & Flask)

### RULE-B01: Uniform JSON Response Envelope
Every REST endpoint must return responses conforming strictly to the standard envelope schema:
- **Success Response:**
  ```json
  {
    "success": true,
    "data": { ... }
  }
  ```
- **Error Response:**
  ```json
  {
    "success": false,
    "error": "Short error code or description",
    "message": "Detailed human-readable message"
  }
  ```

### RULE-B02: Mandatory Pydantic Validation
- Never extract parameters directly from `request.get_json()` with arbitrary key indexing.
- Every endpoint receiving JSON must define and validate through a Pydantic `BaseModel`.
- Malformed payloads must automatically trigger a 400 HTTP response with validation details.

### RULE-B03: Temporary Upload Processing
- Keep uploaded files and extracted attachment context outside persistent storage. The current route uses a temporary file and attempts cleanup after extraction.
- For new parsers, prefer streaming or in-memory processing and make cleanup reliable even on failure.

### RULE-B04: Free-Tier Quota & Concurrency Safeguards
- Check model quotas for the active Gemini project before load testing or rollout.
- **Rule:** Never implement recursive or uncontrolled multi-agent loops that fire multiple consecutive LLM calls per user turn.
- Complex analysis must be handled via single-pass structured prompts or deterministic pre-filtering.
- For Priority 2, measure final answer generation separately from existing search routing and retrieval calls.

### RULE-B05: Logging Standards
- Avoid raw `print()` statements in backend code.
- Use Python's standard `logging` or `structlog` module with appropriate log levels:
  - `logger.info()`: API route hit, session creation, search triggered.
  - `logger.warning()`: Search failure with graceful fallback, truncated document context.
  - `logger.error()`: Uncaught exceptions, validation errors, external API timeouts.
- Keep chat content, attachment context, credentials, and access tokens out of routine logs.

### RULE-B06: Ownership and Saved Turns

- Use the Supabase user token and row-level security to establish ownership before loading private chat context.
- Write signed-in turns through the server with the verified owner, turn ID, and expected revision. Keep guest history separate from account history and keep reviewed FAQ records separate from private messages.

---

## 2. Frontend Engineering Rules (React & Tailwind)

### RULE-F01: No Direct Mutating of Thread Arrays
- Thread state must be treated as immutable.
- Always use functional state updaters (`setThreads(prev => [...])`) to avoid race conditions.

### RULE-F02: Dynamic URL Resolution
- Never hardcode `http://localhost:5000` inside React components.
- Always import and use `API_BASE_URL` from `frontend/src/lib/constants.js`.
- Keep the local and deployed API destinations centralized and verify browser-origin access after rollout.

### RULE-F03: Clean Link & Markdown Security
- When rendering user-submitted text or web search links via `react-markdown`, always pass `rel="noopener noreferrer"` and `target="_blank"` to protect user privacy.
- Sanitize HTML tags to prevent cross-site scripting (XSS).

### RULE-F04: Accessibility & Contrast
- All interactive buttons must have visible focus rings (`focus:ring-2 focus:ring-amber-500`).
- Text color combinations must comply with WCAG AA contrast standards in both Dark (`zinc-950` background) and Light (`white` background) modes.

---

## 3. Legal Ethics & AI Safety Guardrails

### RULE-L01: Mandatory Legal Disclaimer
- Every generated legal response must conclude with the standardized disclaimer:
  > *"Please note: This information is for educational purposes only and does not constitute legal advice. For specific legal matters, consult a qualified legal practitioner."*
- The disclaimer must be styled distinctly to prevent users from mistaking AI analysis for licensed counsel.

### RULE-L02: No Hallucinated Legal Sections or Citations
- The system prompt must explicitly instruct the LLM:
  > *"If the statutory provision or landmark case is uncertain, state the ambiguity explicitly rather than inventing a section number or citation."*
- For recent cases, the model must verify facts against web search results before declaring legal precedent.

### RULE-L03: Neutrality on Sub-Judice Cases
- When queries touch upon active, controversial court trials, Jurista must maintain strict neutrality, quoting the arguments presented by both the prosecution and defense without asserting personal opinions.
