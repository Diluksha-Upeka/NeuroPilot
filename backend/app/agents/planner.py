"""
Planner – generates a structured execution plan BEFORE the ReAct loop begins.

The plan is advisory, not prescriptive: the agent controller may deviate
based on intermediate observations.  The plan gives the LLM a roadmap and
makes the reasoning visible in the UI.
"""

from __future__ import annotations

import json
import logging
from typing import Optional

from app.agents.llm_provider import get_llm
from app.agents.tool_registry import ToolRegistry
from app.models.schemas import ExecutionPlan, PlanStep

logger = logging.getLogger(__name__)

_PLAN_SYSTEM = """\
You are a task planner for an AI agent named NeuroPilot.
Given a user query and a list of available tools, produce a JSON execution plan.

Available tools:
{tools}

Respond ONLY with valid JSON matching this schema (no markdown fences):
{{
  "goal": "<restatement of the user's goal>",
  "steps": [
    {{"step_number": 1, "description": "<what to do>", "tool_hint": "<tool_name or null>"}},
    ...
  ],
  "estimated_tool_count": <int>
}}
"""


async def generate_plan(
    query: str,
    registry: ToolRegistry,
) -> Optional[ExecutionPlan]:
    """Ask the LLM to produce a plan; return None on failure (non-fatal)."""
    llm = get_llm()
    system = _PLAN_SYSTEM.format(tools=registry.tool_descriptions())

    try:
        response = await llm.ainvoke([
            {"role": "system", "content": system},
            {"role": "user", "content": query},
        ])
        raw = response.content.strip()

        # Tolerate markdown-wrapped JSON
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        data = json.loads(raw)
        steps = [PlanStep(**s) for s in data.get("steps", [])]
        return ExecutionPlan(
            goal=data.get("goal", query),
            steps=steps,
            estimated_tool_count=data.get("estimated_tool_count", len(steps)),
        )
    except Exception as exc:
        logger.warning("Planner failed (non-fatal): %s", exc)
        return None
