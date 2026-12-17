"""Deterministic guardrail helpers for user input and safe UI errors."""

from __future__ import annotations

from typing import Any

from student_helper.config import get_max_input_chars

EMPTY_INPUT_MESSAGE = "Please enter a question so I can help."
TOO_LONG_INPUT_MESSAGE = (
    "Your message is a bit too long. Please shorten it and ask one question at a time."
)
MISSING_CONFIG_MESSAGE = (
    "I'm not ready to answer yet because the model configuration is missing. "
    "Please set it up and try again."
)
GENERIC_RUNTIME_MESSAGE = (
    "Sorry, something went wrong while I was helping. Please try again in a moment."
)
CALL_LIMIT_MESSAGE = (
    "I couldn't finish safely because the request took too many steps. "
    "Please ask a simpler question or try again."
)


def validate_user_input(
    text: Any,
    max_chars: int | None = None,
) -> tuple[bool, str | None]:
    """Validate user input before invoking the agent.

    Returns:
        (True, None) when input is valid.
        (False, message) with a friendly user-facing message when invalid.
    """
    limit = get_max_input_chars() if max_chars is None else max_chars
    if not isinstance(limit, int) or limit < 1:
        limit = get_max_input_chars()

    if not isinstance(text, str):
        return False, EMPTY_INPUT_MESSAGE

    normalized = text.strip()
    if not normalized:
        return False, EMPTY_INPUT_MESSAGE

    if len(normalized) > limit:
        return False, TOO_LONG_INPUT_MESSAGE

    return True, None


def _contains_secret_like_text(message: str) -> bool:
    lowered = message.lower()
    secret_markers = (
        "api_key",
        "apikey",
        "openai_api_key",
        "sk-",
        "bearer ",
        "authorization",
        "dotenv",
    )
    return any(marker in lowered for marker in secret_markers)


def _is_call_limit_error(error: Exception) -> bool:
    """Detect call/loop limit errors without depending on hard imports."""
    name = type(error).__name__.lower()
    module = type(error).__module__.lower()
    text = f"{name} {module} {str(error).lower()}"

    if "modelcalllimitexceedederror" in name or "toolcalllimitexceedederror" in name:
        return True
    if "graphrecursionerror" in name:
        return True
    if "call limit" in text or "recursion limit" in text:
        return True
    if "tool_call_limit" in module or "model_call_limit" in module:
        return True
    return False


def safe_user_error_message(error: Exception) -> str:
    """Map internal errors to a clean, user-friendly message.

    This intentionally avoids exposing raw exception text, secrets, or tracebacks.
    """
    if isinstance(error, ValueError):
        message = str(error)
        if "MODEL" in message.upper() or "environment variable" in message.lower():
            return MISSING_CONFIG_MESSAGE
        # For other validation-style errors, keep a generic safe response.
        return GENERIC_RUNTIME_MESSAGE

    if _is_call_limit_error(error):
        return CALL_LIMIT_MESSAGE

    message = str(error)
    if _contains_secret_like_text(message):
        return GENERIC_RUNTIME_MESSAGE

    return GENERIC_RUNTIME_MESSAGE
