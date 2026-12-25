# Priority 2 · Single-pass multi-perspective legal reasoning

**Status** Next planned milestone. [Priority 1](priority_1_semantic_caching_and_storage.md) is live and forms the baseline for this work.

## Outcome

Give users a balanced explanation when a legal question turns on competing positions, disputed facts, or how a rule applies. The answer should identify the issue, explain the strongest relevant positions, and synthesize what can responsibly be concluded from the information available.

Use the criminal-law framing of state or prosecution and defense where it fits. Use the actual parties and their positions for civil, contractual, and administrative questions. When key facts are missing, name the uncertainty and ask a focused question or give a conditional explanation.

## Initial scope

| Case | Planned behavior |
| --- | --- |
| Eligible scenario or disputed issue | Return a brief direct answer, the competing positions, a balanced synthesis, and the educational disclaimer. Attribute facts and cite the sources available to the route. |
| Simple definitions, clarifications, and reviewed FAQ hits | Keep the concise current behavior. Preserve the official source and cache metadata on eligible FAQ hits. |
| Attached document | Distinguish the document's wording from legal interpretation and missing facts. Use relevant party labels and preserve document scoping. |
| Automatic or forced search | Feed available evidence into the reasoning prompt and preserve existing source links and search metadata. Basic search behavior remains part of the route contract. |
| Follow-up in a signed-in thread | Generate from the owner-authorized saved context and persist the final response using the existing turn transaction. |

The initial release uses the current Markdown renderer and source chips. Landmark-case indexing, citation retrieval from Indian Kanoon, and the knowledge graph stay on the Priority 3 and 4 roadmaps.

## Answer contract

For applicable questions, give the reader:

1. **Short answer** with the issue, relevant assumptions, and the important uncertainty.
2. **Position for each side** with the facts and authorities that support it.
3. **Balanced synthesis** that explains where positions differ, what might change the outcome, and practical research or procedural considerations where relevant.
4. **Sources and educational disclaimer** using existing route metadata and rendering. State when an authority, date, jurisdiction, or section mapping needs confirmation.

Use concise user-facing justification. Treat document and search excerpts as evidence. Claims about criminal procedure, statutory transition dates, parties' rights, and decisions should reflect the stated facts and available authoritative material. A heading alone is not evidence that the analysis is balanced or accurate.

## Implementation order

1. **Freeze the baseline before editing prompts.** Capture a small set of synthetic fixtures with expected behavior for simple questions, opposed positions, missing facts, document context, search, and saved follow-ups. Record call counts and warm-service timings by route.
2. **Add the reasoning path in [`gemini_chain.py`](../backend/gemini_chain.py).** Share the final answer structure across supported modes and use a conservative eligibility rule. Keep the existing `history` interface for request-scoped cloud context and preserve guest session behavior.
3. **Integrate guest, saved, and search paths.** Check [`routes.py`](../backend/routes.py), [`saved_chat.py`](../backend/saved_chat.py), and [`intelligent_search.py`](../backend/intelligent_search.py). Preserve FAQ short-circuiting and source metadata. For applicable search turns, aim to compose the answer from retrieved material in one final generation rather than drafting the same analysis twice.
4. **Verify locally and in staging before rollout.** Review actual sample answers against a rubric for relevance, both positions, accurate use of authorities, context, uncertainty, and disclaimer. Test the API response contract, saved turn persistence, and current frontend rendering. Review the traces before enabling the path in production.

**Single-pass budget** means one final Gemini generation for an eligible reasoning response. Search classification and retrieval can involve additional work in the existing pipeline. Count those operations separately and report both the final-generation count and the whole-route count. Free-tier quota and deployment latency must be assessed from the actual environment.

## Release checks

- An eligible criminal scenario and an eligible civil or contractual scenario each show relevant positions and a balanced synthesis.
- Ambiguous facts lead to an appropriately qualified answer or a clarifying question. Unsupported citations and section mappings are omitted or clearly flagged.
- An exact FAQ hit still avoids answer generation. A normal definition and an out-of-scope question keep their suitable existing behavior.
- Guest, saved-chat, document, and force-search regressions pass. A saved follow-up restores prior context and persists its response and sources.
- The tests assert call behavior and response shape. Human review checks the substance of each representative legal answer.

Track progress and completion in the [engineering task board](tasks.md#priority-2-single-pass-multi-perspective-judicial-reasoning).
