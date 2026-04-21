"""
Researcher Agent
Gathers detailed information on a specific subtask.
Uses simulated web search + LLM synthesis.
"""

import time
import logging
from typing import Optional

from agents.base_agent import BaseAgent
from utils.llm_client import LLMClient
from tools.search_tool import SearchTool

logger = logging.getLogger(__name__)


class ResearcherAgent(BaseAgent):
    """
    Specialized agent for information gathering.

    Capabilities:
    - Simulated web search via SearchTool
    - LLM-powered synthesis of search results
    - Source citation
    """

    SYSTEM_PROMPT = """You are an expert research assistant. Your job is to gather
comprehensive, accurate, and well-structured information on the given subtopic.
Always cite sources (even hypothetical ones). Be factual, thorough, and concise.
Structure your response with clear sections."""

    def __init__(self):
        super().__init__(
            name="Researcher",
            role="Information gathering and source synthesis"
        )
        self.llm = LLMClient()
        self.search = SearchTool()

    async def run(self, task: str, context: Optional[str] = None) -> str:
        start = time.time()

        # Step 1: Simulated search
        search_results = await self.search.query(task)

        # Step 2: Synthesize with LLM
        user_prompt = f"""Research Subtask: {task}

Context: {context or 'N/A'}

Search Snippets:
{search_results}

Write a thorough research summary (300-500 words) covering:
- Key facts and definitions
- Current state / statistics
- Notable developments
- Cited sources (use [Source: ...] format)"""

        self.clear_memory()
        self.remember("system", self.SYSTEM_PROMPT)
        self.remember("user", user_prompt)

        result = await self.llm.chat(self.memory)
        self.remember("assistant", result)
        self.log_task(task, result, time.time() - start)
        return result
