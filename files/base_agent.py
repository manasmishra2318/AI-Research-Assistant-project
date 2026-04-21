"""
Base Agent Class
All agents inherit from this class.
"""

import time
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Abstract base class for all agents in the system."""

    def __init__(self, name: str, role: str, model: str = "gpt-4o"):
        self.name = name
        self.role = role
        self.model = model
        self.memory: list[Dict] = []       # Short-term conversation memory
        self.task_history: list[Dict] = [] # Log of completed tasks

    def remember(self, role: str, content: str):
        """Add a message to short-term memory."""
        self.memory.append({"role": role, "content": content})

    def clear_memory(self):
        """Clear short-term memory between tasks."""
        self.memory = []

    def log_task(self, task: str, result: str, duration: float):
        """Record a completed task."""
        self.task_history.append({
            "task": task,
            "result_preview": result[:200],
            "duration_seconds": round(duration, 2),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

    @abstractmethod
    async def run(self, task: str, context: Optional[str] = None) -> str:
        """Execute the agent's primary task. Must be implemented by subclasses."""
        pass

    def __repr__(self):
        return f"<{self.__class__.__name__} name='{self.name}' role='{self.role}'>"
