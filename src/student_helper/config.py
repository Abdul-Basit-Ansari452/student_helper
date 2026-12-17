"""Configuration loading for the Student Helper agent."""

from __future__ import annotations

import os

from dotenv import load_dotenv

# Load environment variables from a local .env file when present.
load_dotenv()

DEFAULT_MODEL_ENV_VAR = "MODEL"
DEFAULT_MAX_INPUT_CHARS = 500
MAX_INPUT_CHARS_ENV_VAR = "MAX_INPUT_CHARS"
DEFAULT_MAX_MODEL_CALLS = 8
MAX_MODEL_CALLS_ENV_VAR = "MAX_MODEL_CALLS"
DEFAULT_MAX_TOOL_CALLS = 8
MAX_TOOL_CALLS_ENV_VAR = "MAX_TOOL_CALLS"
DEFAULT_RECURSION_LIMIT = 25
RECURSION_LIMIT_ENV_VAR = "RECURSION_LIMIT"


def _get_positive_int_env(env_var: str, default: int) -> int:
    """Read a positive integer from env with a safe fallback."""
    raw_value = os.getenv(env_var)
    if raw_value is None or not raw_value.strip():
        return default
    try:
        parsed = int(raw_value.strip())
    except ValueError:
        return default
    if parsed < 1:
        return default
    return parsed


def get_model_name(env_var: str = DEFAULT_MODEL_ENV_VAR) -> str:
    """Return the configured model name using LangChain provider-model string format.

    The value is read from the environment (for example, ``MODEL=openai:gpt-4o-mini``).
    Raises a clear error when the configuration is missing.
    """
    model_name = os.getenv(env_var, "").strip()
    if not model_name:
        raise ValueError(
            f"Missing {env_var} environment variable. "
            "Set it in your .env file using LangChain's provider-model string format "
            "(for example: openai:gpt-4o-mini)."
        )
    return model_name


def get_max_input_chars(
    env_var: str = MAX_INPUT_CHARS_ENV_VAR,
    default: int = DEFAULT_MAX_INPUT_CHARS,
) -> int:
    """Return the max allowed user input length for guardrails.

    Uses a safe fallback when the env var is missing or invalid.
    """
    return _get_positive_int_env(env_var, default)


def get_max_model_calls(
    env_var: str = MAX_MODEL_CALLS_ENV_VAR,
    default: int = DEFAULT_MAX_MODEL_CALLS,
) -> int:
    """Return the max number of model calls allowed per agent run."""
    return _get_positive_int_env(env_var, default)


def get_max_tool_calls(
    env_var: str = MAX_TOOL_CALLS_ENV_VAR,
    default: int = DEFAULT_MAX_TOOL_CALLS,
) -> int:
    """Return the max number of tool calls allowed per agent run."""
    return _get_positive_int_env(env_var, default)


def get_recursion_limit(
    env_var: str = RECURSION_LIMIT_ENV_VAR,
    default: int = DEFAULT_RECURSION_LIMIT,
) -> int:
    """Return the runtime recursion limit used as a loop-safety fallback."""
    return _get_positive_int_env(env_var, default)
