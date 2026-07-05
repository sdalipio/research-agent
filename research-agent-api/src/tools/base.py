"""Tool registry — each tool exposes a name, description, JSON arg schema, and a
callable. The LLM uses the schema to decide which tool to call and with what args.
"""

from dataclasses import dataclass
from typing import Callable, Any


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict          # JSON schema for the tool's arguments
    func: Callable[..., str]  # returns a human/LLM-readable string result

    def to_openai_schema(self) -> dict:
        """Format expected by Groq/OpenAI-style tool calling."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }

    def run(self, **kwargs: Any) -> str:
        return self.func(**kwargs)
