"""
API routes.

Thin controllers – no business logic, just validation → service call → response.
"""

from __future__ import annotations

from typing import List

from fastapi import APIRouter, HTTPException

from app.models.schemas import TaskRequest, TaskResponse, TaskSummary
from app.services.task_service import task_service

router = APIRouter(tags=["tasks"])


@router.post("/task", response_model=TaskResponse)
async def create_task(body: TaskRequest) -> TaskResponse:
    """Accept a user query, run the agent, return the full trace."""
    result = await task_service.run_task(body.query)
    return result


@router.get("/task/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str) -> TaskResponse:
    """Retrieve a previously executed task by ID."""
    result = await task_service.get_task_by_id(task_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return result


@router.get("/tasks", response_model=List[TaskSummary])
async def list_tasks(limit: int = 50) -> List[TaskSummary]:
    """List recent tasks (summary projection)."""
    return await task_service.get_recent_tasks(limit)
