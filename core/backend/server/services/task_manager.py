"""In-memory task manager for the Toolkit."""

import asyncio
import uuid
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional


class TaskRun:
    """Represents a single task execution."""

    def __init__(self, run_id: str, task_id: str):
        self.run_id = run_id
        self.task_id = task_id
        self.status = "queued"
        self.logs: List[str] = []
        self.result: Any = None
        self.error: Optional[str] = None
        self.created_at = datetime.now(timezone.utc).isoformat()
        self.finished_at: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "run_id": self.run_id,
            "task_id": self.task_id,
            "status": self.status,
            "logs": self.logs,
            "result": self.result,
            "error": self.error,
            "created_at": self.created_at,
            "finished_at": self.finished_at,
        }


class TaskManager:
    """Manages task execution in memory."""

    def __init__(self):
        self._runs: Dict[str, TaskRun] = {}

    def create_run(self, task_id: str) -> TaskRun:
        """Create a new task run."""
        run_id = uuid.uuid4().hex[:12]
        run = TaskRun(run_id, task_id)
        self._runs[run_id] = run
        return run

    def get_run(self, run_id: str) -> Optional[TaskRun]:
        """Get a task run by ID."""
        return self._runs.get(run_id)

    def list_runs(self) -> List[dict]:
        """List all task runs."""
        return [run.to_dict() for run in self._runs.values()]

    async def execute(self, run: TaskRun, handler: Callable, log_callback: Optional[Callable] = None):
        """Execute a task handler asynchronously."""
        run.status = "running"

        async def _log(msg: str):
            run.logs.append(msg)
            if log_callback:
                await log_callback(msg)

        try:
            result = await handler(_log)
            run.result = result
            run.status = "completed"
        except Exception as e:
            run.error = str(e)
            run.status = "failed"
            await _log(f"ERRO: {e}")
        finally:
            run.finished_at = datetime.now(timezone.utc).isoformat()


# Global singleton
task_manager = TaskManager()
