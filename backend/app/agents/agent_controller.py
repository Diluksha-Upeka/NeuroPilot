"""
AgentController – the ReAct execution engine.

Implements the classic Thought → Action → Observation loop with:
  • Max-step guard
  • Repeated-action detection (breaks infinite loops)
  • Per-step timing
  • Structured output collection

This is the ONLY class that orchestrates LLM ↔ tool interaction.
"""

from __future__ import annotations

import json
import logging
import time
from collections import Counter
from typing import Any, Dict, List, Optional

from app.agents.llm_provider import get_llm
from app.agents.planner import generate_plan
from app.agents.tool_registry import ToolRegistry
from app.config import settings
from app.models.schemas import (
    ExecutionPlan,
    ReasoningStep,
    StepType,
    TaskResponse,
    TaskStatus,
    ToolCall,
)

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────
#  System prompt template
# ──────────────────────────────────────────────────────────

_SYSTEM_PROMPT = """\
You are NeuroPilot, an autonomous AI agent that solves tasks step-by-step.

## Available tools
{tools}

## Execution protocol
At each step you MUST respond with **exactly one** JSON object (no markdown fences):

Option A – use a tool:
{{"thought": "<your reasoning>", "action": "<tool_name>", "action_input": {{<params>}}}}

Option B – deliver the final answer:
{{"thought": "<your reasoning>", "final_answer": "<complete answer to the user>"}}

Rules:
1. Think before acting.
2. Use tools when you need external data or computation.
3. After receiving an observation, decide the next step.
4. When you have enough information, produce 'final_answer'.
5. NEVER repeat the same tool call with identical input more than twice.
6. If a tool fails, try an alternative approach.
7. Be concise but thorough.
"""


class AgentController:
    """Stateless controller – instantiate per request."""

    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry
        self.llm = get_llm()
        self.max_steps: int = settings.agent_max_steps
        self.max_repeats: int = settings.agent_max_repeats

    # ──────────────────────────────────────────────────────
    #  Public API
    # ──────────────────────────────────────────────────────

    async def execute(self, query: str) -> TaskResponse:
        total_start = time.perf_counter()
        steps: List[ReasoningStep] = []
        step_num = 0

        # Phase 1 – planning
        plan: Optional[ExecutionPlan] = await generate_plan(query, self.registry)
        if plan:
            step_num += 1
            plan_text = "\n".join(
                f"  {s.step_number}. {s.description}" + (f" [tool: {s.tool_hint}]" if s.tool_hint else "")
                for s in plan.steps
            )
            steps.append(ReasoningStep(
                step_number=step_num,
                step_type=StepType.PLAN,
                content=plan_text,
            ))

        # Phase 2 – ReAct loop
        messages = self._build_initial_messages(query, plan)
        action_counter: Counter[str] = Counter()

        for _ in range(self.max_steps):
            step_num += 1

            # Ask LLM
            response = await self.llm.ainvoke(messages)
            raw = response.content.strip()

            parsed = self._parse_llm_output(raw)
            if parsed is None:
                steps.append(ReasoningStep(
                    step_number=step_num,
                    step_type=StepType.ERROR,
                    content=f"Failed to parse LLM response: {raw[:500]}",
                ))
                messages.append({"role": "assistant", "content": raw})
                messages.append({
                    "role": "user",
                    "content": "Your response was not valid JSON. Please respond with the correct JSON format.",
                })
                continue

            thought = parsed.get("thought", "")

            # ── final answer? ─────────────────────────────
            if "final_answer" in parsed:
                steps.append(ReasoningStep(
                    step_number=step_num,
                    step_type=StepType.FINAL,
                    content=thought,
                ))
                total_ms = (time.perf_counter() - total_start) * 1000
                return TaskResponse(
                    query=query,
                    status=TaskStatus.COMPLETED,
                    plan=plan,
                    steps=steps,
                    final_answer=parsed["final_answer"],
                    total_execution_time_ms=round(total_ms, 2),
                )

            # ── tool call ─────────────────────────────────
            action = parsed.get("action", "")
            action_input = parsed.get("action_input", {})
            action_key = f"{action}:{json.dumps(action_input, sort_keys=True)}"
            action_counter[action_key] += 1

            # Record thought
            steps.append(ReasoningStep(
                step_number=step_num,
                step_type=StepType.THOUGHT,
                content=thought,
                tool_call=ToolCall(tool_name=action, tool_input=action_input),
            ))

            # Guard: repeated action
            if action_counter[action_key] > self.max_repeats:
                obs_text = (
                    f"Action '{action}' with the same input has been repeated "
                    f"{self.max_repeats} times. Try a different approach or provide a final answer."
                )
                step_num += 1
                steps.append(ReasoningStep(
                    step_number=step_num,
                    step_type=StepType.OBSERVATION,
                    content=obs_text,
                ))
                messages.append({"role": "assistant", "content": raw})
                messages.append({"role": "user", "content": f"Observation: {obs_text}"})
                continue

            # Execute tool
            step_num += 1
            tool_result = await self._run_tool(action, action_input)
            steps.append(ReasoningStep(
                step_number=step_num,
                step_type=StepType.ACTION if tool_result.success else StepType.ERROR,
                content=str(tool_result.output) if tool_result.success else (tool_result.error or "Unknown error"),
                tool_call=ToolCall(tool_name=action, tool_input=action_input),
                tool_result=tool_result,
            ))

            # Feed observation back
            obs = tool_result.output if tool_result.success else f"Tool error: {tool_result.error}"
            messages.append({"role": "assistant", "content": raw})
            messages.append({"role": "user", "content": f"Observation: {obs}"})

        # Max steps reached
        total_ms = (time.perf_counter() - total_start) * 1000
        steps.append(ReasoningStep(
            step_number=step_num + 1,
            step_type=StepType.ERROR,
            content="Max steps reached. Returning best available answer.",
        ))
        return TaskResponse(
            query=query,
            status=TaskStatus.FAILED,
            plan=plan,
            steps=steps,
            final_answer="I was unable to complete the task within the step limit.",
            total_execution_time_ms=round(total_ms, 2),
        )

    # ──────────────────────────────────────────────────────
    #  Internals
    # ──────────────────────────────────────────────────────

    def _build_initial_messages(
        self,
        query: str,
        plan: Optional[ExecutionPlan],
    ) -> List[Dict[str, str]]:
        system = _SYSTEM_PROMPT.format(tools=self.registry.tool_descriptions())
        user_msg = f"Task: {query}"
        if plan:
            user_msg += f"\n\nExecution plan:\n" + "\n".join(
                f"  {s.step_number}. {s.description}" for s in plan.steps
            )
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user_msg},
        ]

    @staticmethod
    def _parse_llm_output(raw: str) -> Optional[Dict[str, Any]]:
        """Robust JSON extraction from LLM text."""
        text = raw.strip()

        # Strip markdown code fences if present
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try to find JSON object in the text
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except json.JSONDecodeError:
                return None
        return None

    async def _run_tool(self, name: str, params: Dict[str, Any]):
        tool = self.registry.get(name)
        if tool is None:
            from app.models.schemas import ToolResult
            return ToolResult(
                tool_name=name,
                error=f"Tool '{name}' not found. Available: {self.registry.tool_names}",
                success=False,
            )
        return await tool.safe_run(params)
