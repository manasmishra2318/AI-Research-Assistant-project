"""
Critic Agent
Reviews reports for quality, accuracy, completeness, and clarity.
Provides scored, actionable feedback.
"""

import time
import logging
from typing import Optional

from agents.base_agent import BaseAgent
from utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


class CriticAgent(BaseAgent):
    """
    Specialized agent for quality assurance and critique.

    Evaluates reports on:
    - Accuracy & factual correctness
    - Completeness & depth
    - Clarity & readability
    - Structure & flow
    - Actionability of conclusions
    """

    SYSTEM_PROMPT = """You are a rigorous peer reviewer and editor.
Your job is to critically evaluate research reports and provide
specific, constructive feedback. Be honest about weaknesses.
Score each dimension 1-10. Give concrete suggestions for improvement."""

    def __init__(self):
        super().__init__(
            name="Critic",
            role="Quality assurance and constructive feedback"
        )
        self.llm = LLMClient()

    async def run(self, task: str, context: Optional[str] = None) -> str:
        start = time.time()

        user_prompt = f"""Review the following research report.

{context}

Provide structured feedback:

### Scores (1-10)
- Accuracy: X/10
- Completeness: X/10
- Clarity: X/10
- Structure: X/10
- Actionability: X/10
- **Overall: X/10**

### Strengths
(What works well — be specific)

### Weaknesses
(What needs improvement — be specific)

### Required Changes
(Numbered list of concrete edits the writer should make)

Be thorough but constructive."""

        self.clear_memory()
        self.remember("system", self.SYSTEM_PROMPT)
        self.remember("user", user_prompt)

        result = await self.llm.chat(self.memory)
        self.remember("assistant", result)
        self.log_task(task, result, time.time() - start)
        return result
