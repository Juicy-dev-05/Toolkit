"""Task registry for Linux modules."""

from dataclasses import dataclass
from typing import Callable, Optional


@dataclass
class TaskDefinition:
    """Definition of a registered task."""
    id: str
    title: str
    description: str
    category: str
    danger_level: str
    requires_root: bool
    handler: Callable


_task_registry: dict[str, TaskDefinition] = {}


def register_task(
    task_id: str,
    title: str,
    description: str,
    category: str,
    danger_level: str = "safe",
    requires_root: bool = False,
):
    """Decorator to register a task handler."""
    def decorator(func):
        _task_registry[task_id] = TaskDefinition(
            id=task_id,
            title=title,
            description=description,
            category=category,
            danger_level=danger_level,
            requires_root=requires_root,
            handler=func,
        )
        return func
    return decorator


def get_task(task_id: str) -> Optional[TaskDefinition]:
    """Get a task by ID."""
    return _task_registry.get(task_id)


def list_tasks() -> list[dict]:
    """List all registered tasks."""
    return [
        {
            "id": t.id,
            "title": t.title,
            "description": t.description,
            "category": t.category,
            "danger_level": t.danger_level,
            "requires_root": t.requires_root,
        }
        for t in _task_registry.values()
    ]


def get_handler(task_id: str) -> Optional[Callable]:
    """Get the handler function for a task."""
    task = _task_registry.get(task_id)
    return task.handler if task else None
