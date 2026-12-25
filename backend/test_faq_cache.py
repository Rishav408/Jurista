"""FAQ cache regression tests with no external traffic."""

import logging
import unittest
from unittest.mock import Mock, patch

import requests

from faq_cache import Config, DIMENSIONS, MODEL, embed_question, lookup_faq

FAQ = {"answer": "Article 21 protects life and personal liberty.",
       "sources": [{"title": "Constitution of India", "url": "https://example.test/article-21"}]}


class LookupTests(unittest.TestCase):
    def setUp(self):
        settings = patch.multiple(
            Config, ENABLE_FAQ_CACHE=True, SUPABASE_URL="https://supabase.example.test",
            SUPABASE_KEY="sb_secret_test", GEMINI_API_KEY="test-key", FAQ_CACHE_MIN_SIMILARITY="",
        )
        settings.start()
        self.addCleanup(settings.stop)
        http = patch("faq_cache.requests.post")
        self.post = http.start()
        self.addCleanup(http.stop)
        self.post.return_value.json.return_value = [FAQ]

    def test_exact_match_uses_only_supabase(self):
        hit = lookup_faq("  What is Article 21?  ")
        self.assertEqual(hit, {"response": FAQ["answer"], "sources": FAQ["sources"]})
        self.post.assert_called_once()
        _, call = self.post.call_args
        self.assertEqual(call["headers"], {"apikey": "sb_secret_test"})
        self.assertEqual(call["json"]["faq_slug"], "constitution-article-21")
        self.assertNotIn("query_embedding", call["json"])

    def test_public_paraphrase_is_embedded_and_lookup_stays_in_its_scope(self):
        Config.FAQ_CACHE_MIN_SIMILARITY = "0.87"
        gemini = Mock()
        vector = [1.0] + [0.0] * (DIMENSIONS - 1)
        gemini.json.return_value = {"embedding": {"values": vector}}
        supabase = Mock()
        supabase.json.return_value = [FAQ]
        self.post.side_effect = [gemini, supabase]

        self.assertIsNotNone(lookup_faq("What does Article 21 protect?"))
        embedding, cache = self.post.call_args_list
        self.assertIn(f"/{MODEL}:embedContent", embedding.args[0])
        self.assertEqual(embedding.kwargs["json"]["outputDimensionality"], DIMENSIONS)
        self.assertEqual(cache.kwargs["json"]["faq_slug"], "constitution-article-21")
        self.assertEqual(cache.kwargs["json"]["query_embedding"], vector)
        self.assertEqual(cache.kwargs["json"]["min_similarity"], 0.87)

    def test_paraphrase_requires_a_configured_threshold(self):
        for threshold in ("", "not-a-number", "nan", "1.1", "0"):
            with self.subTest(threshold=threshold):
                Config.FAQ_CACHE_MIN_SIMILARITY = threshold
                self.assertIsNone(lookup_faq("What does Article 21 protect?"))
        self.post.assert_not_called()

    def test_scope_bypasses_other_articles_comparisons_private_and_current_questions(self):
        Config.FAQ_CACHE_MIN_SIMILARITY = "0.87"
        for query in (
            "What is Article 21A?", "Compare Articles 14 and 21", "What is Article 21 in Nepal?",
            "What is Article 21 in 2026?", "What is Article 21? My name is Ananya.",
            "What does Article 21 not protect?", "I was detained. What is Article 21?",
        ):
            with self.subTest(query=query):
                self.assertIsNone(lookup_faq(query))
        self.post.assert_not_called()

    def test_missing_config_or_disabled_cache_skips_network(self):
        Config.ENABLE_FAQ_CACHE = False
        self.assertIsNone(lookup_faq("What is Article 21?"))
        Config.ENABLE_FAQ_CACHE = True
        Config.SUPABASE_KEY = ""
        self.assertIsNone(lookup_faq("What is Article 21?"))
        self.post.assert_not_called()

    def test_timeout_no_row_or_bad_response_are_misses(self):
        self.post.side_effect = requests.Timeout
        self.assertIsNone(lookup_faq("What is Article 21?"))
        self.post.side_effect = None
        for payload in ([], [{"answer": ""}], {"error": "unavailable"}):
            self.post.return_value.json.return_value = payload
            self.assertIsNone(lookup_faq("What is Article 21?"))

    def test_embedding_rejects_wrong_dimensions(self):
        self.post.return_value.json.return_value = {"embedding": {"values": [1.0]}}
        with self.assertRaises(ValueError):
            embed_question("what is article 21")


class RouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(Config, "GEMINI_API_KEY", "local-test-placeholder"):
            from main import create_app
            from routes import gemini_chain
            with patch("logging.FileHandler", return_value=logging.NullHandler()):
                cls.app = create_app()
            cls.gemini = gemini_chain

    def setUp(self):
        self.client = self.app.test_client()
        self.addCleanup(self.gemini.memories.clear)
        self.addCleanup(self.gemini.conversation_chains.clear)

    @patch.object(Config, "ENABLE_FAQ_CACHE", True)
    @patch("routes.lookup_faq", return_value={"response": FAQ["answer"], "sources": FAQ["sources"]})
    def test_cache_hit_returns_sources_and_writes_first_turn_to_memory(self, lookup):
        for route in ("/api/chat", "/api/chat/intelligent"):
            with self.subTest(route=route):
                payload = {"query": "What is Article 21?", "session_id": route, "allow_faq_cache": True}
                response = self.client.post(route, json=payload)
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.json["data"]["cached"])
                self.assertEqual(response.json["data"]["sources"], FAQ["sources"])
                self.assertEqual(self.gemini.get_conversation_history(route)["message_count"], 2)
                with patch("routes.gemini_chain.chat", return_value={"response": "follow-up"}), patch(
                    "routes.intelligent_search.intelligent_chat", return_value={"response": "follow-up"}
                ):
                    followup = self.client.post(route, json=payload)
                    self.assertEqual(followup.json["data"]["response"], "follow-up")
        self.assertEqual(lookup.call_count, 2)

    def test_disabled_cache_misses_and_other_chat_paths_use_existing_behavior(self):
        normal = {
            "/api/chat": ("routes.gemini_chain.chat", {}),
            "/api/chat/intelligent": ("routes.intelligent_search.intelligent_chat", {}),
            "/api/chat/force-search": ("routes.intelligent_search.force_search_chat", {}),
        }
        for route, (handler, fields) in normal.items():
            with self.subTest(route=route), patch.object(Config, "ENABLE_FAQ_CACHE", False), patch(
                "routes.lookup_faq"
            ) as lookup, patch(handler, return_value={"response": "normal"}):
                payload = {"query": "What is Article 21?", "session_id": "new", "allow_faq_cache": True, **fields}
                self.assertEqual(self.client.post(route, json=payload).json["data"], {"response": "normal"})
                lookup.assert_not_called()

        with patch.object(Config, "ENABLE_FAQ_CACHE", True), patch("routes.lookup_faq", return_value=None) as lookup:
            for route, handler, additional in (
                ("/api/chat", "gemini_chain.chat_with_context", {"context": "some document"}),
                ("/api/chat/force-search", "intelligent_search.force_search_chat", {}),
                ("/api/chat/intelligent", "intelligent_search.intelligent_chat", {"allow_faq_cache": False}),
            ):
                with self.subTest(route=route), patch(f"routes.{handler}", return_value={"response": "normal"}):
                    payload = {"query": "What is Article 21?", "session_id": "new",
                               "allow_faq_cache": True, **additional}
                    self.assertEqual(self.client.post(route, json=payload).json["data"], {"response": "normal"})
            lookup.assert_not_called()
            with patch("routes.intelligent_search.intelligent_chat", return_value={"response": "miss"}):
                payload = {"query": "What is Article 21?", "session_id": "new", "allow_faq_cache": True}
                self.assertEqual(
                    self.client.post("/api/chat/intelligent", json=payload).json["data"], {"response": "miss"}
                )
            lookup.assert_called_once()


if __name__ == "__main__":
    unittest.main()
