"""
Writer Agent
Transforms analysis into polished, readable Markdown reports.
"""

import time
import logging
from typing import Optional

from agents.base_agent import BaseAgent
from utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


class WriterAgent(BaseAgent):
    """
    Specialized agent for professional report writing.

    Capabilities:
    - Structured Markdown report generation
    - Executive summary creation
    - Clear narrative flow
    - Revision based on critique
    """

    SYSTEM_PROMPT = """You are a professional technical writer and journalist.
You write clear, engaging, well-structured reports. You use Markdown formatting
expertly. Your reports have strong executive summaries, logical flow, and
actionable conclusions. Adapt your tone to be authoritative yet accessible."""

    def __init__(self):
        super().__init__(
            name="Writer",
            role="Report drafting and narrative construction"
        )
        self.llm = LLMClient()

    async def run(self, task: str, context: Optional[str] = None) -> str:
        start = time.time()

        user_prompt = f"""Write a comprehensive research report on: **{task}**

Analysis to use as basis:
{context}

Format the report in Markdown with these sections:
# {task} — Research Report

## Executive Summary
(3-4 sentences capturing the most important findings)

## Background & Context
## Current State of Affairs
## Key Challenges
## Emerging Trends
## Real-World Applications & Examples
## Conclusion & Recommendations

Use subheadings, bullet points, and bold text where it aids readability.
Aim for 600-900 words total."""

        self.clear_memory()
        self.remember("system", self.SYSTEM_PROMPT)
        self.remember("user", user_prompt)

        result = await self.llm.chat(self.memory)
        self.remember("assistant", result)
        self.log_task(task, result, time.time() - start)
        return result

    async def revise(self, draft: str, critique: str, topic: str) -> str:
        """Revise the draft based on critic feedback."""
        start = time.time()

        user_prompt = f"""You previously wrote a research report on "{topic}".
A critic has reviewed it and provided feedback.

Original Draft:
{draft}

Critic Feedback:
{critique}

Please revise the report to address the critic's concerns.
Keep what works well. Improve what the critic flagged.
Return the complete revised report in Markdown."""

        self.clear_memory()
        self.remember("system", self.SYSTEM_PROMPT)
        self.remember("user", user_prompt)

        result = await self.llm.chat(self.memory)
        self.log_task(f"Revision: {topic}", result, time.time() - start)
        return result
