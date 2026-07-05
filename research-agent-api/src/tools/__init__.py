"""Exported tool registry."""

from src.tools.calculator import calculator_tool
from src.tools.web_search import web_search_tool

TOOLS = [web_search_tool, calculator_tool]

# Lookup by name for the tool-execution node.
TOOLS_BY_NAME = {t.name: t for t in TOOLS}

# Schemas passed to the LLM for tool calling.
TOOL_SCHEMAS = [t.to_openai_schema() for t in TOOLS]
