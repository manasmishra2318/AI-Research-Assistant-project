"""
Search Tool
Provides web-search capability to agents.

In production: replace _mock_search with a real API call
(Serper, Bing, Tavily, DuckDuckGo, etc.)
"""

import asyncio
import logging
import random
from typing import List, Dict

logger = logging.getLogger(__name__)


# Sample mock results library — keyed by rough domain keywords
MOCK_RESULTS_LIBRARY = {
    "background": [
        {"title": "History and Origins", "snippet": "The field traces its roots to early 20th-century work...", "url": "https://example.com/history"},
        {"title": "Foundational Concepts", "snippet": "Core principles established by seminal researchers include...", "url": "https://example.com/concepts"},
    ],
    "trend": [
        {"title": "2024 Industry Report", "snippet": "Market size grew 38% YoY reaching $47B globally...", "url": "https://example.com/market-2024"},
        {"title": "Emerging Directions", "snippet": "Researchers point to three converging trends in the next decade...", "url": "https://example.com/trends"},
    ],
    "challenge": [
        {"title": "Key Barriers to Adoption", "snippet": "Data quality, talent scarcity, and regulatory uncertainty remain top blockers...", "url": "https://example.com/barriers"},
        {"title": "Technical Limitations", "snippet": "Current architectures struggle with long-horizon reasoning and reliability...", "url": "https://example.com/limitations"},
    ],
    "application": [
        {"title": "Real-World Deployments", "snippet": "Leading enterprises report 20-40% efficiency gains after deployment...", "url": "https://example.com/deployments"},
        {"title": "Case Studies 2024", "snippet": "Five organisations share measurable ROI from production systems...", "url": "https://example.com/case-studies"},
    ],
    "default": [
        {"title": "Overview", "snippet": "This topic has seen rapid evolution with numerous recent publications...", "url": "https://example.com/overview"},
        {"title": "Recent Developments", "snippet": "In 2024, several major breakthroughs were announced at leading conferences...", "url": "https://example.com/recent"},
        {"title": "Expert Perspectives", "snippet": "Domain experts highlight both promise and caution in near-term projections...", "url": "https://example.com/experts"},
    ],
}


class SearchTool:
    """
    Tool that agents use to perform web searches.

    Returns formatted snippets that the agent's LLM can synthesise.
    """

    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self._use_mock = not bool(api_key)
        if self._use_mock:
            logger.debug("SearchTool: using mock results (no API key provided)")

    async def query(self, search_query: str, num_results: int = 4) -> str:
        """
        Execute a search and return formatted snippets.

        Args:
            search_query: natural language search query
            num_results:  how many results to return

        Returns:
            Formatted string of search results for LLM consumption
        """
        await asyncio.sleep(0.05)  # simulate network latency

        if self._use_mock:
            results = self._mock_search(search_query, num_results)
        else:
            results = await self._live_search(search_query, num_results)

        return self._format_results(results)

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _mock_search(self, query: str, n: int) -> List[Dict]:
        q = query.lower()
        bucket = "default"
        if any(w in q for w in ["history", "background", "origin", "context"]):
            bucket = "background"
        elif any(w in q for w in ["trend", "future", "emerging", "innovation"]):
            bucket = "trend"
        elif any(w in q for w in ["challenge", "problem", "barrier", "limit"]):
            bucket = "challenge"
        elif any(w in q for w in ["application", "example", "case", "deploy", "use"]):
            bucket = "application"

        pool = MOCK_RESULTS_LIBRARY[bucket] + MOCK_RESULTS_LIBRARY["default"]
        random.shuffle(pool)
        return pool[:n]

    async def _live_search(self, query: str, n: int) -> List[Dict]:
        """
        Stub for real search API integration.
        Example: Tavily, Serper, Bing Search API.
        """
        # Replace with actual API call, e.g.:
        # async with httpx.AsyncClient() as client:
        #     r = await client.post("https://api.tavily.com/search",
        #                           json={"query": query, "max_results": n},
        #                           headers={"Authorization": f"Bearer {self.api_key}"})
        #     return r.json()["results"]
        raise NotImplementedError("Set a real search API key and implement _live_search")

    @staticmethod
    def _format_results(results: List[Dict]) -> str:
        lines = []
        for i, r in enumerate(results, 1):
            lines.append(f"[{i}] {r['title']}")
            lines.append(f"    {r['snippet']}")
            lines.append(f"    Source: {r['url']}")
            lines.append("")
        return "\n".join(lines)
