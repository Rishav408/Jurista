"""Validate and publish the reviewed landmark judgment catalog to Supabase."""

import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

import requests

from config import Config
from faq_cache import MODEL, embed_text, supabase_post
from precedents import lookup_precedents

CATALOG_PATH = Path(__file__).with_name("fixtures") / "landmark_precedents.json"
TEXT_FIELDS = {"slug", "case_name", "citation", "legal_doctrine", "key_holding", "judgment_url"}


def load_catalog() -> list[dict]:
    rows = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not 50 <= len(rows) <= 70:
        raise ValueError("Expected 50–70 landmark judgments")
    for row in rows:
        if (
            not isinstance(row, dict)
            or row.keys() != TEXT_FIELDS | {"year"}
            or not all(isinstance(row[field], str) and row[field].strip() for field in TEXT_FIELDS)
            or type(row["year"]) is not int
            or row["year"] < 1950
            or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", row["slug"])
        ):
            raise ValueError("Invalid catalog record")
        url = urlsplit(row["judgment_url"])
        if url.scheme != "https" or not url.hostname or url.username or url.password or not url.path.strip("/"):
            raise ValueError(f"Invalid judgment link for {row['slug']}")
    for field in ("slug", "citation", "judgment_url"):
        if len({row[field] for row in rows}) != len(rows):
            raise ValueError(f"Duplicate catalog {field}")
    return rows


def publish_catalog(rows: list[dict]) -> None:
    if not Config.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is required to embed the catalog")
    # Check the target migration before using any embedding quota.
    lookup_precedents(rows[0]["citation"], limit=1)
    embedded_rows = []
    for row in rows:
        content = f"{row['case_name']} {row['citation']}\n{row['legal_doctrine']}\n{row['key_holding']}"
        embedding = embed_text(
            f"title: {row['case_name']} | text: {content}", timeout=(3, 20)
        )
        embedded_rows.append({**row, "embedding_model": MODEL, "embedding": embedding})

    # One PostgREST upsert is atomic. Reruns update the existing rows by slug.
    supabase_post(
        "landmark_precedents?on_conflict=slug", embedded_rows,
        prefer="resolution=merge-duplicates,return=minimal", timeout=(3, 30),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Validate the catalog locally")
    args = parser.parse_args()
    try:
        rows = load_catalog()
        if not args.dry_run:
            publish_catalog(rows)
    except (OSError, ValueError, KeyError, TypeError, requests.RequestException) as error:
        response = getattr(error, "response", None)
        status = f" (HTTP {response.status_code})" if response is not None else ""
        detail = str(error) if type(error) is ValueError else type(error).__name__
        print(f"Landmark catalog failed: {detail}{status}", file=sys.stderr)
        return 1
    action = "Validated" if args.dry_run else "Published"
    print(f"{action} {len(rows)} landmark judgments.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
