"""Priority 2 route and prompt regressions using synthetic legal scenarios."""

import json
import logging
from pathlib import Path
import unittest
from unittest.mock import Mock, patch
from uuid import uuid4

from langchain_community.llms.fake import FakeListLLM
from langchain_core.pydantic_v1 import Field

from config import Config

FIXTURES = json.loads(
    (Path(__file__).parent / "fixtures" / "priority_2_reasoning.json").read_text(encoding="utf-8")
)
FINAL_ANSWER = "A generated final answer for the synthetic fixture."
SOURCE = {"title": "Synthetic case note", "url": "https://example.test/case-note"}


class RecordingLLM(FakeListLLM):
    prompts: list[str] = Field(default_factory=list)

    def _call(self, prompt, *args, **kwargs):
        self.prompts.append(prompt)
        return super()._call(prompt, *args, **kwargs)


class ReasoningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(Config, "GEMINI_API_KEY", "local-test-placeholder"):
            from main import create_app
            from gemini_chain import gemini_chain
            from intelligent_search import intelligent_search

            with patch("logging.FileHandler", return_value=logging.NullHandler()):
                cls.app = create_app()
            cls.gemini = gemini_chain
            cls.search = intelligent_search

    def setUp(self):
        self.client = self.app.test_client()
        self.llm = RecordingLLM(responses=[FINAL_ANSWER])
        for target, name, value in (
            (Config, "ENABLE_MULTI_PERSPECTIVE_REASONING", True),
            (Config, "ENABLE_FAQ_CACHE", True),
            (self.gemini, "llm", self.llm),
            (self.search, "decision_chain", Mock()),
            (self.search, "synthesis_chain", Mock()),
        ):
            setting = patch.object(target, name, value)
            setting.start()
            self.addCleanup(setting.stop)
        self.addCleanup(self.gemini.memories.clear)
        self.addCleanup(self.gemini.conversation_chains.clear)

    def test_plain_chat_uses_one_final_call_and_lets_the_model_choose_the_format(self):
        for label in ("criminal_dispute", "civil_dispute", "missing_facts", "simple_definition"):
            with self.subTest(label=label):
                before = len(self.llm.prompts)
                query = FIXTURES[label]["question"]
                response = self.client.post("/api/chat", json={"query": query, "session_id": label})
                self.assertEqual(response.json["data"]["response"], FINAL_ANSWER)
                self.assertEqual(len(self.llm.prompts), before + 1)
                prompt = self.llm.prompts[-1]
                self.assertIn(query, prompt)
                self.assertIn("answer in one to three", prompt)
                self.assertIn("ask one focused question", prompt)
                self.assertIn("strongest relevant position for each side", prompt)
                self.assertIn("if the supplied evidence directly supports", prompt)

    @patch("intelligent_search.search_tool.search_and_synthesize")
    def test_automatic_and_forced_search_supply_sources_before_one_answer(self, retrieve):
        fixture = FIXTURES["search_dispute"]
        retrieve.return_value = {"search_response": fixture["evidence"], "sources": [SOURCE],
                                 "search_method": "duckduckgo"}
        self.search.decision_chain.run.return_value = "YES - recent"

        for path in ("/api/chat/intelligent", "/api/chat/force-search"):
            with self.subTest(path=path):
                before = len(self.llm.prompts)
                result = self.client.post(path, json={"query": fixture["question"], "session_id": path})
                self.assertEqual(result.status_code, 200)
                data = result.json["data"]
                self.assertTrue(data["search_used"])
                self.assertEqual(data["response"], FINAL_ANSWER)
                self.assertEqual(data["sources"], [SOURCE])
                self.assertEqual(len(self.llm.prompts), before + 1)
                self.assertIn(fixture["evidence"], self.llm.prompts[-1])
                self.assertIn(SOURCE["url"], self.llm.prompts[-1])
                self.assertNotIn("original_response", data)
                memory = self.gemini.get_conversation_history(path)["conversation_history"]
                self.assertEqual([entry["content"] for entry in memory], [fixture["question"], FINAL_ANSWER])
        self.assertEqual(retrieve.call_count, 2)
        self.search.decision_chain.run.assert_called_once()
        self.search.synthesis_chain.run.assert_not_called()

    @patch("intelligent_search.search_tool.search_and_synthesize")
    def test_failed_or_placeholder_search_does_not_claim_live_grounding(self, retrieve):
        retrieve.side_effect = [
            RuntimeError("unavailable"),
            {"search_response": "Web search temporarily unavailable", "search_method": "fallback"},
            {"search_response": "A result without a source URL", "search_method": "duckduckgo"},
        ]
        for index in range(3):
            result = self.client.post("/api/chat/force-search", json={
                "query": FIXTURES["search_dispute"]["question"], "session_id": f"fallback-{index}",
            })
            self.assertFalse(result.json["data"]["search_used"])
            self.assertNotIn("sources", result.json["data"])
            self.assertIn('"web_results": null', self.llm.prompts[-1])
        self.assertEqual(len(self.llm.prompts), 3)

    @patch("routes.lookup_faq", return_value={"response": "Reviewed FAQ", "sources": [SOURCE]})
    def test_reviewed_faq_bypasses_reasoning_and_search(self, lookup):
        query = FIXTURES["reviewed_faq"]["question"]
        result = self.client.post("/api/chat/intelligent", json={
            "query": query, "session_id": "faq", "allow_faq_cache": True,
        })
        self.assertTrue(result.json["data"]["cached"])
        self.assertEqual(result.json["data"]["sources"], [SOURCE])
        lookup.assert_called_once_with(query)
        self.assertEqual(self.llm.prompts, [])
        self.search.decision_chain.run.assert_not_called()

    @patch("saved_chat.supabase_post")
    @patch("saved_chat.lookup_faq", return_value={"response": "Reviewed FAQ", "sources": [SOURCE]})
    def test_saved_faq_keeps_cache_metadata_without_generating(self, lookup, rpc):
        rpc.side_effect = [
            Mock(**{"json.return_value": {
                "owner_id": str(uuid4()), "revision": 0, "history": [], "existing_reply": None,
            }}),
            Mock(**{"json.return_value": {"content": "Reviewed FAQ"}}),
        ]
        query = FIXTURES["reviewed_faq"]["question"]
        result = self.client.post("/api/chat/saved", headers={"Authorization": "Bearer fixture"}, json={
            "thread_id": str(uuid4()), "turn_id": str(uuid4()), "query": query,
        })
        self.assertEqual(result.status_code, 200)
        lookup.assert_called_once_with(query)
        self.assertTrue(rpc.call_args.args[1]["answer_metadata"]["cached"])
        self.assertEqual(rpc.call_args.args[1]["answer_metadata"]["sources"], [SOURCE])
        self.assertEqual(self.llm.prompts, [])

    @patch("intelligent_search.search_tool.search_and_synthesize")
    def test_automatic_no_search_uses_one_answer_and_no_retrieval(self, retrieve):
        self.search.decision_chain.run.return_value = "NO - definition"
        result = self.client.post("/api/chat/intelligent", json={
            "query": FIXTURES["simple_definition"]["question"], "session_id": "definition",
        })
        self.assertEqual(result.json["data"]["response"], FINAL_ANSWER)
        self.assertFalse(result.json["data"]["search_used"])
        self.search.decision_chain.run.assert_called_once()
        retrieve.assert_not_called()
        self.assertEqual(len(self.llm.prompts), 1)

    def test_document_is_evidence_for_only_the_current_turn(self):
        fixture = FIXTURES["document_dispute"]
        result = self.client.post("/api/chat", json={
            "query": fixture["question"], "context": fixture["document"], "session_id": "document",
        })
        self.assertTrue(result.json["data"]["context_used"])
        self.assertEqual(len(self.llm.prompts), 1)
        self.assertIn(fixture["document"], self.llm.prompts[0])
        self.client.post("/api/chat", json={"query": "Define jurisdiction.", "session_id": "document"})
        self.assertNotIn(fixture["document"], self.llm.prompts[1])

    @patch("saved_chat.supabase_post")
    @patch("intelligent_search.search_tool.search_and_synthesize")
    def test_saved_followup_restores_context_and_persists_final_answer_with_sources(self, retrieve, rpc):
        fixture = FIXTURES["saved_followup"]
        retrieve.return_value = {"search_response": "Synthetic research excerpt", "sources": [SOURCE]}
        rpc.side_effect = [
            Mock(**{"json.return_value": {
                "owner_id": str(uuid4()), "revision": 1, "history": fixture["history"],
                "existing_reply": None,
            }}),
            Mock(**{"json.return_value": {"content": FINAL_ANSWER}}),
        ]
        response = self.client.post("/api/chat/saved", headers={"Authorization": "Bearer fixture"}, json={
            "thread_id": str(uuid4()), "turn_id": str(uuid4()), "query": fixture["question"],
            "mode": "force_search",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(self.llm.prompts), 1)
        for message in fixture["history"]:
            self.assertIn(message["content"], self.llm.prompts[0])
        saved = rpc.call_args.args[1]
        self.assertEqual(saved["answer"], FINAL_ANSWER)
        self.assertEqual(saved["answer_metadata"]["sources"], [SOURCE])
        self.assertEqual(saved["expected_revision"], 1)
        self.assertEqual(self.gemini.memories, {})

    @patch.object(Config, "ENABLE_MULTI_PERSPECTIVE_REASONING", False)
    @patch("intelligent_search.search_tool.search_and_synthesize")
    def test_disabled_flag_preserves_baseline_search_and_synthesis(self, retrieve):
        self.search.decision_chain.run.return_value = "YES - recent"
        self.search.synthesis_chain.run.return_value = "Baseline synthesis"
        retrieve.return_value = {"search_response": "Evidence", "sources": [SOURCE]}
        result = self.client.post("/api/chat/intelligent", json={
            "query": FIXTURES["search_dispute"]["question"], "session_id": "old",
        })
        self.assertEqual(result.json["data"]["response"], "Baseline synthesis")
        self.assertEqual(result.json["data"]["original_response"], FINAL_ANSWER)
        self.assertEqual(result.json["data"]["sources"], [SOURCE])
        self.search.decision_chain.run.assert_called_once()
        self.search.synthesis_chain.run.assert_called_once()
        self.assertEqual(len(self.llm.prompts), 1)
        self.assertNotIn("Choose the answer shape", self.llm.prompts[0])


if __name__ == "__main__":
    unittest.main()
