"""
Persistent memory layer – stores task traces in PostgreSQL.

Uses SQLAlchemy async ORM so the rest of the app never touches raw SQL.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from typing import List, Optional

from sqlalchemy import Column, DateTime, Float, String, Text, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import TaskResponse, TaskStatus, TaskSummary
from app.services.database import Base, async_session

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────
#  ORM model
# ──────────────────────────────────────────────────────────

class TaskRecord(Base):
    __tablename__ = "tasks"

    task_id = Column(String(64), primary_key=True)
    query = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="pending")
    plan_json = Column(Text, nullable=True)
    steps_json = Column(Text, nullable=False, default="[]")
    final_answer = Column(Text, nullable=False, default="")
    total_execution_time_ms = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)


# ──────────────────────────────────────────────────────────
#  Repository functions
# ──────────────────────────────────────────────────────────

async def save_task(response: TaskResponse) -> None:
    """Persist a completed task response."""
    async with async_session() as session:
        record = TaskRecord(
            task_id=response.task_id,
            query=response.query,
            status=response.status.value,
            plan_json=response.plan.model_dump_json() if response.plan else None,
            steps_json=json.dumps([s.model_dump(mode="json") for s in response.steps]),
            final_answer=response.final_answer,
            total_execution_time_ms=response.total_execution_time_ms,
            created_at=response.created_at,
        )
        session.add(record)
        await session.commit()
        logger.info("Saved task %s", response.task_id)


async def get_task(task_id: str) -> Optional[TaskResponse]:
    """Retrieve a single task by ID."""
    async with async_session() as session:
        result = await session.execute(
            select(TaskRecord).where(TaskRecord.task_id == task_id)
        )
        record: Optional[TaskRecord] = result.scalar_one_or_none()
        if record is None:
            return None
        return _record_to_response(record)


async def list_tasks(limit: int = 50) -> List[TaskSummary]:
    """Return recent tasks (lightweight projection)."""
    async with async_session() as session:
        result = await session.execute(
            select(TaskRecord).order_by(TaskRecord.created_at.desc()).limit(limit)
        )
        records = result.scalars().all()
        return [
            TaskSummary(
                task_id=r.task_id,
                query=r.query,
                status=TaskStatus(r.status),
                final_answer=r.final_answer,
                created_at=r.created_at,
            )
            for r in records
        ]


# ──────────────────────────────────────────────────────────
#  Internal helpers
# ──────────────────────────────────────────────────────────

def _record_to_response(record: TaskRecord) -> TaskResponse:
    from app.models.schemas import ExecutionPlan, ReasoningStep

    plan = None
    if record.plan_json:
        plan = ExecutionPlan.model_validate_json(record.plan_json)

    steps_raw = json.loads(record.steps_json) if record.steps_json else []
    steps = [ReasoningStep.model_validate(s) for s in steps_raw]

    return TaskResponse(
        task_id=record.task_id,
        query=record.query,
        status=TaskStatus(record.status),
        plan=plan,
        steps=steps,
        final_answer=record.final_answer,
        total_execution_time_ms=record.total_execution_time_ms,
        created_at=record.created_at,
    )
