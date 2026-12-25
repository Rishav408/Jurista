"""Regressions for structured web results used as chat citations."""

import unittest
from unittest.mock import patch

from config import Config


class SearchSourcesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(Config, "GEMINI_API_KEY", "local-test-placeholder"):
            from search_tool import search_tool
            cls.search = search_tool

    @patch("india_code.requests.get")
    @patch("search_tool.DDGS")
    def test_official_catalog_uses_matching_central_act_and_requested_year(self, ddgs, get):
        def record(title, item_id, act_id, summary):
            return {"_embedded": {"indexableObject": {
                "name": title, "uuid": item_id,
                "metadata": {
                    "dc.identifier.act_id": [{"value": act_id}],
                    "dc.identifier.collection": [{"value": "ACT"}],
                    "dc.description.abstract": [{"value": summary}],
                },
            }}}

        item_id = "97c9d4a8-49d2-4606-8023-090fb5021f70"
        get.return_value.json.return_value = {"_embedded": {"searchResult": {"_embedded": {"objects": [
            record("The Consumer Protection Act, 1986", "8de14a52-594f-47cf-b298-c4517935cf26", "AC_CEN_old", "Older Act"),
            record("The Consumer Protection Act, 2019", "8de14a52-594f-47cf-b298-c4517935cf26", "AC_MH_duplicate", "Local copy"),
            record("The Consumer Protection Act, 2019", item_id, "AC_CEN_current", "Catalog summary &amp; scope"),
        ]}}}}

        result = self.search.search_and_synthesize("What does the Consumer Protection Act, 2019 cover?")
        ddgs.assert_not_called()
        self.assertIn('"consumer protection act 2019"', get.call_args.kwargs["params"]["query"])
        self.assertEqual(result["search_method"], "india_code")
        self.assertEqual(result["sources"], [{
            "title": "The Consumer Protection Act, 2019",
            "url": f"https://indiacode.gov.in/items/{item_id}",
            "description": "Catalog summary & scope",
        }])

    @patch("search_tool.DDGS")
    @patch("india_code.requests.get")
    def test_structured_fallback_keeps_the_source_links_and_excerpts(self, get, ddgs):
        from requests import Timeout

        get.side_effect = Timeout()
        official = {
            "title": "Indian Contract Act",
            "href": "https://example.test/contract-act",
            "body": "An excerpt associated with the linked official record.",
        }
        ddgs.return_value.text.side_effect = [
            RuntimeError("DuckDuckGo unavailable"),
            [
                {"title": "No URL", "body": "Text without a link."},
                {"title": "No excerpt", "href": "https://example.test/only-title"},
                {"title": "Unsafe URL", "href": "javascript:alert(1)", "body": "Never expose this."},
                official,
                official,
            ],
        ]

        result = self.search.search_and_synthesize("Indian Contract Act", max_results=3)
        calls = ddgs.return_value.text.call_args_list
        self.assertEqual([call.kwargs["backend"] for call in calls], ["duckduckgo", "yahoo"])
        self.assertTrue(all(call.kwargs["max_results"] == 3 for call in calls))
        self.assertEqual(result["sources"], [{
            "title": official["title"], "url": official["href"], "description": official["body"],
        }])
        self.assertIn(official["href"], result["search_response"])
        self.assertIn(official["body"], result["search_response"])
        self.assertEqual(result["search_method"], "yahoo_fallback")
        self.assertTrue(result["search_used"])

    @patch("search_tool.DDGS")
    def test_results_without_citation_links_are_not_reported_as_a_hit(self, ddgs):
        ddgs.return_value.text.return_value = [{"title": "Heading", "body": "No link to verify."}]
        result = self.search.search_and_synthesize("Synthetic query")
        self.assertFalse(result["search_used"])
        self.assertEqual(result["search_method"], "fallback")
        self.assertEqual(result["sources"], [])

    @patch("search_tool.DDGS")
    @patch("search_tool.search_acts", return_value=[])
    def test_rejects_unrelated_suggestions_and_respects_explicit_site(self, search_acts, ddgs):
        ddgs.return_value.text.return_value = [
            {"title": "India",
             "href": "https://en.wikipedia.org/wiki/India",
             "body": "A country in South Asia."},
            {"title": "Indian Contract Act",
             "href": "https://guide.example/contract-act",
             "body": "An excerpt from an unofficial site."},
            {"title": "The Indian Contract Act, 1872",
             "href": "https://www.indiacode.gov.in/items/contract-act",
             "body": "Official record."},
        ]
        result = self.search.simple_search("Indian Contract Act site:indiacode.gov.in")
        self.assertEqual([source["url"] for source in result["sources"]], [
            "https://www.indiacode.gov.in/items/contract-act",
        ])

        ddgs.return_value.text.return_value = [ddgs.return_value.text.return_value[0]]
        result = self.search.simple_search("Indian Contract Act 1872 India Code official text")
        self.assertEqual(result["sources"], [])


if __name__ == "__main__":
    unittest.main()
