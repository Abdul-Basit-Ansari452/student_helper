"""Memory isolation tests for thread_id + InMemorySaver (Task 8)."""

from __future__ import annotations

from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.checkpoint.memory import InMemorySaver

from student_helper.agent import build_agent, invoke_agent


class MemoryEchoFakeChatModel(BaseChatModel):
    """Deterministic fake chat model for memory tests.

    It inspects the conversation messages passed by the agent runtime:
    - If the latest user message asks for the remembered name, it returns the
      name seen earlier in the same conversation (if any).
    - If the latest user message provides a name ("My name is ..."), it
      acknowledges it.
    - Otherwise it returns a short default response.
    """

    def _extract_remembered_name(self, messages: list[BaseMessage]) -> str | None:
        remembered_name: str | None = None
        for message in messages:
            if isinstance(message, HumanMessage):
                content = str(message.content).strip()
                lower = content.lower()
                prefix = "my name is "
                if lower.startswith(prefix):
                    name = content[len(prefix) :].strip().rstrip(".! ")
                    if name:
                        remembered_name = name
        return remembered_name

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        latest_human = ""
        for message in reversed(messages):
            if isinstance(message, HumanMessage):
                latest_human = str(message.content).strip()
                break

        lower = latest_human.lower()
        remembered_name = self._extract_remembered_name(messages)

        if "what is my name" in lower:
            if remembered_name:
                reply = f"Your name is {remembered_name}."
            else:
                reply = "I don't know your name."
        elif lower.startswith("my name is "):
            reply = f"Nice to meet you, {remembered_name}." if remembered_name else "Nice to meet you."
        else:
            reply = "I can help with that."

        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=reply))])

    @property
    def _llm_type(self) -> str:
        return "memory-echo-fake-chat-model"

    def bind_tools(self, tools: Any, **kwargs: Any) -> "MemoryEchoFakeChatModel":
        """Allow create_agent to bind tools without changing fake behavior."""
        return self


def _last_ai_content(result: dict[str, Any]) -> str:
    """Extract the last AI message content from an agent invoke result."""
    messages = result.get("messages", [])
    for message in reversed(messages):
        if isinstance(message, AIMessage):
            content = message.content
            return content if isinstance(content, str) else str(content)
        if isinstance(message, dict) and message.get("role") == "assistant":
            return str(message.get("content", ""))
    return ""


def _build_test_agent() -> Any:
    model = MemoryEchoFakeChatModel()
    checkpointer = InMemorySaver()
    return build_agent(model=model, checkpointer=checkpointer)


def test_same_thread_retains_context() -> None:
    agent = _build_test_agent()

    invoke_agent("My name is Sam.", thread_id="thread-same", agent=agent)
    result = invoke_agent("What is my name?", thread_id="thread-same", agent=agent)

    assert "Sam" in _last_ai_content(result)


def test_different_threads_do_not_leak_context() -> None:
    agent = _build_test_agent()

    invoke_agent("My name is Sam.", thread_id="thread-a", agent=agent)
    result = invoke_agent("What is my name?", thread_id="thread-b", agent=agent)

    content = _last_ai_content(result)
    assert "Sam" not in content
    assert "don't know" in content.lower()
