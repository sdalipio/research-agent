"""LangGraph node functions: plan, execute tool, synthesize."""

import json
import time

from langchain_core.messages import (
    SystemMessage, HumanMessage, AIMessage, ToolMessage,
)

from src.llm import get_llm
from src.tools import TOOL_SCHEMAS, TOOLS_BY_NAME
from src.agent.state import AgentState
from src.agent.prompts import PLANNER_SYSTEM, SYNTHESIZER_SYSTEM
from src.config import MAX_STEPS


def _invoke_with_retry(llm, messages, attempts: int = 3):
    """Call the LLM, retrying transient Groq API errors with backoff."""
    last_err = None
    for i in range(attempts):
        try:
            return llm.invoke(messages)
        except Exception as e:  # transient network/rate errors
            last_err = e
            time.sleep(1.5 * (i + 1))
    raise last_err


def plan_node(state: AgentState) -> dict:
    """Ask the LLM to either call a tool or declare it's ready to answer."""
    llm = get_llm().bind_tools(TOOL_SCHEMAS)

    # Build the message list: system prompt + everything so far.
    messages = [SystemMessage(content=PLANNER_SYSTEM)]
    if not state["messages"]:
        messages.append(HumanMessage(content=state["question"]))
    else:
        messages.extend(state["messages"])

    response = _invoke_with_retry(llm, messages)

    trace = []
    if response.content:
        trace.append({"type": "think", "content": response.content})

    return {"messages": [response], "trace": trace}


def tool_node(state: AgentState) -> dict:
    """Execute whatever tool(s) the last AI message requested."""
    last = state["messages"][-1]
    tool_calls = getattr(last, "tool_calls", None) or []

    new_messages = []
    trace = []

    for call in tool_calls:
        name = call["name"]
        args = call["args"]
        trace.append({"type": "tool_call", "content": f"{name}({json.dumps(args)})"})

        tool = TOOLS_BY_NAME.get(name)
        if tool is None:
            result = f"ERROR: unknown tool '{name}'"
        else:
            try:
                result = tool.run(**args)
            except Exception as e:  # self-correction: report error back to the LLM
                result = f"ERROR running {name}: {e}"

        trace.append({"type": "tool_result", "content": result})
        new_messages.append(ToolMessage(content=result, tool_call_id=call["id"]))

    return {"messages": new_messages, "trace": trace, "steps": state["steps"] + 1}


def synthesize_node(state: AgentState) -> dict:
    """Produce the final, cited answer from everything gathered."""
    llm = get_llm(temperature=0.3)

    messages = [SystemMessage(content=SYNTHESIZER_SYSTEM)]
    messages.append(HumanMessage(content=f"Question: {state['question']}"))
    messages.extend(state["messages"])
    messages.append(HumanMessage(content="Now write the final answer."))

    response = _invoke_with_retry(llm, messages)
    answer = response.content
    return {"answer": answer, "trace": [{"type": "answer", "content": answer}]}


def should_continue(state: AgentState) -> str:
    """Conditional edge: loop to tools, or stop and synthesize.

    Stops when the LLM asked for no tools OR the max-steps guardrail is hit.
    """
    last = state["messages"][-1]
    tool_calls = getattr(last, "tool_calls", None) or []

    if tool_calls and state["steps"] < MAX_STEPS:
        return "tools"
    return "synthesize"
