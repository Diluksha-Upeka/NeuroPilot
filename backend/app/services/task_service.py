"""
TaskService – thin orchestration layer between the API and the agent.

Keeps route handlers clean: they delegate to the service,
which coordinates the agent controller and persistence.
"""

from __future__ import annotations

import logging
from typing import List, Optional

from app.agents.agent_controller import AgentController
from app.agents.memory import get_task, list_tasks, save_task
from app.agents.tool_registry import build_default_registry
from app.models.schemas import TaskResponse, TaskSummary

logger = logging.getLogger(__name__)


class TaskService:
    """Stateless service – safe to share across requests."""

    def __init__(self) -> None:
        self.registry = build_default_registry()

    async def run_task(self, query: str) -> TaskResponse:
        controller = AgentController(self.registry)
        response = await controller.execute(query)

        # Persist asynchronously (best-effort)
        try:
            await save_task(response)
        except Exception as exc:
            logger.error("Failed to persist task %s: %s", response.task_id, exc)

        return response

    async def get_task_by_id(self, task_id: str) -> Optional[TaskResponse]:
        return await get_task(task_id)

    async def get_recent_tasks(self, limit: int = 50) -> List[TaskSummary]:
        return await list_tasks(limit)


# Module-level singleton (no request-scoped state)
task_service = TaskService()
