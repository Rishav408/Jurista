"""Publish the curated FAQ catalog to Supabase. Run after applying the migration."""

import argparse
from datetime import date, datetime, time, timezone
import sys

import requests

from faq_cache import CATALOG_VERSION, MODEL, embed_question, supabase_post

CONSTITUTION_PDF = (
    "https://www.legislative.gov.in/static/uploads/2025/08/"
    "b9a933fb88c0a5afba254256bc55a3f0.pdf"
)
DISCLAIMER = "\n\n*For general legal information. Consult a qualified advocate for advice on a specific situation.*"
CATALOG = {
    14: (
        "Article 14 of the Constitution of India guarantees equality before the law "
        "and equal protection of the laws. It requires the State to extend these "
        "protections to every person within India.",
        37,
    ),
    21: (
        "Article 21 of the Constitution of India protects life and personal liberty. "
        "It says a person may be deprived of either only through a procedure "
        "established by law.",
        42,
    ),
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expires-on", type=date.fromisoformat, required=True,
                        help="Review deadline (YYYY-MM-DD, midnight UTC)")
    args = parser.parse_args()
    expires_at = datetime.combine(args.expires_on, time.min, tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        parser.error("--expires-on must be in the future")

    try:
        rows = []
        for article, (answer, page) in CATALOG.items():
            question = f"what is article {article}"
            rows.append({
                "slug": f"constitution-article-{article}",
                "catalog_version": CATALOG_VERSION,
                "question": question,
                "answer": answer + DISCLAIMER,
                "sources": [{
                    "title": f"Constitution of India · Article {article}",
                    "url": f"{CONSTITUTION_PDF}#page={page}",
                }],
                "embedding_model": MODEL,
                "embedding": embed_question(question),
                "expires_at": expires_at.isoformat(),
            })
        supabase_post("jurista_faq_cache?on_conflict=slug", rows,
                      prefer="resolution=merge-duplicates,return=minimal")
    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        response = getattr(error, "response", None)
        status = f" (HTTP {response.status_code})" if response is not None else ""
        print(f"FAQ catalog publish failed: {type(error).__name__}{status}", file=sys.stderr)
        return 1
    print(f"Published {len(rows)} reviewed FAQs. They expire {expires_at.isoformat()}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
