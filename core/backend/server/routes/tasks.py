"""Toolkit Backend Routes - Tasks."""

import asyncio
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from server.modules.linux.registry import get_handler, get_task, list_tasks
from server.services.task_manager import task_manager

# Import all modules to trigger registration
from server.modules.linux import (
    diagnostics,
    maintenance,
    network,
    packages,
    performance,
    ports,
    storage,
)

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


class RunTaskRequest(BaseModel):
    task_id: str


@router.get("")
async def get_tasks():
    """List all available tasks."""
    return {"tasks": list_tasks()}


@router.post("/run")
async def run_task(request: RunTaskRequest):
    """Execute a registered task."""
    handler = get_handler(request.task_id)
    if not handler:
        raise HTTPException(status_code=404, detail=f"Tarefa '{request.task_id}' não encontrada.")

    run = task_manager.create_run(request.task_id)
    asyncio.create_task(task_manager.execute(run, handler))

    return {
        "ok": True,
        "run_id": run.run_id,
        "task_id": run.task_id,
    }


@router.get("/{run_id}")
async def get_task_run(run_id: str):
    """Get the status and result of a task run."""
    run = task_manager.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail=f"Execução '{run_id}' não encontrada.")
    return run.to_dict()
