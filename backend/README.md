# Jurista backend

Flask API for legal chat, document extraction, live search, reviewed FAQ answers, and Supabase-backed chat history. See the [public README](../README.md) for the product overview.

## Local setup

From `backend/`, use Python 3.11 in a virtual environment.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

On macOS or Linux, use `source .venv/bin/activate` and `cp .env.example .env`. Set `GEMINI_API_KEY` before starting `python run.py` or `python main.py`. The example environment selects `gemini-2.5-flash`. The API is reachable at `http://localhost:5000` by default.

## API reference

| Method | Path | Use |
| --- | --- | --- |
| GET | `/health` | Flask process health. Use separate calls to check Gemini, search, or Supabase. |
| GET | `/api/status` · `/api/search/status` | Chat and search service information. |
| POST | `/api/chat` | Guest chat with optional extracted document context. |
| POST | `/api/chat/intelligent` | Guest chat with automatic search routing. |
| POST | `/api/chat/force-search` | Guest chat with an explicit search request. |
| POST | `/api/chat/saved` | Authenticated chat with stored context and an atomic saved turn. |
| POST | `/api/chat/memory` | Inspect or clear temporary guest session context using `get_history` or `clear`. |
| POST | `/api/chat/upload` | Multipart file extraction. Send the file as the `file` field. |
| POST | `/api/search` · `/api/search/multi` | Standalone search and multi-query search. |

Guest chat accepts `query`, optional `session_id` and `context`, and optional `allow_faq_cache` for eligible first turns. Saved chat accepts `thread_id`, `turn_id`, `query`, and optional `mode` (`intelligent`, `document`, or `force_search`). Include `context` for document mode and send a Supabase user access token as a bearer token. Create an owned thread in Supabase before submitting the saved chat request.

Successful chat requests use a `success` and `data` envelope. Guest APIs return the text in `data.response` and sources when available. Saved chat returns the persisted assistant message row with `content`, `created_at`, and `metadata`. Use the same turn UUID when retrying the same request. Handle HTTP 409 by refreshing the thread and reviewing the latest messages before retrying a stale turn. The `/api/summarize` and `/api/analyze` routes are placeholders.

## Supabase setup

| Variable | Purpose |
| --- | --- |
| `SUPABASE_URL` | Project URL shared by the API and frontend build. |
| `SUPABASE_KEY` | Server-side secret or legacy service-role key. Keep it on the backend. |
| `SUPABASE_PUBLISHABLE_KEY` | Public key used with a user's bearer token for owner-scoped requests. |
| `ENABLE_FAQ_CACHE` | Opt-in switch, off by default. |
| `FAQ_CACHE_MIN_SIMILARITY` | Leave blank for exact matches only. The deployed two-topic catalog was calibrated at `0.93`. |

