"""
File Tool
Read/write utility for agent outputs and intermediate artifacts.
"""

import os
import json
import logging
from datetime import datetime
from typing import Any, Optional

logger = logging.getLogger(__name__)


class FileTool:
    """Agents use this to read/write files during a research session."""

    def __init__(self, base_dir: str = "workspace"):
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def write_text(self, filename: str, content: str, subdir: str = "") -> str:
        path = self._resolve(filename, subdir)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        logger.info("Wrote %d chars to %s", len(content), path)
        return path

    def write_json(self, filename: str, data: Any, subdir: str = "") -> str:
        path = self._resolve(filename, subdir)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        logger.info("Wrote JSON to %s", path)
        return path

    def write_report(self, topic: str, content: str) -> str:
        """Save a final Markdown report with a timestamped name."""
        safe = topic[:50].replace(" ", "_").replace("/", "-").lower()
        ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
        return self.write_text(f"{safe}_{ts}.md", content, subdir="reports")

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    def read_text(self, filename: str, subdir: str = "") -> Optional[str]:
        path = self._resolve(filename, subdir)
        if not os.path.exists(path):
            logger.warning("File not found: %s", path)
            return None
        with open(path, encoding="utf-8") as f:
            return f.read()

    def read_json(self, filename: str, subdir: str = "") -> Optional[Any]:
        content = self.read_text(filename, subdir)
        if content is None:
            return None
        return json.loads(content)

    def list_files(self, subdir: str = "") -> list[str]:
        target = os.path.join(self.base_dir, subdir)
        if not os.path.isdir(target):
            return []
        return sorted(os.listdir(target))

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _resolve(self, filename: str, subdir: str) -> str:
        directory = os.path.join(self.base_dir, subdir)
        os.makedirs(directory, exist_ok=True)
        return os.path.join(directory, filename)
