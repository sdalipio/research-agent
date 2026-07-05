"""Central configuration for the Research Agent."""

import os
from dotenv import load_dotenv

load_dotenv()

# Groq free-tier model. We use llama-3.1-8b-instant: it follows the ReAct tool
# loop reliably (calls tools, self-corrects, clean output) — better agentic
# behavior here than the larger openai/gpt-oss-120b, which tends to reason math
# inline instead of calling the calculator. (llama-3.3-70b was deprecated by
# Groq, decommissioned 2026-08-16.) Override with AGENT_MODEL if desired.
MODEL = os.getenv("AGENT_MODEL", "llama-3.1-8b-instant")

# Guardrail: hard cap on how many tool-using loops the agent may take
# before it is forced to answer with whatever it has. Prevents runaway loops.
MAX_STEPS = int(os.getenv("AGENT_MAX_STEPS", "6"))

# Number of web search results to return per query.
SEARCH_RESULTS = int(os.getenv("AGENT_SEARCH_RESULTS", "5"))


def has_api_key() -> bool:
    return bool(os.getenv("GROQ_API_KEY"))
