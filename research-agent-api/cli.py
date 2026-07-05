"""Terminal runner for the Research Agent.

Usage:
    python cli.py                      # interactive prompt
    python cli.py "your question"      # one-shot
"""

import sys

# Windows consoles default to cp1252, which can't print the emoji trace.
# Force UTF-8 so the reasoning icons render everywhere.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

from src.config import has_api_key
from src.llm import MissingAPIKeyError
from src.agent.graph import agent_graph, initial_state

# Icons for the reasoning trace.
ICONS = {
    "think": "🧠 THINKING",
    "tool_call": "🔧 TOOL CALL",
    "tool_result": "📄 RESULT",
    "answer": "✅ ANSWER",
}


def _print_step(step: dict):
    label = ICONS.get(step["type"], step["type"])
    content = step["content"]
    if step["type"] == "tool_result" and len(content) > 500:
        content = content[:500] + " …(truncated)"
    print(f"\n{label}\n{'-' * len(label)}\n{content}")


def run(question: str):
    print(f"\n❓ QUESTION: {question}\n" + "=" * 60)

    seen = 0
    final = ""
    # Stream state updates as the graph runs so the reasoning appears live.
    for chunk in agent_graph.stream(initial_state(question), stream_mode="values"):
        trace = chunk.get("trace", [])
        for step in trace[seen:]:
            _print_step(step)
        seen = len(trace)
        final = chunk.get("answer", final)

    print("\n" + "=" * 60)
    return final


def main():
    if not has_api_key():
        print(
            "GROQ_API_KEY is not set.\n"
            "Copy .env.example to .env and add your FREE key from\n"
            "https://console.groq.com/keys (no credit card needed)."
        )
        return

    try:
        if len(sys.argv) > 1:
            run(" ".join(sys.argv[1:]))
        else:
            print("Research Agent — type a question (or 'quit').")
            while True:
                q = input("\n> ").strip()
                if q.lower() in {"quit", "exit", "q", ""}:
                    break
                run(q)
    except MissingAPIKeyError as e:
        print(str(e))
    except KeyboardInterrupt:
        print("\nBye.")


if __name__ == "__main__":
    main()
