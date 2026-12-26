"""Optional cache for reviewed, standalone public questions."""

import logging
import math
import re

import requests

from config import Config

logger = logging.getLogger(__name__)
MODEL = "gemini-embedding-2"
DIMENSIONS = 768
CATALOG_VERSION = 1
TIMEOUT = (0.5, 1.5)

# Full question templates restrict the embedding request to public questions.
# A new topic needs a reviewed catalog entry and its own bounded scope here.
QUESTION_SCOPE = re.compile(
    r"(?:(?:what is|explain|define|tell me about) article (14|21)"
    r"|what (?:does|rights? does) article (14|21) "
    r"(?:say|mean(?: in simple terms)?|protect|guarantee|provide))"
    r"(?: (?:of|under|in) (?:the )?(?:indian constitution|constitution of india))?"
)


def embed_question(question: str) -> list[float]:
    """Compare question text symmetrically, using the same task for catalog and input."""
    return embed_text(f"task: sentence similarity | query: {question}")


def embed_text(text: str, *, timeout: tuple[float, float] = TIMEOUT) -> list[float]:
    """Embed text with the backend's configured Gemini model and dimensions."""
    result = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:embedContent",
        headers={"x-goog-api-key": Config.GEMINI_API_KEY},
        json={
            "content": {"parts": [{"text": text}]},
            "outputDimensionality": DIMENSIONS,
        },
        timeout=timeout,
    )
    result.raise_for_status()
    values = result.json()["embedding"]["values"]
    if (
        not isinstance(values, list)
        or len(values) != DIMENSIONS
        or not all(type(value) in (int, float) and math.isfinite(value) for value in values)
        or not any(values)
    ):
        raise ValueError("Unexpected Gemini embedding")
    return values


def supabase_post(path: str, payload: dict | list[dict], *, prefer: str | None = None,
                  access_token: str | None = None, timeout: tuple[float, float] = TIMEOUT):
    """Use the Data API as the signed-in user or as the backend service."""
    url = Config.SUPABASE_URL.rstrip("/")
    key = Config.SUPABASE_PUBLISHABLE_KEY if access_token else Config.SUPABASE_KEY
    if not url.startswith("https://") or not key:
        raise ValueError("Missing HTTPS Supabase configuration")
    headers = {"apikey": key}
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"
    elif key.startswith("eyJ"):  # Legacy JWT service_role key.
        headers["Authorization"] = f"Bearer {key}"
    if prefer:
        headers["Prefer"] = prefer
    result = requests.post(
        f"{url}/rest/v1/{path}", headers=headers, json=payload, timeout=timeout
    )
    result.raise_for_status()
    return result


def lookup_faq(query: str) -> dict | None:
    if (
        not Config.ENABLE_FAQ_CACHE
        or not Config.SUPABASE_URL.startswith("https://")
        or not Config.SUPABASE_KEY
        or not query.isascii()
        or len(query) > 160
    ):
        return None
    question = " ".join(query.split()).lower().removesuffix("?").rstrip()
    scope = QUESTION_SCOPE.fullmatch(question)
    if not scope:
        return None

    article = scope[1] or scope[2]
    payload = {
        "faq_slug": f"constitution-article-{article}",
        "faq_version": CATALOG_VERSION,
        "model_name": MODEL,
    }
    try:
        if question != f"what is article {article}":
            if not Config.FAQ_CACHE_MIN_SIMILARITY or not Config.GEMINI_API_KEY:
                return None
            threshold = float(Config.FAQ_CACHE_MIN_SIMILARITY)
            if not 0 < threshold <= 1:
                return None
            payload.update(query_embedding=embed_question(question), min_similarity=threshold)

        rows = supabase_post("rpc/jurista_lookup_faq", payload).json()
        if rows:
            answer = rows[0]["answer"]
            sources = rows[0]["sources"]
            if (
                isinstance(answer, str) and answer.strip()
                and isinstance(sources, list) and sources
                and all(
                    isinstance(source, dict)
                    and isinstance(source.get("url"), str)
                    and source["url"].startswith("https://")
                    for source in sources
                )
            ):
                return {"response": answer, "sources": sources}
    except (requests.RequestException, ValueError, KeyError, TypeError, IndexError) as error:
        # Avoid including request text or provider credentials in these logs.
        logger.warning("FAQ cache unavailable (%s)", type(error).__name__)
    return None
