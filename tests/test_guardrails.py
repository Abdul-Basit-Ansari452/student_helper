"""Deterministic tests for input and safety guardrails (Task 12/14)."""

from __future__ import annotations

from langgraph.errors import GraphRecursionError

from student_helper.agent import invoke_agent_safe
from student_helper.guardrails import (
    CALL_LIMIT_MESSAGE,
    EMPTY_INPUT_MESSAGE,
    GENERIC_RUNTIME_MESSAGE,
    MISSING_CONFIG_MESSAGE,
    TOO_LONG_INPUT_MESSAGE,
    safe_user_error_message,
    validate_user_input,
)


def test_empty_input_rejected() -> None:
    is_valid, message = validate_user_input("")
    assert is_valid is False
    assert message == EMPTY_INPUT_MESSAGE


def test_whitespace_only_input_rejected() -> None:
    is_valid, message = validate_user_input("   \n\t  ")
    assert is_valid is False
    assert message == EMPTY_INPUT_MESSAGE


def test_overly_long_input_rejected() -> None:
    long_text = "a" * 501
    is_valid, message = validate_user_input(long_text, max_chars=500)
    assert is_valid is False
    assert message == TOO_LONG_INPUT_MESSAGE


def test_valid_short_input_accepted() -> None:
    is_valid, message = validate_user_input("What is the schedule for Python Basics?")
    assert is_valid is True
    assert message is None


def test_safe_error_mapping_returns_friendly_message_no_secret_leakage() -> None:
    secret = "sk-THISSHOULDNTOUTPUT1234567890"
    err = RuntimeError(f"Provider failure with OPENAI_API_KEY={secret}")

    message = safe_user_error_message(err)

    assert message == GENERIC_RUNTIME_MESSAGE
    assert secret not in message
    assert "OPENAI_API_KEY" not in message
    assert "sk-" not in message


def test_safe_error_mapping_for_missing_model_config() -> None:
    err = ValueError("Missing MODEL environment variable. Set it in your .env file...")
    message = safe_user_error_message(err)
    assert message == MISSING_CONFIG_MESSAGE


def test_safe_error_mapping_for_call_limit_errors() -> None:
    recursion_error = GraphRecursionError("Recursion limit reached")
    assert safe_user_error_message(recursion_error) == CALL_LIMIT_MESSAGE

    try:
        from langchain.agents.middleware.model_call_limit import ModelCallLimitExceededError

        model_limit_error = ModelCallLimitExceededError(
            thread_limit=None,
            run_limit=1,
            thread_count=1,
            run_count=1,
            input_messages=[],
        )
        assert safe_user_error_message(model_limit_error) == CALL_LIMIT_MESSAGE
    except Exception:
        # If constructor signature differs, name-based detection should still work.
        class ModelCallLimitExceededError(Exception):
            pass

        assert safe_user_error_message(ModelCallLimitExceededError("limit")) == CALL_LIMIT_MESSAGE


def test_invoke_agent_safe_returns_friendly_message_on_runtime_failure() -> None:
    class FailingAgent:
        def invoke(self, *args, **kwargs):  # noqa: ANN002, ANN003
            raise RuntimeError("boom with OPENAI_API_KEY=sk-secretvalue")

    result = invoke_agent_safe(
        "What is an agent?",
        thread_id="test-thread",
        agent=FailingAgent(),
    )

    assert result["ok"] is False
    assert result["result"] is None
    assert result["error_message"] == GENERIC_RUNTIME_MESSAGE
    assert "sk-secretvalue" not in str(result["error_message"])


def test_invoke_agent_safe_returns_friendly_message_on_call_limit_failure() -> None:
    class LoopingAgent:
        def invoke(self, *args, **kwargs):  # noqa: ANN002, ANN003
            raise GraphRecursionError("Recursion limit reached")

    result = invoke_agent_safe(
        "Loop forever",
        thread_id="test-thread",
        agent=LoopingAgent(),
    )

    assert result["ok"] is False
    assert result["result"] is None
    assert result["error_message"] == CALL_LIMIT_MESSAGE