Apply [`001_faq_cache.sql`](migrations/001_faq_cache.sql) and [`002_persistent_chat_history.sql`](migrations/002_persistent_chat_history.sql) in that order. Use the same Supabase project in Render and the [frontend environment](../frontend/README.md#account-configuration).

### Landmark precedent catalog

Apply [`003_landmark_precedents.sql`](migrations/003_landmark_precedents.sql) after the earlier migrations. From `backend/`, use the configured Supabase server key and Gemini key to publish the [curated catalog](fixtures/landmark_precedents.json).

Production already has migration 003 and the 56 seeded judgments. The Supabase lookup and direct judgment links were verified in live chat. Indian Kanoon public search returned HTTP 403 from Render, and the indexed fallback found no usable result. The non-commercial API application is under review. [Priority 3 checkpoint](../docs/priority_3_court_jurisprudence_and_kanoon.md)

```powershell
python seed_precedents.py --dry-run
python seed_precedents.py
$env:JURISTA_TEST_LIVE_PRECEDENTS = '1'
python -m unittest -v test_precedents
```

The seeder upserts by case slug in one request. The stored summaries describe the linked rulings and use the decision year.

Intelligent and forced-search chat look up case-law requests in Supabase first. The lookup uses the case name, citation, or topic and can use semantic matching. If the catalog has no relevant case, chat searches Indian Kanoon and reads the full judgment page when available. If direct access fails, chat can use indexed Indian Kanoon results to identify relevant judgments and state any limits on verifying their holdings. The answer and its source chips use the direct judgment URL. The same flow runs for saved chat. Set `ENABLE_PRECEDENT_GROUNDING=false` to disable it.

After approval, set the server-only `INDIAN_KANOON_API_TOKEN` in Render, select **Save and deploy**, and run the [Priority 3 live checks](../docs/demonstration_flow.md#verify-priority-3). The token enables authenticated search and document endpoints ahead of public search. Calls use the account's Indian Kanoon credits. [Indian Kanoon API pricing](https://api.indiankanoon.org/pricing/)

### Reviewed FAQ cache

From `backend/`, set the Gemini and server-side Supabase credentials, then run `python seed_faq_cache.py --expires-on YYYY-MM-DD` with a future UTC review date.

The seeded catalog covers Articles 14 and 21. Inspect the official citations before reseeding and validate representative paraphrases and near-misses before changing the model, catalog, or threshold. Cache service failures fall through to normal chat. See the [Priority 1 verification record](../docs/priority_1_semantic_caching_and_storage.md#release-verification).

### Accounts and saved chat history

Existing or provisioned Supabase Auth accounts can sign in with email and password. For public registration, configure [Supabase confirmation email with custom SMTP](https://supabase.com/docs/guides/auth/auth-smtp), allow the website's `/chat` redirect in Supabase Auth, and build the frontend with `VITE_SUPABASE_ALLOW_SIGNUP=true`.

Flask uses the user's Supabase token to load owner-scoped history. Only the backend can append a completed assistant turn. Deleting an owned thread removes its messages. Temporary extracted document context is kept outside the stored turn fields. A saved message can still quote the uploaded document. [Storage and access details](../docs/memory.md)

## Verification

```sh
python -m unittest -v test_search_sources test_reasoning test_faq_cache test_saved_chat test_precedents
python test_backend.py
```

The unit tests exercise reasoning call counts, source handling, cache routing, authorization, saved turns, and retries. The smoke script requires a running backend and configured providers. For a release check, use [the Priority 1 walkthrough](../docs/demonstration_flow.md) to verify an exact hit, semantic hit, bypass, two independent sign-ins for one account, isolation from another account, deletion, and guest history.

Priority 2 is enabled on the production Render service with `ENABLE_MULTI_PERSPECTIVE_REASONING=true`. The flag defaults to `false` for an unconfigured service. Set it to `true` to reproduce the production path locally or in staging. [Release record and sample questions](../docs/priority_2_judicial_multi_perspective_reasoning.md)

Live search looks up named central Acts in the [India Code catalog](https://indiacode.gov.in/). The catalog lookup needs no API key and searches title candidates extracted from the search query. When the catalog has no matching Act, search uses DuckDuckGo through DDGS with Yahoo as a fallback. If retrieval returns no usable excerpts with links, chat continues without claiming live grounding.

## Deployment

Render builds from `backend/` with `pip install -r requirements.txt` and starts the Flask factory through [`render.yaml`](render.yaml) or [`Procfile`](Procfile). Set the Gemini key and a deployment secret in the service environment. If setting `ALLOWED_ORIGINS`, include the actual Firebase origin, `https://jurista408.web.app` for the current deployment. Apply the database migrations and configure the backend before releasing a frontend build that enables account history.

The free Render service may need to wake up before its health probe or first chat request completes. Check `/health`, then verify a forced-search answer with an openable India Code link, an exact FAQ cache hit, and restoration of a cited saved turn. [Deployment links](../docs/architecture.md#deployment) · [Release checklist](../docs/demonstration_flow.md)
