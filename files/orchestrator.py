"""
Orchestrator Agent
The "brain" of the system. Decomposes user requests into subtasks,
assigns them to specialized agents, and synthesizes the final report.
"""

import asyncio
import time
import logging
from typing import List, Dict

from agents.base_agent import BaseAgent
from agents.researcher_agent import ResearcherAgent
from agents.analyst_agent import AnalystAgent
from agents.writer_agent import WriterAgent
from agents.critic_agent import CriticAgent
from utils.llm_client import LLMClient
from utils.task_queue import TaskQueue

logger = logging.getLogger(__name__)


class OrchestratorAgent(BaseAgent):
    """
    Master coordinator that plans, delegates, and synthesizes.

    Workflow:
      1. Plan  → decompose the topic into research subtasks
      2. Research → ResearcherAgent gathers raw info per subtask
      3. Analyse → AnalystAgent extracts key insights
      4. Write  → WriterAgent drafts the report sections
      5. Critique → CriticAgent reviews and scores
      6. Revise  → WriterAgent applies critique (one pass)
      7. Finalize → assemble the final Markdown report
    """

    def __init__(self):
        super().__init__(
            name="Orchestrator",
            role="Master coordinator and planner"
        )
        self.llm = LLMClient()
        self.task_queue = TaskQueue()

        # Instantiate specialized agents
        self.researcher = ResearcherAgent()
        self.analyst   = AnalystAgent()
        self.writer    = WriterAgent()
        self.critic    = CriticAgent()

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    async def run(self, topic: str, context: str = None) -> str:
        start = time.time()
        print(f"[Orchestrator] 📋 Planning research for: '{topic}'")

        # 1. Decompose into subtasks
        subtasks = await self._plan(topic)
        print(f"[Orchestrator] 🗂  {len(subtasks)} subtasks identified\n")

        # 2. Research all subtasks concurrently
        print("[Orchestrator] 🔍 Dispatching ResearcherAgent …")
        research_results = await self._research_all(subtasks, topic)

        # 3. Analyse findings
        print("[Orchestrator] 🧠 Dispatching AnalystAgent …")
        analysis = await self.analyst.run(
            task=topic,
            context="\n\n".join(research_results)
        )

        # 4. Write draft report
        print("[Orchestrator] ✍️  Dispatching WriterAgent …")
        draft = await self.writer.run(
            task=topic,
            context=analysis
        )

        # 5. Critique draft
        print("[Orchestrator] 🔎 Dispatching CriticAgent …")
        critique = await self.critic.run(
            task="Review this research report for accuracy, completeness, and clarity.",
            context=draft
        )

        # 6. Revise based on critique
        print("[Orchestrator] ✏️  WriterAgent revising draft …")
        final_report = await self.writer.revise(draft=draft, critique=critique, topic=topic)

        duration = round(time.time() - start, 1)
        print(f"\n[Orchestrator] ✅ Done in {duration}s")
        self.log_task(topic, final_report, duration)
        return final_report

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    async def _plan(self, topic: str) -> List[str]:
        """Use the LLM to decompose the topic into 4-6 focused subtasks."""
        prompt = f"""You are a research planner. Break the following topic into 5 focused research subtasks.
Each subtask should cover a distinct angle: background, current state, key challenges, future trends, and real-world examples.

Topic: {topic}

Return ONLY a numbered list of subtasks, one per line. No preamble."""

        response = await self.llm.complete(prompt)
        lines = [l.strip() for l in response.strip().splitlines() if l.strip()]
        subtasks = []
        for line in lines:
            # Strip leading numbering like "1." or "1)"
            clean = line.lstrip("0123456789.)- ").strip()
            if clean:
                subtasks.append(clean)
        return subtasks[:6]  # cap at 6

    async def _research_all(self, subtasks: List[str], topic: str) -> List[str]:
        """Run all research subtasks concurrently."""
        coros = [
            self.researcher.run(task=subtask, context=f"Overall topic: {topic}")
            for subtask in subtasks
        ]
        results = await asyncio.gather(*coros)
        for i, (subtask, result) in enumerate(zip(subtasks, results), 1):
            print(f"  [Researcher] ✓ Subtask {i}: {subtask[:60]}…")
        return list(results)
