"""Agent construction and invocation helpers for the Student Helper app."""

from __future__ import annotations

from typing import Any

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from student_helper.config import (
    get_max_model_calls,
    get_max_tool_calls,
    get_model_name,
    get_recursion_limit,
)
from student_helper.guardrails import safe_user_error_message
from student_helper.prompts import SYSTEM_PROMPT
from student_helper.schemas import StudyPlan
from student_helper.tools import course_schedule, define_term, study_hours


def _default_tools() -> list[Any]:
    """Return the v1 baseline tool set."""
    return [course_schedule, define_term, study_hours]


def _default_middleware() -> list[Any]:
    """Build default call/loop safety middleware for agent runs.

    Uses LangChain built-in call-limit middleware when available.
    """
    try:
        from langchain.agents.middleware import (
            ModelCallLimitMiddleware,
            ToolCallLimitMiddleware,
        )
    except Exception:
        return []

    return [
        ModelCallLimitMiddleware(run_limit=get_max_model_calls(), exit_behavior="error"),
        ToolCallLimitMiddleware(run_limit=get_max_tool_calls(), exit_behavior="error"),
    ]


def build_agent(
    *,
    model: str | None = None,
    checkpointer: InMemorySaver | None = None,
    response_format: Any = None,
    include_middleware: bool = True,
):
    """Build a LangChain v1 agent with tools, prompt, and memory checkpointer.

    Args:
        model: LangChain provider-model string. If omitted, reads from env config.
        checkpointer: Optional LangGraph checkpointer. Defaults to InMemorySaver.
        response_format: Optional structured output schema/format (e.g., StudyPlan).
        include_middleware: Whether to attach default call/loop safety middleware.
    """
    resolved_model = model or get_model_name()
    resolved_checkpointer = checkpointer or InMemorySaver()
    middleware = _default_middleware() if include_middleware else []
    return create_agent(
        model=resolved_model,
        tools=_default_tools(),
        system_prompt=SYSTEM_PROMPT,
        checkpointer=resolved_checkpointer,
        response_format=response_format,
        middleware=middleware,
    )


def _thread_config(thread_id: str) -> dict[str, Any]:
    """Build LangGraph runtime config for a conversation thread."""
    if not isinstance(thread_id, str) or not thread_id.strip():
        raise ValueError("thread_id must be a non-empty string.")
    return {
        "configurable": {"thread_id": thread_id},
        "recursion_limit": get_recursion_limit(),
    }


def invoke_agent(
    message: str,
    *,
    thread_id: str,
    agent: Any | None = None,
    model: str | None = None,
    checkpointer: InMemorySaver | None = None,
) -> Any:
    """Invoke the tutor agent for a user message within a thread."""
    resolved_agent = agent or build_agent(model=model, checkpointer=checkpointer)
    return resolved_agent.invoke(
        {"messages": [{"role": "user", "content": message}]},
        config=_thread_config(thread_id),
    )


def generate_study_plan(
    message: str,
    *,
    thread_id: str,
    agent: Any | None = None,
    model: str | None = None,
    checkpointer: InMemorySaver | None = None,
) -> Any:
    """Generate a structured StudyPlan response using response_format=StudyPlan."""
    resolved_agent = agent or build_agent(
        model=model,
        checkpointer=checkpointer,
        response_format=StudyPlan,
    )
    return resolved_agent.invoke(
        {"messages": [{"role": "user", "content": message}]},
        config=_thread_config(thread_id),
    )


def invoke_agent_safe(
    message: str,
    *,
    thread_id: str,
    agent: Any | None = None,
    model: str | None = None,
    checkpointer: InMemorySaver | None = None,
) -> dict[str, Any]:
    """Invoke the agent and return a safe, UI-friendly result envelope."""
    try:
        result = invoke_agent(
            message,
            thread_id=thread_id,
            agent=agent,
            model=model,
            checkpointer=checkpointer,
        )
        return {"ok": True, "result": result, "error_message": None}
    except Exception as error:  # Guardrail boundary: convert to safe UI message.
        return {"ok": False, "result": None, "error_message": safe_user_error_message(error)}


def generate_study_plan_safe(
    message: str,
    *,
    thread_id: str,
    agent: Any | None = None,
    model: str | None = None,
    checkpointer: InMemorySaver | None = None,
) -> dict[str, Any]:
    """Generate a study plan and return a safe, UI-friendly result envelope."""
    try:
        result = generate_study_plan(
            message,
            thread_id=thread_id,
            agent=agent,
            model=model,
            checkpointer=checkpointer,
        )
        return {"ok": True, "result": result, "error_message": None}
    except Exception as error:  # Guardrail boundary: convert to safe UI message.
        return {"ok": False, "result": None, "error_message": safe_user_error_message(error)}
