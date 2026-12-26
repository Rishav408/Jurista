# Priority 2 · Single-pass multi-perspective legal reasoning

**Status** Complete, deployed, and verified. `ENABLE_MULTI_PERSPECTIVE_REASONING=true` is active on the free Render backend. The flag defaults to `false` in local and unconfigured environments. [Live workspace](https://jurista408.web.app/chat) · [Deployment](https://dashboard.render.com/web/srv-d97jt7naqgkc73elrev0/deploys/dep-dcn7bdmi0phs73eutis0)

## What shipped

- Eligible civil and criminal disputes receive a short answer, relevant positions, and a balanced synthesis that identifies the missing facts. Definitions and clarifications stay concise.
- Search-fed answers use a single final Gemini generation after retrieval. The API preserves the source list and search metadata, and the workspace renders the links as source chips.
- [`india_code.py`](../backend/india_code.py) retrieves named central Acts from India Code's public catalog without an API key. It checks the title and requested year and filters out state copies. DuckDuckGo and Yahoo handle fallback searches. If retrieval yields no usable sources, the response proceeds without claiming live grounding.
- Eligible reviewed FAQ hits still skip generation. Saved chats use authorized thread context and persist the final answer with its citations. [Priority 1 release](priority_1_semantic_caching_and_storage.md)

## Production verification

All four official records opened successfully through citations returned by live Render before and after enabling the flag. The tests covered a contractual dispute, a criminal-law scenario, and two statutory questions.

| Question tested | Official record opened |
| --- | --- |
| What could each side argue when a supplier misses a delivery date and the terms are unclear? | [Indian Contract Act, 1872](https://indiacode.gov.in/items/0e782442-f035-4d53-aace-81b1552a8cf2) |
| What could each side argue in a disputed claim of private defence? | [Bharatiya Nyaya Sanhita, 2023](https://indiacode.gov.in/items/4bb3e636-ed67-4731-8fb1-7ebfd83e1584) |
| Where can I read the Right to Information Act? | [Right to Information Act, 2005](https://indiacode.gov.in/items/37520cf3-5c3f-4c0b-aa4a-5985e6f522bf) |
| What is the purpose of the Consumer Protection Act? | [Consumer Protection Act, 2019](https://indiacode.gov.in/items/1b6c1754-47b1-411e-9607-1712a9caf368) |

- All 29 offline regressions passed at release. Flag-enabled staging exercised real search and Gemini with the synthetic questions.
- Production forced search returned a final answer and sources without `original_response`. An exact Article 21 request returned a cited FAQ hit.
- Two independent sign-ins restored a generated follow-up and a live India Code citation. Duplicate retries, cross-account isolation, and deletion passed with disposable accounts.

The catalog links identify the Acts. Section-level coverage depends on the available excerpts, and general web retrieval remains best effort. [Priority 3](priority_3_court_jurisprudence_and_kanoon.md) covers systematic precedent retrieval.

| Milestone | Commit |
| --- | --- |
| Single-pass reasoning | [`1f4292d`](https://github.com/Rishav408/Jurista/commit/1f4292d9170e503339902587870ebdefde9a1fb5) |
| Structured search result repair | [`dd27a7f`](https://github.com/Rishav408/Jurista/commit/dd27a7f91650a5961fc7d151beef0db29d27f50b) |
| Filter for unrelated search results | [`1df90ea`](https://github.com/Rishav408/Jurista/commit/1df90ea4bb4138b74237a33351c911042260455c) |
| India Code lookup and deployed code revision | [`2393e87`](https://github.com/Rishav408/Jurista/commit/2393e87d17433fc7c64e22b7e7d54265a6b6d551) |

## Sample questions and expected answers

The [synthetic fixtures](../backend/fixtures/priority_2_reasoning.json) are the review set. Expected answers describe the issues and limits each response should cover. They give reviewers a rubric without requiring exact model wording.

| Sample | Expected behavior |
| --- | --- |
| Security footage and disputed bag ownership | Present the prosecution and defense positions, explain which facts matter, and avoid deciding guilt. |
| Payment withheld after a disputed delivery delay | Present the customer and supplier positions and explain why the agreement and communications matter. |
| Unexplained deposit deduction | Ask for the type of deposit and authority for the deduction before giving a definite conclusion. |
| Meaning of jurisdiction | Give a concise definition. |
| A disputed clause in an uploaded document | Use the supplied wording, identify competing positions, and separate allegations from evidence. |
| Search-backed dispute and a saved follow-up | Preserve source links and generate using the retrieved evidence or restored thread context. |
| Reviewed Article 21 FAQ | Return the cached answer and source without invoking answer generation. |

## Outcome

Give users a balanced explanation when a legal question turns on competing positions, disputed facts, or how a rule applies. The answer should identify the issue, explain the strongest relevant positions, and synthesize what can responsibly be concluded from the information available.

Use the criminal-law framing of state or prosecution and defense where it fits. Use the actual parties and their positions for civil, contractual, and administrative questions. When key facts are missing, name the uncertainty and ask a focused question or give a conditional explanation.

## Supported flows

| Case | Deployed behavior |
| --- | --- |
| Eligible scenario or disputed issue | Return a brief direct answer, the competing positions, a balanced synthesis, and the educational disclaimer. Attribute facts and cite the sources available to the route. |
| Simple definitions, clarifications, and reviewed FAQ hits | Keep the concise current behavior. Preserve the official source and cache metadata on eligible FAQ hits. |
| Attached document | Distinguish the document's wording from legal interpretation and missing facts. Use relevant party labels and preserve document scoping. |
| Automatic or forced search | Feed available evidence into the reasoning prompt and preserve existing source links and search metadata. Basic search behavior remains part of the route contract. |
| Follow-up in a signed-in thread | Generate from the owner-authorized saved context and persist the final response using the existing turn transaction. |

The Priority 2 release uses the current Markdown renderer and source chips. The [Priority 3 checkpoint](priority_3_court_jurisprudence_and_kanoon.md) records the subsequent landmark catalog release and the pending authenticated Indian Kanoon verification. The knowledge graph remains on the Priority 4 roadmap.

## Answer contract

For applicable questions, give the reader:

1. **Short answer** with the issue, relevant assumptions, and the important uncertainty.
2. **Position for each side** with the facts and authorities that support it.
3. **Balanced synthesis** that explains where positions differ, what might change the outcome, and practical research or procedural considerations where relevant.
4. **Sources and educational disclaimer** using existing route metadata and rendering. State when an authority, date, jurisdiction, or section mapping needs confirmation.

Use concise user-facing justification. Treat document and search excerpts as evidence. Claims about criminal procedure, statutory transition dates, parties' rights, and decisions should reflect the stated facts and available authoritative material. A heading alone is not evidence that the analysis is balanced or accurate.

## Implementation

1. The [fixtures](../backend/fixtures/priority_2_reasoning.json) define expected behavior for simple questions, disputed facts, documents, search, and saved follow-ups.
2. [`gemini_chain.py`](../backend/gemini_chain.py) applies the shared answer format with conservative eligibility and supports request-scoped saved history.
3. [`intelligent_search.py`](../backend/intelligent_search.py) gathers search evidence before final generation. [`routes.py`](../backend/routes.py) and [`saved_chat.py`](../backend/saved_chat.py) preserve FAQ short-circuiting, source metadata, and the existing response contracts.

**Single-pass budget** means one final Gemini generation for an eligible reasoning response. Search classification and retrieval can involve additional work in the existing pipeline. Count those operations separately and report both the final-generation count and the whole-route count. Free-tier quota and deployment latency must be assessed from the actual environment.

## Verification and configuration

Run `python -m unittest -v test_search_sources test_reasoning test_faq_cache test_saved_chat` from `backend/`. To review model output locally or in staging, set `ENABLE_MULTI_PERSPECTIVE_REASONING=true` and use the synthetic fixtures.

| Generated route | Baseline | Priority 2 path |
| --- | --- | --- |
| Plain chat or document chat | One answer generation | One answer generation |
| Automatic chat without web evidence | One search decision and one answer generation | One search decision and one answer generation |
| Automatic chat with web evidence | One search decision, one draft, and one synthesis | One search decision and one final generation after retrieval |
| Forced search with web evidence | One draft and one synthesis | One final generation after retrieval |

The offline route tests count calls with substituted model and retrieval providers. A successful search preserves the source list and search metadata. The single-pass response omits `original_response`. The prompt requires evidence for specific legal references and asks the model to identify missing facts or section mappings that need confirmation.

## Release checks

- An eligible criminal scenario and an eligible civil or contractual scenario each show relevant positions and a balanced synthesis.
- Ambiguous facts lead to an appropriately qualified answer or a clarifying question. Unsupported citations and section mappings are omitted or clearly flagged.
- An exact FAQ hit still avoids answer generation. A normal definition and an out-of-scope question keep their suitable existing behavior.
- Guest, saved-chat, document, and force-search regressions pass. A saved follow-up restores prior context and persists its response and sources.
- The tests assert call behavior and response shape. Human review checks the substance of each representative legal answer.

Track progress and completion in the [engineering task board](tasks.md#priority-2-single-pass-multi-perspective-judicial-reasoning).
