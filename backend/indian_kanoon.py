"""Find Indian Kanoon judgments and read bounded excerpts from their direct pages."""

from functools import lru_cache
import logging
import re
from time import monotonic
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

from bs4 import BeautifulSoup
from ddgs import DDGS
import requests

from config import Config
from precedents import CASE_CITATION, VERSUS, case_terms, matches_case_scope

logger = logging.getLogger(__name__)
BASE_URL = "https://indiankanoon.org"
API_URL = "https://api.indiankanoon.org"
USER_AGENT = "Jurista"
DOCUMENT_PATH = re.compile(r"/(?:doc|docfragment)/([1-9][0-9]{0,19})/(?:\?[^\s]*)?")
DECISION_YEAR = re.compile(r"\bon \d{1,2} [A-Za-z]+,? ((?:19|20)\d{2})\s*$", re.IGNORECASE)
INDEXED_YEAR = re.compile(
    r"\b(?:[A-Z][a-z]{2,8} \d{1,2}|\d{1,2} [A-Z][a-z]{2,8}),? ((?:19|20)\d{2})\b"
)
INDEXED_COURT = re.compile(
    r"\b(?:Supreme Court of India|[A-Za-z]+(?: [A-Za-z]+)? High Court|High Court of [A-Za-z]+)\b",
    re.IGNORECASE,
)
HOLDING_SIGNAL = re.compile(
    r"\b(?:we (?:hold|conclude|answer|accordingly)|our conclusion|is (?:allowed|dismissed)|"
    r"the reference is answered|we may summarise|is a condition precedent)\b", re.IGNORECASE,
)
FETCH_TIMEOUT = (2, 6)
MAX_RESPONSE_BYTES = 1_500_000


def _fetch(path: str, params: dict | None = None) -> bytes:
    with requests.get(
        BASE_URL + path, params=params, headers={"User-Agent": USER_AGENT},
        timeout=FETCH_TIMEOUT, allow_redirects=False, stream=True,
    ) as response:
        response.raise_for_status()
        if response.status_code != 200:
            raise ValueError("Unexpected Indian Kanoon response status")
        data = bytearray()
        for chunk in response.iter_content(chunk_size=16384):
            data.extend(chunk)
            if len(data) > MAX_RESPONSE_BYTES:
                raise ValueError("Indian Kanoon response exceeds size limit")
        return bytes(data)


@lru_cache(maxsize=1)
def _robots(hour: int) -> RobotFileParser | None:
    rules = RobotFileParser()
    try:
        rules.parse(_fetch("/robots.txt").decode("utf-8").splitlines())
    except requests.HTTPError as error:
        response = error.response
        if response is None or response.status_code not in {403, 404, 410}:
            raise
        # RFC 9309 §2.3.1.3 treats an unavailable robots resource separately.
        # Use the public search index only and avoid fetching any document pages.
        logger.warning("Indian Kanoon crawler rules unavailable (HTTP %s)", response.status_code)
        return None
    return rules


def _judgment(path: str, query: str, terms: set[str]) -> dict | None:
    page = BeautifulSoup(_fetch(path), "lxml", from_encoding="utf-8")
    judgment = page.select_one(".judgments")
    if judgment is None:
        return None
    heading = judgment.select_one(".doc_title")
    court_heading = judgment.select_one(".docsource_main")
    if heading is None or court_heading is None:
        return None
    title = heading.get_text(" ", strip=True)
    court = court_heading.get_text(" ", strip=True)
    citations = judgment.select_one(".doc_citations")
    citation = citations.get_text(" ", strip=True) if citations else ""
    blocks = judgment.find_all(["p", "pre", "blockquote"], recursive=False)
    return _case_source(path, query, terms, title, court, citation, blocks)


