"""Manual CLI/smoke entrypoint for the Student Helper agent (Task 9)."""

from __future__ import annotations

from typing import Any

from langgraph.checkpoint.memory import InMemorySaver

from student_helper.agent import build_agent, generate_study_plan, invoke_agent
from student_helper.config import get_model_name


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
            if isinstance(msg_content, str):
                return msg_content
    return "(no AI text response found)"


def _print_section(title: str) -> None:
    print(f"\n=== {title} ===")


def _run_text_demo(agent: Any, message: str, *, thread_id: str) -> None:
    print(f"User ({thread_id}): {message}")
    result = invoke_agent(message, thread_id=thread_id, agent=agent)
    print(f"Agent: {_latest_ai_text(result)}")


def _run_study_plan_demo(message: str, *, thread_id: str, model_name: str, checkpointer: InMemorySaver) -> None:
    print(f"User ({thread_id}): {message}")
    # Build/use a structured-output agent for StudyPlan (response_format=StudyPlan).
    result = generate_study_plan(
        message,
        thread_id=thread_id,
        model=model_name,
        checkpointer=checkpointer,
    )
    structured = result.get("structured_response")
    if structured is None:
        print("Agent (structured): No structured_response returned.")
        print(f"Agent (text): {_latest_ai_text(result)}")
        return

    print("Agent (structured StudyPlan):")
    print(structured.model_dump())


def main() -> None:
    """Run a simple smoke flow for tools, memory, and structured output."""
    try:
        model_name = get_model_name()
    except ValueError as exc:
        print("Cannot run live agent demo because model configuration is missing.")
        print(str(exc))
        print("Create a local .env with MODEL and your provider API key, then run: uv run python main.py")
        return

    # Reuse one checkpointer/agent instance so memory demos work in-process.
    checkpointer = InMemorySaver()
    agent = build_agent(model=model_name, checkpointer=checkpointer)

    print("Student Helper smoke demo (live model)")
    print(f"Using configured model: {model_name}")

    _print_section("Tool Demo: Course Schedule")
    _run_text_demo(agent, "What is the schedule for Python Basics?", thread_id="demo-thread-1")

    _print_section("Tool Demo: Term Definition")
    _run_text_demo(agent, "What is an LLM?", thread_id="demo-thread-1")

    _print_section("Tool Demo: Study Hours")
    _run_text_demo(agent, "I have 3 topics and 2 hours per topic. How many total hours?", thread_id="demo-thread-1")

    _print_section("Memory Demo: Same thread follow-up")
    _run_text_demo(agent, "My name is Sam.", thread_id="demo-thread-1")
    _run_text_demo(agent, "What is my name?", thread_id="demo-thread-1")

    _print_section("Memory Demo: Different thread isolation")
    _run_text_demo(agent, "What is my name?", thread_id="demo-thread-2")

    _print_section("Structured Output Demo: StudyPlan")
    _run_study_plan_demo(
        "Create a short study plan for Python basics, variables, and loops with 2 hours per topic.",
        thread_id="demo-thread-plan",
        model_name=model_name,
        checkpointer=checkpointer,
    )


if __name__ == "__main__":
    main()
