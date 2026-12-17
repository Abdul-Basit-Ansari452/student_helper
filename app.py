"""Chainlit UI entrypoint for the Student Helper agent."""

from __future__ import annotations

from typing import Any

import chainlit as cl
from langgraph.checkpoint.memory import InMemorySaver

from student_helper.agent import build_agent, invoke_agent_safe
from student_helper.guardrails import safe_user_error_message, validate_user_input

_CHECKPOINTER = InMemorySaver()
_AGENT: Any | None = None


def _latest_ai_text(result: dict[str, Any]) -> str:
    """Extract the latest AI text message from an agent result."""
    messages = result.get("messages", [])
    for message in reversed(messages):
        msg_type = getattr(message, "type", None)
        content = getattr(message, "content", None)
        if msg_type == "ai" and isinstance(content, str) and content.strip():
            return content
        if isinstance(message, dict) and message.get("role") == "assistant":
            msg_content = message.get("content", "")
            if isinstance(msg_content, str) and msg_content.strip():
                return msg_content
    return "Sorry, I couldn't generate a response. Please try again."


def _get_or_build_agent() -> tuple[Any | None, str | None]:
    """Return a cached agent or build one with a friendly error on failure."""
    global _AGENT
    if _AGENT is not None:
        return _AGENT, None
    try:
        _AGENT = build_agent(checkpointer=_CHECKPOINTER)
        return _AGENT, None
    except Exception as error:  # Guardrail boundary: no raw error to UI.
        return None, safe_user_error_message(error)


@cl.on_chat_start
async def on_chat_start() -> None:
    """Initialize a chat session and show a welcome message."""
    thread_id = str(getattr(getattr(cl, "context", None), "session", None).id)
    if not thread_id or thread_id == "None":
        # Fallback for unexpected context shapes; session still gets a stable id.
        thread_id = f"session-{id(cl.user_session)}"
    cl.user_session.set("thread_id", thread_id)

    await cl.Message(
        content=(
            "Hi! I'm Student Helper, your friendly AI tutor.\n\n"
            "I can help with:\n"
            "- Course schedules\n"
            "- AI term definitions\n"
            "- Study-hour estimates\n"
            "- Study plans\n\n"
            "Ask me a question to get started."
        )
    ).send()


@cl.on_message
async def on_message(message: cl.Message) -> None:
    """Handle a user message with validation, guardrails, and agent invocation."""
    user_text = (message.content or "").strip()

    is_valid, validation_message = validate_user_input(user_text)
    if not is_valid:
        await cl.Message(content=validation_message or "Please enter a valid question.").send()
        return

    thread_id = cl.user_session.get("thread_id")
    if not isinstance(thread_id, str) or not thread_id.strip():
        thread_id = str(getattr(getattr(cl, "context", None), "session", None).id)
        cl.user_session.set("thread_id", thread_id)

    agent, init_error = _get_or_build_agent()
    if init_error:
        await cl.Message(content=init_error).send()
        return

    response = invoke_agent_safe(user_text, thread_id=thread_id, agent=agent)
    if not response.get("ok"):
        await cl.Message(
            content=response.get("error_message") or "Sorry, something went wrong. Please try again."
        ).send()
        return

    result = response.get("result")
    if not isinstance(result, dict):
        await cl.Message(content="Sorry, I couldn't generate a response. Please try again.").send()
        return

    await cl.Message(content=_latest_ai_text(result)).send()