def _case_source(path: str, query: str, terms: set[str], title: str, court: str,
                 citation: str, blocks: list) -> dict | None:
    year = DECISION_YEAR.search(title)
    if not year or not re.search(r"\b(?:supreme court|high court)\b", court, re.IGNORECASE):
        return None
    if not matches_case_scope(query, court, int(year[1]), title, citation):
        return None

    passages = []
    for block in blocks:
        paragraphs = re.split(r"\n\s*\n", block.get_text(" ", strip=True))
        for paragraph in paragraphs:
            text = " ".join(paragraph.split())
            if len(text) >= 90:
                signal = HOLDING_SIGNAL.search(text)
                score = len(case_terms(text) & terms) + (2 if signal else 0)
                start = max(0, signal.start() - 150) if signal else 0
                passages.append((score, text[start:start + 900]))
    passages.sort(key=lambda passage: passage[0], reverse=True)
    if not passages:
        return None
    if not CASE_CITATION.search(query) and len(
        terms & case_terms(title + " " + " ".join(text for _, text in passages[:2]))
    ) < min(len(terms), 2):
        return None
    excerpts = "\n\n".join(text for _, text in passages[:2])
    return {
        "title": title, "url": BASE_URL + path,
        "description": f"{court}\n{citation}\nJudgment excerpts:\n{excerpts}",
    }


def _api_post(path: str, params: dict | None = None) -> dict:
    response = requests.post(
        API_URL + path, params=params, headers={
            "Authorization": f"Token {Config.INDIAN_KANOON_API_TOKEN}", "Accept": "application/json",
        }, timeout=FETCH_TIMEOUT, allow_redirects=False,
    )
    response.raise_for_status()
    if response.status_code != 200:
        raise ValueError("Unexpected Indian Kanoon API response")
    return response.json()


def _api_judgments(search_text: str, query: str, terms: set[str], limit: int) -> list[dict]:
    judgments = []
    try:
        results = _api_post("/search/", {"formInput": search_text, "pagenum": 0}).get("docs", [])
        for result in results[:4]:
            identifier = str(result.get("tid", ""))
            if not re.fullmatch(r"[1-9][0-9]{0,19}", identifier):
                continue
            title = BeautifulSoup(result.get("title") or "", "lxml").get_text(" ", strip=True)
            court = BeautifulSoup(result.get("docsource") or "", "lxml").get_text(" ", strip=True)
            year = DECISION_YEAR.search(title)
            if not year or not re.search(r"\b(?:supreme court|high court)\b", court, re.IGNORECASE):
                continue
            if not CASE_CITATION.search(query) and not matches_case_scope(query, court, int(year[1]), title, ""):
                continue
            path = f"/doc/{identifier}/"
            data = _api_post(path)
            page = BeautifulSoup(data.get("doc") or "", "lxml")
            citations = page.select_one(".doc_citations")
            citation = citations.get_text(" ", strip=True) if citations else ""
            evidence = _case_source(path, query, terms, title, court, citation, page.find_all(["p", "pre", "blockquote"]))
            if evidence:
                judgments.append(evidence)
                if len(judgments) == limit:
                    break
    except (requests.RequestException, ValueError, TypeError, AttributeError) as error:
        response = getattr(error, "response", None)
        status = f"HTTP {response.status_code}" if response is not None else type(error).__name__
        logger.warning("Indian Kanoon API unavailable (%s)", status)
    return judgments


def _indexed_judgments(search_text: str, query: str, terms: set[str], limit: int) -> list[dict]:
    """Discover direct documents in a search index if Indian Kanoon cannot be read."""
    client = DDGS(timeout=5)
    for backend in ("yahoo", "startpage", "duckduckgo"):
        try:
            results = client.text(f"site:indiankanoon.org {search_text}", backend=backend, max_results=6)
        except Exception as error:
            logger.warning("Indian Kanoon index search via %s unavailable (%s)", backend, type(error).__name__)
            continue
        judgments = {}
        for result in results:
            try:
                url = urlsplit(result.get("href") or "")
            except ValueError:
                continue
            match = DOCUMENT_PATH.fullmatch(url.path)
            if (
                url.scheme not in {"https", "http"} or url.netloc.lower() not in {"indiankanoon.org", "www.indiankanoon.org"}
                or not url.path.startswith("/doc/") or not match
            ):
                continue
            title = " ".join((result.get("title") or "").split())
            snippet = " ".join((result.get("body") or "").split())
            url = f"{BASE_URL}/doc/{match[1]}/"
            source = _indexed_source(title, snippet, url, query, terms)
            if source:
                judgments[url] = source
            if len(judgments) == limit:
                break
        if judgments:
            return list(judgments.values())
    return []


