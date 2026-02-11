"""
Abstract base class every tool must implement.

Design choice: tools are framework-agnostic Python classes.
They do NOT depend on LangChain internals, keeping the tool layer portable.
LangChain wrappers are created lazily by the ToolRegistry if needed.
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from typing import Any, Dict

from app.models.schemas import ToolResult


class BaseTool(ABC):
    """Contract every NeuroPilot tool must satisfy."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Machine-readable identifier (no spaces)."""

    @property
    @abstractmethod
    def description(self) -> str:
        """Natural-language description shown to the LLM for tool selection."""

    @abstractmethod
    async def run(self, params: Dict[str, Any]) -> str:
        """Execute the tool and return a string result."""

    # ── convenience wrapper that adds timing + error handling ──
    async def safe_run(self, params: Dict[str, Any]) -> ToolResult:
        start = time.perf_counter()
        try:
            output = await self.run(params)
            elapsed = (time.perf_counter() - start) * 1000
            return ToolResult(
                tool_name=self.name,
                output=output,
                execution_time_ms=round(elapsed, 2),
                success=True,
            )
        except Exception as exc:
            elapsed = (time.perf_counter() - start) * 1000
            return ToolResult(
                tool_name=self.name,
                output=None,
                error=str(exc),
                execution_time_ms=round(elapsed, 2),
                success=False,
            )
