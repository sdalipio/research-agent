"""Web search tool using DuckDuckGo (no API key, free)."""

from src.tools.base import Tool
from src.config import SEARCH_RESULTS


def web_search(query: str) -> str:
    """Search the web and return the top results as a readable, citable list."""
    try:
        # `ddgs` is the maintained successor to `duckduckgo_search`.
        from ddgs import DDGS
    except ImportError:  # fallback to the older package name
        from duckduckgo_search import DDGS  # type: ignore

    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=SEARCH_RESULTS))
    except Exception as e:
        return f"ERROR: web search failed for '{query}': {e}"

    if not results:
        return f"No results found for '{query}'. Try rephrasing the query."

    lines = [f"Search results for '{query}':"]
    for i, r in enumerate(results, 1):
        title = r.get("title", "")
        body = r.get("body", "")
        url = r.get("href", "") or r.get("url", "")
        lines.append(f"{i}. {title}\n   {body}\n   Source: {url}")
    return "\n".join(lines)


web_search_tool = Tool(
    name="web_search",
    description=(
        "Search the live web for current facts, figures, news, or anything you "
        "don't know. Returns titles, snippets, and source URLs you should cite."
    ),
    parameters={
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "A focused search query, e.g. 'Japan population 2025'",
            }
        },
        "required": ["query"],
    },
    func=web_search,
)