def _indexed_source(title: str, snippet: str, url: str, query: str, terms: set[str]) -> dict | None:
    if not title or not snippet:
        return None
    identity = f"{title} {snippet[:450]}"
    year = INDEXED_YEAR.search(identity)
    court = INDEXED_COURT.search(identity)
    if not year or not court or "daily orders" in identity.lower():
        return None
    if not matches_case_scope(query, court[0], int(year[1]), title, snippet):
        return None
    if not CASE_CITATION.search(query) and len(case_terms(identity) & terms) < min(len(terms), 2):
        return None
    title = re.sub(r"\s+(?:on \d{1,2}(?: [A-Z][a-z]+,? \d{4})?\s*\.{0,3}|[-|] Indian Kanoon)$", "", title)
    return {
        "title": title, "url": url, "indexed": True,
        "description": f"{court[0]}, {year[1]}\nIndexed excerpt from Indian Kanoon: {snippet[:900]}",
    }


def search_judgments(query: str) -> list[dict]:
    """Prefer readable judgments and use indexed document links when needed."""
    terms = case_terms(query)
    reference = CASE_CITATION.search(query)
    if not terms and not reference:
        return []
    parties = VERSUS.split(query, maxsplit=1)
    words = list(dict.fromkeys(word for word in re.findall(r"\b[^\W_]+\b", parties[0]) if word.lower() in terms))
    search_text = " ".join(words[:16])
    if reference:
        search_text = f'"{reference[0]}"'
    elif len(parties) == 2 and words:
        search_text = '"' + " ".join(words[-5:]) + '"'
    if not search_text:
        return []
    limit = 1 if reference or len(parties) == 2 else 2
    court_query = query.lower()
    filters = "supremecourt" if "supreme court" in court_query and "high court" not in court_query else "judgments"
    form_input = f"{search_text} doctypes:{filters}"
    if Config.INDIAN_KANOON_API_TOKEN:
        judgments = _api_judgments(form_input, query, terms, limit)
        if judgments:
            return judgments
    stage = "robots.txt"
    try:
        rules = _robots(int(monotonic() // 3600))
        if rules is not None and not rules.can_fetch(USER_AGENT, BASE_URL + "/search/"):
            return _indexed_judgments(search_text, query, terms, limit)
        stage = "search"
        page = BeautifulSoup(
            _fetch("/search/", {"formInput": form_input}),
            "lxml", from_encoding="utf-8",
        )
    except (requests.RequestException, ValueError) as error:
        response = getattr(error, "response", None)
        status = f"HTTP {response.status_code}" if response is not None else type(error).__name__
        logger.warning("Indian Kanoon public %s unavailable (%s)", stage, status)
        return _indexed_judgments(search_text, query, terms, limit)

    candidates = {}
    summaries = {}
    for result in page.select(".result"):
        for link in result.select("a[href]"):
            match = DOCUMENT_PATH.fullmatch(link["href"])
            if match:
                path = f"/doc/{match[1]}/"
                if rules is None:
                    court = result.select_one(".docsource")
                    excerpt = result.select_one(".headline")
                    if court and excerpt:
                        title = link.get_text(" ", strip=True)
                        snippet = f"{court.get_text(' ', strip=True)} {excerpt.get_text(' ', strip=True)}"
                        source = _indexed_source(title, snippet, BASE_URL + path, query, terms)
                        if source:
                            summaries[path] = source
                elif rules.can_fetch(USER_AGENT, BASE_URL + path):
                    candidates[path] = None
                break
        if len(summaries) == limit:
            break
    if summaries:
        return list(summaries.values())
    judgments = []
    for path in list(candidates)[:4]:
        try:
            judgment = _judgment(path, query, terms)
        except (requests.RequestException, ValueError) as error:
            logger.warning("Indian Kanoon judgment unavailable (%s)", type(error).__name__)
            continue
        if judgment:
            judgments.append(judgment)
            if len(judgments) == limit:
                break
    return judgments or _indexed_judgments(search_text, query, terms, limit)
