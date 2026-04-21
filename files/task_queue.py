"""
Task Queue
Priority-based async task queue for managing agent work.
"""

import asyncio
import time
import logging
from dataclasses import dataclass, field
from typing import Any, Callable, Optional, Coroutine
from enum import IntEnum

logger = logging.getLogger(__name__)


class Priority(IntEnum):
    LOW    = 3
    NORMAL = 2
    HIGH   = 1


@dataclass(order=True)
class Task:
    priority:   int
    created_at: float = field(default_factory=time.time)
    task_id:    str   = field(compare=False, default="")
    name:       str   = field(compare=False, default="")
    coro:       Any   = field(compare=False, default=None)   # coroutine
    result:     Any   = field(compare=False, default=None)
    error:      Any   = field(compare=False, default=None)
    status:     str   = field(compare=False, default="pending")


class TaskQueue:
    """
    Async priority queue for scheduling agent tasks.

    Usage:
        queue = TaskQueue()
        task  = await queue.submit("research_topic", coro, priority=Priority.HIGH)
        await queue.run_all()
    """

    def __init__(self, max_concurrent: int = 5):
        self._queue:   asyncio.PriorityQueue = asyncio.PriorityQueue()
        self._tasks:   dict[str, Task]       = {}
        self._semaphore = asyncio.Semaphore(max_concurrent)
        self._counter  = 0

    async def submit(
        self,
        name:     str,
        coro:     Coroutine,
        priority: Priority = Priority.NORMAL,
    ) -> Task:
        self._counter += 1
        task = Task(
            priority   = priority,
            task_id    = f"task-{self._counter:04d}",
            name       = name,
            coro       = coro,
        )
        self._tasks[task.task_id] = task
        await self._queue.put(task)
        logger.debug("Queued %s [priority=%s]", task.task_id, priority.name)
        return task

    async def run_all(self) -> list[Task]:
        """Process all queued tasks respecting concurrency limits."""
        workers = []
        while not self._queue.empty():
            task = await self._queue.get()
            workers.append(self._execute(task))
        await asyncio.gather(*workers)
        return list(self._tasks.values())

    async def _execute(self, task: Task):
        async with self._semaphore:
            task.status = "running"
            try:
                task.result = await task.coro
                task.status = "done"
            except Exception as exc:
                task.error  = exc
                task.status = "failed"
                logger.error("Task %s failed: %s", task.task_id, exc)

    def get_task(self, task_id: str) -> Optional[Task]:
        return self._tasks.get(task_id)

    def summary(self) -> dict:
        statuses = [t.status for t in self._tasks.values()]
        return {
            "total":   len(statuses),
            "done":    statuses.count("done"),
            "failed":  statuses.count("failed"),
            "running": statuses.count("running"),
            "pending": statuses.count("pending"),
        }
