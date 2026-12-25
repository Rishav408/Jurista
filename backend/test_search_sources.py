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

    @patch("search_tool.DDGS")
    def test_structured_fallback_keeps_the_source_links_and_excerpts(self, ddgs):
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
    def test_rejects_unrelated_suggestions_and_respects_explicit_site(self, ddgs):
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
