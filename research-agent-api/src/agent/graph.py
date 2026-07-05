"""Wires the nodes into a LangGraph state machine:

    plan ──► should_continue? ──► tools ──► plan (loop)
                     │
                     └────────► synthesize ──► END

The loop continues until the planner stops requesting tools or MAX_STEPS is hit.
"""

from langgraph.graph import StateGraph, END

from src.agent.state import AgentState
from src.agent.nodes import (
    plan_node, tool_node, synthesize_node, should_continue,
)


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("plan", plan_node)
    graph.add_node("tools", tool_node)
    graph.add_node("synthesize", synthesize_node)

    graph.set_entry_point("plan")
    graph.add_conditional_edges(
        "plan",
        should_continue,
        {"tools": "tools", "synthesize": "synthesize"},
    )
    graph.add_edge("tools", "plan")
    graph.add_edge("synthesize", END)

    return graph.compile()


# Compiled once, reused by CLI and API.
agent_graph = build_graph()


def initial_state(question: str) -> AgentState:
    return {
        "question": question,
        "messages": [],
        "trace": [],
        "steps": 0,
        "answer": "",
    }
