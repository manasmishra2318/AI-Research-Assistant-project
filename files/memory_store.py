"""
Memory Store
Persistent agent memory with vector-search-like retrieval (keyword-based fallback).
In production, replace the similarity function with a real embeddings + FAISS/Chroma store.
"""

import json
import os
import time
import re
import logging
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class MemoryEntry:
    id:         str
    agent_name: str
    content:    str
    tags:       List[str]
    timestamp:  float = 0.0

    def __post_init__(self):
        if self.timestamp == 0.0:
            self.timestamp = time.time()


class MemoryStore:
    """
    Simple persistent memory store for agents.

    - Stores entries as JSON on disk
    - Retrieves via keyword overlap (swap for embeddings in production)
    - Supports tag-based filtering
    """

    def __init__(self, path: str = "memory/agent_memory.json"):
        self.path   = path
        self._store: List[MemoryEntry] = []
        self._load()

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def save(self, agent_name: str, content: str, tags: List[str] = None) -> MemoryEntry:
        entry = MemoryEntry(
            id         = f"{agent_name}-{int(time.time()*1000)}",
            agent_name = agent_name,
            content    = content,
            tags       = tags or [],
        )
        self._store.append(entry)
        self._persist()
        return entry

    def retrieve(
        self,
        query: str,
        agent_name: Optional[str] = None,
        tags: Optional[List[str]] = None,
        top_k: int = 5,
    ) -> List[MemoryEntry]:
        """Retrieve memories most similar to the query."""
        candidates = self._store

        # Filter by agent
        if agent_name:
            candidates = [e for e in candidates if e.agent_name == agent_name]

        # Filter by tags
        if tags:
            candidates = [
                e for e in candidates
                if any(t in e.tags for t in tags)
            ]

        # Score by keyword overlap
        query_tokens = set(re.findall(r"\w+", query.lower()))
        scored = []
        for entry in candidates:
            entry_tokens = set(re.findall(r"\w+", entry.content.lower()))
            overlap = len(query_tokens & entry_tokens)
            scored.append((overlap, entry))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [e for _, e in scored[:top_k]]

    def clear(self, agent_name: Optional[str] = None):
        if agent_name:
            self._store = [e for e in self._store if e.agent_name != agent_name]
        else:
            self._store = []
        self._persist()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _persist(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w") as f:
            json.dump([asdict(e) for e in self._store], f, indent=2)

    def _load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path) as f:
                    data = json.load(f)
                self._store = [MemoryEntry(**d) for d in data]
                logger.info("Loaded %d memory entries from %s", len(self._store), self.path)
            except Exception as exc:
                logger.warning("Could not load memory: %s", exc)
                self._store = []
        else:
            self._store = []

    def __len__(self):
        return len(self._store)
