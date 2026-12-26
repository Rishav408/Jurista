"""Look up reviewed landmark judgments and match the requested case scope."""

from datetime import date
import re
from urllib.parse import urlsplit

from faq_cache import MODEL, embed_text, supabase_post

CASE_CITATION = re.compile(
    r"\(?\b(?:19|20)\d{2}\)?\s+(?:\d+\s+SCC\s+\d+|INSC\s+\d+)"
    r"|\bAIR\s+(?:19|20)\d{2}\s+SC\s+\d+\b"
    r"|\b(?:19|20)\d{2}\s+Supp\s*\(\d+\)\s+SCC\s+\d+\b",
    re.IGNORECASE,
)
CASE_REQUEST = re.compile(
    r"\b(?:case[ -]law|case\s+citations?|court\s+decisions?|precedents?|judg(?:e)?ments?|"
    r"leading cases?|landmark cases?|which case|rulings?|v(?:s)?\.|versus)(?=\W|$)",
    re.IGNORECASE,
)
VERSUS = re.compile(r"\s+(?:v\.?|vs\.?|versus)\s+", re.IGNORECASE)
COMMON_WORDS = frozenset("""
    about after an and any are as at be by case cases cite cited court decision decisions did
    do does explain find for from give had has have held high hold holding how in india indian is it judgment
    judgement judgments judgements latest law leading landmark me of on or precedents precedent
    recent regarding rulings ruling say search should supreme tell that the their them this
    summarize summary through to under up versus was were what when where which who will with would
""".split())


def case_terms(text: str) -> set[str]:
    return set(re.findall(r"\b[^\W_]{3,}\b", text.lower())) - COMMON_WORDS


def matches_case_scope(query: str, court: str, year: int, title: str, citation: str) -> bool:
    """Reject results outside a court, date, citation or party specified by the request."""
    query = query.lower()
    court = court.lower()
    high_court = "high court" in query
    supreme_court = "supreme court" in query
    if high_court and not supreme_court:
        if "high court" not in court:
            return False
        venue = re.search(r"\b(\w+) high court\b", query)
        if venue and venue[1] not in COMMON_WORDS and venue[1] not in court:
            return False
    if supreme_court and not high_court and "supreme court" not in court:
        return False
    if re.search(r"\b(?:recent|latest)\b", query) and year < date.today().year - 2:
        return False
    decided = re.search(r"\b(?:decided in|judg(?:e)?ments? (?:in|from|of)) ((?:19|20)\d{2})\b", query)
    if decided and year != int(decided[1]):
        return False

    reference = CASE_CITATION.search(query)
    if reference:
        normalized = re.sub(r"[^a-z0-9]", "", reference[0])
        return normalized in re.sub(r"[^a-z0-9]", "", citation.lower())
    parties = VERSUS.split(query, maxsplit=1)
    if len(parties) == 2:
        name = re.findall(r"\b[^\W\d_]{3,}\b", parties[0])
        identifiers = [word for word in name if word not in COMMON_WORDS | {"ltd", "limited", "ors"}]
        return not identifiers or identifiers[-1] in case_terms(title)
    return True


def direct_judgment_url(url: str) -> bool:
    try:
        parsed = urlsplit(url)
        return (
            parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username
            and not parsed.password and bool(parsed.path.strip("/"))
            and "/search" not in parsed.path.lower()
            and not any(char.isspace() or char in "<>\\" for char in url)
        )
    except ValueError:
        return False


def lookup_precedents(
    search_text: str, *, limit: int = 3, semantic_threshold: float | None = None
) -> list[dict]:
    """Search case names, citations and topics. Use semantic search if requested and needed."""
    search_text = " ".join(search_text.split())
    if not search_text:
        return []
    if len(search_text) > 500 or not 1 <= limit <= 10:
        raise ValueError("Precedent search requires up to 500 characters and a limit of 1–10")
    if semantic_threshold is not None and not 0 < semantic_threshold <= 1:
        raise ValueError("Semantic threshold must be above 0 and at most 1")

    endpoint = "rpc/match_landmark_precedents"
    payload = {"search_text": search_text, "match_count": limit}
    matches = supabase_post(endpoint, payload).json()
    if matches or semantic_threshold is None:
        return matches

    payload.update(
        query_embedding=embed_text(f"task: search result | query: {search_text}"),
        model_name=MODEL,
        min_similarity=semantic_threshold,
    )
    return supabase_post(endpoint, payload).json()
