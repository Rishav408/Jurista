"""Find Indian Kanoon judgments and read bounded excerpts from their direct pages."""

from functools import lru_cache
import logging
import re
from time import monotonic
from urllib.robotparser import RobotFileParser

from bs4 import BeautifulSoup
import requests

from precedents import CASE_CITATION, VERSUS, case_terms, matches_case_scope

logger = logging.getLogger(__name__)
BASE_URL = "https://indiankanoon.org"
USER_AGENT = "Jurista"
DOCUMENT_PATH = re.compile(r"/(?:doc|docfragment)/([1-9][0-9]{0,19})/(?:\?[^\s]*)?")
DECISION_YEAR = re.compile(r"\bon \d{1,2} [A-Za-z]+,? ((?:19|20)\d{2})\s*$", re.IGNORECASE)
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
def _robots(hour: int) -> RobotFileParser:
    rules = RobotFileParser()
    rules.parse(_fetch("/robots.txt").decode("utf-8").splitlines())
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
    year = DECISION_YEAR.search(title)
    if not year or not re.search(r"\b(?:supreme court|high court)\b", court, re.IGNORECASE):
        return None
    citations = judgment.select_one(".doc_citations")
    citation = citations.get_text(" ", strip=True) if citations else ""
    if not matches_case_scope(query, court, int(year[1]), title, citation):
        return None

    passages = []
    for block in judgment.find_all(["p", "pre", "blockquote"], recursive=False):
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


def search_judgments(query: str) -> list[dict]:
    """Use case search for discovery, then require readable and relevant judgment pages."""
    terms = case_terms(query)
    reference = CASE_CITATION.search(query)
    if not terms and not reference:
        return []
    parties = VERSUS.split(query.lower(), maxsplit=1)
    words = list(dict.fromkeys(word for word in re.findall(r"\b[^\W_]+\b", parties[0].lower()) if word in terms))
    search_text = " ".join(words[:16])
    if reference:
        search_text = f'"{reference[0]}"'
    elif len(parties) == 2 and words:
        search_text = '"' + " ".join(words[-5:]) + '"'
    if not search_text:
        return []
    try:
        rules = _robots(int(monotonic() // 3600))
        if not rules.can_fetch(USER_AGENT, BASE_URL + "/search/"):
            return []
        court_query = query.lower()
        filters = "supremecourt" if "supreme court" in court_query and "high court" not in court_query else "judgments"
        page = BeautifulSoup(
            _fetch("/search/", {"formInput": f"{search_text} doctypes:{filters}"}),
            "lxml", from_encoding="utf-8",
        )
    except (requests.RequestException, ValueError) as error:
        logger.warning("Indian Kanoon search unavailable (%s)", type(error).__name__)
        return []

    candidates = {}
    for result in page.select(".result"):
        for link in result.select("a[href]"):
            match = DOCUMENT_PATH.fullmatch(link["href"])
            if match:
                path = f"/doc/{match[1]}/"
                if rules.can_fetch(USER_AGENT, BASE_URL + path):
                    candidates[path] = None
                break
    judgments = []
    for path in list(candidates)[:4]:
        try:
            judgment = _judgment(path, query, terms)
        except (requests.RequestException, ValueError) as error:
            logger.warning("Indian Kanoon judgment unavailable (%s)", type(error).__name__)
            continue
        if judgment:
            judgments.append(judgment)
            if reference or len(parties) == 2 or len(judgments) == 2:
                break
    return judgments
