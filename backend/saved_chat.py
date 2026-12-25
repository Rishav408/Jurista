"""Authenticated chat turns backed by Supabase row-level security."""

import logging
from typing import Literal
from uuid import UUID

from flask import Blueprint, jsonify, request
from pydantic import BaseModel, ConfigDict, Field, ValidationError
import requests

from config import Config
from faq_cache import lookup_faq, supabase_post
from gemini_chain import gemini_chain
from intelligent_search import intelligent_search

logger = logging.getLogger(__name__)
saved_chat_bp = Blueprint("saved_chat", __name__)


class SavedChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    thread_id: UUID
    turn_id: UUID
    query: str = Field(min_length=1, max_length=4000)
    mode: Literal["intelligent", "document", "force_search"] = "intelligent"
    context: str | None = Field(default=None, max_length=50000)


def _generate_reply(turn: SavedChatRequest, history: list[dict]) -> dict:
    if turn.mode == "document":
        return gemini_chain.chat_with_context(turn.query, turn.context, history=history)
    if turn.mode == "force_search":
        return intelligent_search.force_search_chat(turn.query, history=history)
    if not history:
        cached = lookup_faq(turn.query)
        if cached:
            return {**cached, "cached": True}
    return intelligent_search.intelligent_chat(turn.query, history=history)


def _reply_metadata(reply: dict, mode: str) -> dict:
    metadata = {
        "model": reply.get("model"),
        "cached": reply.get("cached", False),
        "sources": [
            source for source in reply.get("sources") or []
            if isinstance(source, dict) and isinstance(source.get("url"), str)
            and source["url"].startswith(("https://", "http://"))
        ],
    }
    if mode == "document":
        metadata.update(searchUsed=False, searchReason="document_context")
    elif reply.get("search_decision"):
        metadata.update(searchUsed=reply.get("search_used", False),
                        searchReason=reply["search_decision"].get("reason"),
                        enhanced=reply.get("enhanced", False),
                        searchMethod=reply.get("search_method"))
    return metadata


def _error(message: str, status: int):
    return jsonify(success=False, error=message), status


@saved_chat_bp.post("/chat/saved")
def saved_chat():
    authorization = request.authorization
    if not authorization or authorization.type != "bearer" or not authorization.token:
        return _error("Sign in to use saved chats.", 401)

    try:
        turn = SavedChatRequest.model_validate(request.get_json(silent=True))
    except ValidationError:
        return _error("Invalid saved chat request.", 400)
    if (turn.mode == "document") != bool(turn.context):
        return _error("Document mode requires document context.", 400)

    payload = {"target_thread": str(turn.thread_id), "requested_turn": str(turn.turn_id)}
    try:
        snapshot = supabase_post(
            "rpc/jurista_get_chat_context",
            {**payload, "history_limit": max(2, min(40, Config.CONVERSATION_MEMORY_SIZE * 2))},
            access_token=authorization.token,
        ).json()
        if snapshot is None:
            return _error("Chat not found.", 404)
        if snapshot["existing_reply"]:
            if snapshot["existing_question"] != turn.query:
                return _error("This message has already been used.", 409)
            return jsonify(success=True, data=snapshot["existing_reply"])

        reply = _generate_reply(turn, snapshot["history"])
        answer = reply["response"].strip()
        if not answer:
            return _error("No answer was generated. Please try again.", 502)
        # The saved user message excludes the extracted attachment text.
        return jsonify(success=True, data=supabase_post("rpc/jurista_save_chat_turn", {
            **payload,
            "verified_owner": snapshot["owner_id"],
            "expected_revision": snapshot["revision"],
            "question": turn.query,
            "answer": answer,
            "answer_metadata": _reply_metadata(reply, turn.mode),
            "suggested_title": turn.query[:40].strip(),
        }).json())
    except requests.HTTPError as error:
        status = error.response.status_code
        if status in (401, 403):
            return _error("Your saved chat session could not be authorized. Sign in again.", 401)
        if status == 409:
            return _error("This chat changed on another device. Review the latest messages and try again.", 409)
        if status == 404 and "PT404" in error.response.text:
            return _error("Chat not found.", 404)
        logger.warning("Saved chat provider returned HTTP %s", status)
        return _error("Saved chat is temporarily unavailable. Please try again.", 503)
    except (requests.RequestException, ValueError, KeyError) as error:
        logger.warning("Saved chat data request failed (%s)", type(error).__name__)
        return _error("Saved chat is temporarily unavailable. Please try again.", 503)
    except Exception as error:
        logger.error("Saved chat generation failed (%s)", type(error).__name__)
        return _error("Could not generate an answer. Please try again.", 502)
