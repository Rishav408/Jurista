"""Live retrieval of named central Acts from India Code's public catalog."""

from html import unescape
import logging
import re
from uuid import UUID

import requests


logger = logging.getLogger(__name__)
BASE_URL = "https://indiacode.gov.in"
ACT_ENDINGS = {"act", "code", "sanhita", "ordinance"}


def search_acts(query: str, limit: int, timeout: int) -> list[dict[str, str]]:
    """Find official records for titles mentioned in the query, with any specified year."""
    sites = re.findall(r"(?:^|\s)site:([\w.-]+)", query.lower())
    if sites and any(site not in {"indiacode.gov.in", "www.indiacode.gov.in"} for site in sites):
        return []
    words = re.findall(r"[^\W_]+", re.sub(r"\bsite:\S+", "", query.lower()))
    titles = {}
    for end, word in enumerate(words):
        if word not in ACT_ENDINGS:
            continue
        next_word = words[end + 1] if end + 1 < len(words) else ""
        year = next_word if re.fullmatch(r"\d{4}", next_word) else None
        for start in range(max(0, end - 7), end):
            name = " ".join(words[start:end + 1]).removeprefix("the ")
            if name != word:
                titles.setdefault(name, set()).add(year)
    if not titles or len(titles) > 32:
        return []

    phrases = list(dict.fromkeys(
        f'"{name} {year}"' if year else f'"{name}"'
        for name, years in titles.items() for year in sorted(years, key=lambda value: value or "")
    ))
    try:
        response = requests.get(
            f"{BASE_URL}/server/api/discover/search/objects",
            params={"query": f"title:({' OR '.join(phrases)})", "size": 20, "dsoType": "item"},
            timeout=(3, min(6, timeout)),
        )
        response.raise_for_status()
        records = response.json()["_embedded"]["searchResult"]["_embedded"].get("objects", [])
    except (requests.RequestException, ValueError, KeyError, TypeError, AttributeError) as error:
        logger.warning("India Code search unavailable (%s)", type(error).__name__)
        return []

    matches = {}
    for record in records:
        item = record.get("_embedded", {}).get("indexableObject", {})
        metadata = item.get("metadata", {})
        if (_metadata(metadata, "dc.identifier.collection") != "ACT"
                or not _metadata(metadata, "dc.identifier.act_id").startswith("AC_CEN_")):
            continue
        title = unescape(item.get("name") or "").strip()
        title_words = " ".join(re.findall(r"[^\W_]+", title.lower())).removeprefix("the ")
        name, _, year = title_words.rpartition(" ")
        if not re.fullmatch(r"\d{4}", year):
            continue
        requested_years = titles.get(name, set())
        if not (None in requested_years or year in requested_years):
            continue
        try:
            item_id = UUID(item.get("uuid") or "")
        except (TypeError, ValueError, AttributeError):
            continue
        abstract = _metadata(metadata, "dc.description.abstract")
        long_title = _metadata(metadata, "dc.title.long_title")
        evidence = " ".join(unescape(abstract or long_title).split())[:1800]
        if _metadata(metadata, "dc.identifier.repealed").lower() == "true":
            evidence = f"India Code marks this Act as repealed. {evidence}".strip()
        source = {
            "title": title,
            "url": f"{BASE_URL}/items/{item_id}",
            "description": evidence or f"Official India Code catalog record for {title}.",
        }
        if title_words not in matches or len(evidence) > matches[title_words][0]:
            matches[title_words] = (len(evidence), source)

    return [source for _, source in list(matches.values())[:limit]]


def _metadata(metadata: dict, field: str) -> str:
    values = metadata.get(field) or []
    return (values[0].get("value") or "") if values else ""
