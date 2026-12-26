import os
import unittest
from unittest.mock import Mock, call, patch

import requests

from config import Config
from indian_kanoon import _robots, search_judgments
from precedents import lookup_precedents
from seed_precedents import load_catalog, publish_catalog

ARNESH_LINK = "https://aphc.gov.in/docs/imp_judgements/Arnesh%20Kumar%20Vs.%20State%20of%20Bihar.pdf"
TEST_QUERIES = (
    ("(2014) 8 SCC 273", "arnesh-kumar"),
    ("mechanical arrest 498A", "arnesh-kumar"),
    ("custodial safeguards arrest memo", "d-k-basu"),
    ("mandatory FIR registration cognizable offences", "lalita-kumari"),
    ("duration of anticipatory bail", "sushila-aggarwal"),
    ("K.S. Puttaswamy v. Union of India", "puttaswamy-privacy"),
    ("(2019) 1 SCC 1", "puttaswamy-aadhaar"),
    ("IT Act Section 66A", "shreya-singhal"),
    ("internet shutdown suspension orders", "anuradha-bhasin"),
    ("daughters coparcenary birth", "vineeta-sharma"),
)


class PrecedentTests(unittest.TestCase):
    @patch("indian_kanoon.DDGS")
    @patch("indian_kanoon._fetch", side_effect=requests.HTTPError(response=Mock(status_code=403)))
    def test_kanoon_denial_falls_back_to_indexed_direct_judgment(self, fetch, index):
        _robots.cache_clear()
        self.addCleanup(_robots.cache_clear)
        excerpt = (
            "Jul 14, 2020 · Supreme Court of India Arjun Panditrao Khotkar vs Kailash "
            "Kushanrao Gorantyal on 14 July, 2020"
        )
        document = {"title": "Arjun Panditrao Khotkar vs Kailash Kushanrao Gorantyal on 14 ...", "body": excerpt}
        index.return_value.text.return_value = [
            {**document, "href": "https://indiankanoon.org/search/?formInput=Arjun"},
            {**document, "href": "https://indiankanoon.org.example.test/doc/172105947/"},
            {**document, "href": "https://indiankanoon.org/doc/172105947/"},
        ]
        sources = search_judgments("Summarize the judgment in Arjun Panditrao Khotkar v. Kailash Kushanrao Gorantyal.")
        self.assertEqual([source["url"] for source in sources], ["https://indiankanoon.org/doc/172105947/"])
        self.assertTrue(sources[0]["indexed"])
        self.assertIn("Indexed excerpt from Indian Kanoon", sources[0]["description"])
        self.assertEqual(fetch.call_args_list, [
            call("/robots.txt"),
            call("/search/", {"formInput": '"Arjun Panditrao Khotkar" doctypes:judgments'}),
        ])
        index.return_value.text.assert_called_once_with(
            'site:indiankanoon.org "Arjun Panditrao Khotkar"', backend="yahoo", max_results=6,
        )

    @patch("indian_kanoon.DDGS")
    @patch("indian_kanoon._fetch")
    def test_public_search_with_unavailable_robots_reads_search_results_only(self, fetch, index):
        _robots.cache_clear()
        self.addCleanup(_robots.cache_clear)
        fetch.side_effect = [
            requests.HTTPError(response=Mock(status_code=403)),
            b"""<div class="result">
                <a href="/docfragment/172105947/?formInput=Arjun">
                  Arjun Panditrao Khotkar vs Kailash Kushanrao Gorantyal on 14 July, 2020
                </a>
                <div class="headline">Equivalent citations: AIR 2020 SUPREME COURT 4908</div>
                <span class="docsource">Supreme Court of India</span>
            </div>""",
        ]
        sources = search_judgments("Summarize the judgment in Arjun Panditrao Khotkar v. Kailash Kushanrao Gorantyal.")
        self.assertEqual([source["url"] for source in sources], ["https://indiankanoon.org/doc/172105947/"])
        self.assertTrue(sources[0]["indexed"])
        self.assertEqual(fetch.call_count, 2)
        index.assert_not_called()

    @patch.object(Config, "INDIAN_KANOON_API_TOKEN", "test-token")
    @patch("indian_kanoon._fetch")
    @patch("indian_kanoon.requests.post")
    def test_official_kanoon_api_returns_the_direct_judgment(self, post, public_fetch):
        title = "Arjun Panditrao Khotkar vs Kailash Kushanrao Gorantyal on 14 July, 2020"
        search = Mock(status_code=200)
        search.json.return_value = {
            "docs": [{"tid": 172105947, "title": title, "docsource": "Supreme Court of India"}],
        }
        judgment = Mock(status_code=200)
        judgment.json.return_value = {
            "doc": "<p>The certificate required by Section 65B is a condition of admissibility "
                   "for the electronic evidence under consideration.</p>",
        }
        post.side_effect = [search, judgment]
        sources = search_judgments("Summarize the judgment in Arjun Panditrao Khotkar v. Kailash Kushanrao Gorantyal.")
        self.assertEqual([source["url"] for source in sources], ["https://indiankanoon.org/doc/172105947/"])
        self.assertIn("condition of admissibility", sources[0]["description"])
        self.assertEqual(post.call_args_list[0].args, ("https://api.indiankanoon.org/search/",))
        self.assertEqual(post.call_args_list[1].args, ("https://api.indiankanoon.org/doc/172105947/",))
        self.assertEqual(post.call_args.kwargs["headers"]["Authorization"], "Token test-token")
        public_fetch.assert_not_called()

    def test_catalog_contains_direct_judgment_links(self):
        rows = load_catalog()
        self.assertTrue(all("/search" not in row["judgment_url"] for row in rows))
        arnesh = next(row for row in rows if row["slug"] == "arnesh-kumar")
        self.assertEqual(arnesh["citation"], "(2014) 8 SCC 273")
        self.assertEqual(arnesh["judgment_url"], ARNESH_LINK)

    @patch("precedents.embed_text")
    @patch("precedents.supabase_post")
    def test_lookup_preserves_returned_judgment_link(self, post, embed):
        row = {"slug": "arnesh-kumar", "judgment_url": ARNESH_LINK}
        post.return_value.json.return_value = [row]
        self.assertEqual(lookup_precedents(" (2014)  8 SCC 273 ", limit=1, semantic_threshold=0.8), [row])
        post.assert_called_once_with(
            "rpc/match_landmark_precedents", {"search_text": "(2014) 8 SCC 273", "match_count": 1}
        )
        embed.assert_not_called()

    @patch("precedents.embed_text", return_value=[0.5] * 768)
    @patch("precedents.supabase_post")
    def test_semantic_lookup_requires_opt_in_and_a_lexical_miss(self, post, embed):
        post.return_value.json.return_value = []
        self.assertEqual(lookup_precedents("unrelated query"), [])
        embed.assert_not_called()
        row = {"slug": "arnesh-kumar", "judgment_url": ARNESH_LINK}
        post.side_effect = [Mock(**{"json.return_value": []}), Mock(**{"json.return_value": [row]})]
        self.assertEqual(lookup_precedents("detention safeguards", semantic_threshold=0.8), [row])
        embed.assert_called_once_with("task: search result | query: detention safeguards")
        self.assertEqual(post.call_args.args[1]["min_similarity"], 0.8)

    @patch("seed_precedents.Config.GEMINI_API_KEY", "test")
    @patch("seed_precedents.lookup_precedents")
    @patch("seed_precedents.embed_text", return_value=[0.5] * 768)
    @patch("seed_precedents.supabase_post")
    def test_publish_upserts_the_complete_catalog(self, post, embed, lookup):
        rows = load_catalog()
        publish_catalog(rows)
        lookup.assert_called_once_with(rows[0]["citation"], limit=1)
        self.assertEqual(embed.call_count, len(rows))
        post.assert_called_once()
        path, payload = post.call_args.args
        self.assertEqual(path, "landmark_precedents?on_conflict=slug")
        self.assertEqual([row["judgment_url"] for row in payload], [row["judgment_url"] for row in rows])
        self.assertIn("resolution=merge-duplicates", post.call_args.kwargs["prefer"])


@unittest.skipUnless(os.environ.get("JURISTA_TEST_LIVE_PRECEDENTS") == "1", "Requires a seeded Supabase project")
class SupabasePrecedentTests(unittest.TestCase):
    def test_retrieves_expected_cases_and_direct_links(self):
        catalog = {row["slug"]: row for row in load_catalog()}
        for query, slug in TEST_QUERIES:
            with self.subTest(query=query):
                rows = lookup_precedents(query, limit=1)
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0]["slug"], slug)
                self.assertEqual(rows[0]["citation"], catalog[slug]["citation"])
                self.assertEqual(rows[0]["judgment_url"], catalog[slug]["judgment_url"])
        self.assertEqual(lookup_precedents("extraterrestrial telescope calibration"), [])


if __name__ == "__main__":
    unittest.main()
