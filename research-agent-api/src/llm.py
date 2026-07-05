"""Groq LLM client wrapper (reuses the langchain-groq pattern from StudyGuide)."""

import os
from langchain_groq import ChatGroq

from src.config import MODEL


class MissingAPIKeyError(RuntimeError):
    """Raised (with a friendly message) when GROQ_API_KEY is not configured."""


def get_llm(temperature: float = 0.2) -> ChatGroq:
    """Return a configured Groq chat model.

    Fails with a clear, friendly message rather than a raw stack trace when the
    free API key is missing.
    """
    if not os.getenv("GROQ_API_KEY"):
        raise MissingAPIKeyError(
            "GROQ_API_KEY is not set. Copy .env.example to .env and add your "
            "FREE key from https://console.groq.com/keys (no credit card needed)."
        )
    return ChatGroq(model=MODEL, temperature=temperature)
