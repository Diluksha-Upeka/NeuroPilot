"""
Pydantic schemas used across API boundaries and internal agent logic.

Strict typing ensures every component communicates through well-defined contracts
rather than ad-hoc dictionaries.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# ──────────────────────────────────────────────────────────
#  Enums
# ──────────────────────────────────────────────────────────

class StepType(str, Enum):
    THOUGHT = "thought"
    ACTION = "action"
    OBSERVATION = "observation"
    PLAN = "plan"
    ERROR = "error"
    FINAL = "final"


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


# ──────────────────────────────────────────────────────────
#  Tool schemas
# ──────────────────────────────────────────────────────────

class ToolCall(BaseModel):
    """Represents a single invocation of a tool."""
    tool_name: str
    tool_input: Dict[str, Any] = Field(default_factory=dict)


class ToolResult(BaseModel):
    """What a tool returns after execution."""
    tool_name: str
    output: Any = None
    error: Optional[str] = None
    execution_time_ms: float = 0.0
    success: bool = True


# ──────────────────────────────────────────────────────────
#  Reasoning step
# ──────────────────────────────────────────────────────────

class ReasoningStep(BaseModel):
    """One node in the agent's reasoning trace."""
    step_number: int
    step_type: StepType
    content: str
    tool_call: Optional[ToolCall] = None
    tool_result: Optional[ToolResult] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# ──────────────────────────────────────────────────────────
#  Plan
# ──────────────────────────────────────────────────────────

class PlanStep(BaseModel):
    """A single step inside a generated plan."""
    step_number: int
    description: str
    tool_hint: Optional[str] = None  # suggested tool (not binding)


class ExecutionPlan(BaseModel):
    """Structured plan the planner produces before execution starts."""
    goal: str
    steps: List[PlanStep]
    estimated_tool_count: int = 0


# ──────────────────────────────────────────────────────────
#  API DTOs
# ──────────────────────────────────────────────────────────

class TaskRequest(BaseModel):
    """POST /task request body."""
    query: str = Field(..., min_length=1, max_length=2000)


class TaskResponse(BaseModel):
    """POST /task response body."""
    task_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    query: str
    status: TaskStatus = TaskStatus.COMPLETED
    plan: Optional[ExecutionPlan] = None
    steps: List[ReasoningStep] = Field(default_factory=list)
    final_answer: str = ""
    total_execution_time_ms: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)


class TaskSummary(BaseModel):
    """Lightweight projection for listing tasks."""
    task_id: str
    query: str
    status: TaskStatus
    final_answer: str
    created_at: datetime
