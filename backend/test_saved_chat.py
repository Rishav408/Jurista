import logging
import unittest
from unittest.mock import Mock, patch
from uuid import uuid4

import requests

from config import Config
from faq_cache import supabase_post


class SavedChatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(Config, "GEMINI_API_KEY", "local-test-placeholder"):
            from main import create_app
            with patch("logging.FileHandler", return_value=logging.NullHandler()):
                cls.app = create_app()

    def setUp(self):
        self.client = self.app.test_client()
        self.owner = str(uuid4())
        self.turn = {"thread_id": str(uuid4()), "turn_id": str(uuid4()), "query": "Follow up"}
        self.auth = {"Authorization": "Bearer signed-in-user-token"}

    def mock_snapshot(self, **snapshot):
        return Mock(**{"json.return_value": {
            "owner_id": self.owner, "revision": 0, "history": [],
            "existing_question": None, "existing_reply": None, **snapshot,
        }})

    @patch("saved_chat.supabase_post")
    @patch("saved_chat._generate_reply")
    def test_missing_bearer_and_inaccessible_thread_never_reach_the_model(self, generate, rpc):
        self.assertEqual(self.client.post("/api/chat/saved", json=self.turn).status_code, 401)
        rpc.assert_not_called()
        rpc.return_value.json.return_value = None
        self.assertEqual(self.client.post("/api/chat/saved", json=self.turn, headers=self.auth).status_code, 404)
        self.assertEqual(rpc.call_args.kwargs["access_token"], "signed-in-user-token")
        generate.assert_not_called()

    @patch("saved_chat.supabase_post")
    @patch("saved_chat.intelligent_search.intelligent_chat", return_value={"response": "The saved follow-up"})
    def test_restores_history_without_using_shared_memory_or_caching_followup(self, generate, rpc):
        history = [{"role": "user", "content": "Earlier question"}, {"role": "assistant", "content": "Earlier answer"}]
        rpc.side_effect = [self.mock_snapshot(revision=1, history=history),
                           Mock(**{"json.return_value": {"content": "The saved follow-up"}})]
        with patch("saved_chat.lookup_faq") as faq:
            result = self.client.post("/api/chat/saved", json=self.turn, headers=self.auth)
        self.assertEqual(result.status_code, 200)
        generate.assert_called_once_with(self.turn["query"], history=history)
        faq.assert_not_called()
        read, write = rpc.call_args_list
        self.assertEqual(read.kwargs["access_token"], "signed-in-user-token")
        self.assertEqual(write.args[1]["verified_owner"], self.owner)
        self.assertEqual(write.args[1]["expected_revision"], 1)
        self.assertNotIn("access_token", write.kwargs)

    @patch("saved_chat.supabase_post")
    @patch("saved_chat.lookup_faq", return_value={
        "response": "Reviewed FAQ",
        "sources": [{"title": "Constitution", "url": "https://example.test"}],
    })
    def test_first_turn_cache_hit_is_saved_with_its_source(self, faq, rpc):
        rpc.side_effect = [self.mock_snapshot(), Mock(**{"json.return_value": {"content": "Reviewed FAQ"}})]
        result = self.client.post("/api/chat/saved", json=self.turn, headers=self.auth)
        self.assertEqual(result.status_code, 200)
        faq.assert_called_once_with(self.turn["query"])
        stored = rpc.call_args.args[1]
        self.assertTrue(stored["answer_metadata"]["cached"])
        self.assertEqual(stored["answer_metadata"]["sources"][0]["url"], "https://example.test")

    @patch("saved_chat.supabase_post")
    @patch("saved_chat.gemini_chain.chat_with_context", return_value={"response": "Document answer"})
    def test_document_context_is_used_for_generation_without_saving_raw_attachment(self, generate, rpc):
        rpc.side_effect = [self.mock_snapshot(), Mock(**{"json.return_value": {"content": "Document answer"}})]
        turn = {**self.turn, "context": "Synthetic attachment", "mode": "document"}
        result = self.client.post("/api/chat/saved", json=turn, headers=self.auth)
        self.assertEqual(result.status_code, 200)
        generate.assert_called_once_with(turn["query"], turn["context"], history=[])
        stored = rpc.call_args.args[1]
        self.assertEqual(stored["question"], turn["query"])
        self.assertNotIn(turn["context"], str(stored))

    @patch("saved_chat.supabase_post")
    @patch("saved_chat._generate_reply")
    def test_retry_returns_the_same_saved_reply(self, generate, rpc):
        rpc.return_value = self.mock_snapshot(existing_question=self.turn["query"],
                                              existing_reply={"content": "Previously saved"})
        self.assertEqual(self.client.post("/api/chat/saved", json=self.turn, headers=self.auth).json["data"],
                         {"content": "Previously saved"})
        self.assertEqual(self.client.post("/api/chat/saved", json={**self.turn, "query": "Other"},
                                          headers=self.auth).status_code, 409)
        generate.assert_not_called()

    @patch.multiple(Config, SUPABASE_URL="https://supabase.example.test", SUPABASE_KEY="sb_secret_server",
                    SUPABASE_PUBLISHABLE_KEY="sb_publishable_test")
    @patch("faq_cache.requests.post")
    def test_owner_lookup_uses_public_key_and_user_bearer(self, post):
        supabase_post("rpc/jurista_get_chat_context", {}, access_token="user-access-token")
        self.assertEqual(post.call_args.kwargs["headers"], {
            "apikey": "sb_publishable_test", "Authorization": "Bearer user-access-token",
        })
        supabase_post("rpc/jurista_save_chat_turn", {})
        self.assertEqual(post.call_args.kwargs["headers"], {"apikey": "sb_secret_server"})

    @patch("saved_chat.supabase_post")
    @patch("saved_chat._generate_reply", return_value={"response": "Conflicting answer"})
    def test_concurrent_change_is_reported_instead_of_returning_unsaved_reply(self, generate, rpc):
        error_response = requests.Response()
        error_response.status_code = 409
        rpc.side_effect = [self.mock_snapshot(), requests.HTTPError(response=error_response)]
        self.assertEqual(self.client.post("/api/chat/saved", json=self.turn, headers=self.auth).status_code, 409)


if __name__ == "__main__":
    unittest.main()
