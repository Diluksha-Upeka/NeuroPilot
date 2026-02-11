"""
Web search tool powered by Tavily.

Returns a concise textual summary that the agent can reason over.
"""

from __future__ import annotations

from typing import Any, Dict

from tavily import AsyncTavilyClient

from app.config import settings
from app.tools.base import BaseTool


class SearchTool(BaseTool):

    name = "web_search"
    description = (
        "Search the web for current information. "
        "Input: {'query': '<search query>'}. "
        "Returns a text summary with sources."
    )

    def __init__(self) -> None:
        self._client = AsyncTavilyClient(api_key=settings.tavily_api_key)

    async def run(self, params: Dict[str, Any]) -> str:
        query = params.get("query", "")
        if not query:
            return "Error: 'query' parameter is required."

        response = await self._client.search(
            query=query,
            search_depth="advanced",
            max_results=5,
            include_answer=True,
        )

        # Build a compact summary the LLM can consume efficiently
        answer = response.get("answer", "")
        results = response.get("results", [])

        lines: list[str] = []
        if answer:
            lines.append(f"Summary: {answer}\n")

        for i, r in enumerate(results[:5], 1):
            title = r.get("title", "")
            snippet = r.get("content", "")[:300]
            url = r.get("url", "")
            lines.append(f"[{i}] {title}\n    {snippet}\n    Source: {url}")

        return "\n".join(lines) if lines else "No results found."
