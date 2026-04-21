"""
Analyst Agent
Extracts key insights, patterns, and structured knowledge
from raw research findings.
"""

import time
import logging
from typing import Optional

from agents.base_agent import BaseAgent
from utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


class AnalystAgent(BaseAgent):
    """
    Specialized agent for critical analysis and insight extraction.

    Capabilities:
    - Pattern recognition across multiple research outputs
    - SWOT-style analysis
    - Data point extraction
    - Contradiction detection
    """

    SYSTEM_PROMPT = """You are a senior research analyst. You excel at:
- Identifying patterns and trends across multiple sources
- Extracting the most important insights
- Spotting contradictions or knowledge gaps
- Structuring findings into clear, logical frameworks
Be analytical, precise, and evidence-based."""

    def __init__(self):
        super().__init__(
            name="Analyst",
            role="Critical analysis and insight extraction"
        )
        self.llm = LLMClient()

    async def run(self, task: str, context: Optional[str] = None) -> str:
        start = time.time()

        user_prompt = f"""Topic: {task}

Raw Research Findings:
{context}

Perform a structured analysis:

1. **Core Insights** (top 5 findings)
2. **Key Trends** (emerging patterns)
3. **Challenges & Gaps** (what's missing or contested)
4. **Statistical Highlights** (important numbers/data)
5. **Synthesis** (how the pieces connect)

Be concise but comprehensive. Use bullet points where appropriate."""

        self.clear_memory()
        self.remember("system", self.SYSTEM_PROMPT)
        self.remember("user", user_prompt)

        result = await self.llm.chat(self.memory)
        self.remember("assistant", result)
        self.log_task(task, result, time.time() - start)
        return result
