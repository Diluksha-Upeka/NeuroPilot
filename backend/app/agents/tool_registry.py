"""
ToolRegistry – single source of truth for every tool the agent can invoke.

Design:
  • Tools self-register via ``register()``
  • The registry is initialised once at import time with built-in tools
  • Adding a tool = one line (open/closed principle)
  • The agent controller never imports tool classes directly
"""

from __future__ import annotations

from typing import Dict, List, Optional

from app.tools.base import BaseTool
from app.tools.file_tool import FileTool
from app.tools.python_tool import PythonTool
from app.tools.search_tool import SearchTool


class ToolRegistry:
    """Thread-safe, singleton-style registry of available tools."""

    def __init__(self) -> None:
        self._tools: Dict[str, BaseTool] = {}

    # ── mutations ────────────────────────────────────────
    def register(self, tool: BaseTool) -> None:
        self._tools[tool.name] = tool

    def unregister(self, name: str) -> None:
        self._tools.pop(name, None)

    # ── queries ──────────────────────────────────────────
    def get(self, name: str) -> Optional[BaseTool]:
        return self._tools.get(name)

    def list_tools(self) -> List[BaseTool]:
        return list(self._tools.values())

    def tool_descriptions(self) -> str:
        """Formatted block injected into the system prompt."""
        lines: list[str] = []
        for t in self._tools.values():
            lines.append(f"• {t.name}: {t.description}")
        return "\n".join(lines)

    @property
    def tool_names(self) -> List[str]:
        return list(self._tools.keys())


def build_default_registry() -> ToolRegistry:
    """Factory that wires up all built-in tools."""
    registry = ToolRegistry()
    registry.register(SearchTool())
    registry.register(PythonTool())
    registry.register(FileTool())
    return registry
