"""Shared state passed between LangGraph nodes."""

from typing import TypedDict, Annotated
import operator


class AgentState(TypedDict):
    # The user's original question.
    question: str

    # Running conversation the LLM sees (system, user, assistant, tool messages).
    messages: Annotated[list, operator.add]

    # Human-readable trace of what happened, streamed to the CLI / UI.
    # Each entry: {"type": "think"|"tool_call"|"tool_result"|"answer", "content": str}
    trace: Annotated[list, operator.add]

    # How many tool-using loops we've taken (guardrail against runaway loops).
    steps: int

    # The final synthesized answer (set by the synthesize node).
    answer: str
