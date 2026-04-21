"""
Logging Configuration
Set up structured logging for the entire application.
"""

import logging
import logging.config
import os
from datetime import datetime

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_DIR   = "logs"

def setup_logging(level: str = LOG_LEVEL) -> None:
    os.makedirs(LOG_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d")

    config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "detailed": {
                "format": "%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
            "simple": {
                "format": "%(levelname)-8s %(name)s: %(message)s",
            },
        },
        "handlers": {
            "console": {
                "class":     "logging.StreamHandler",
                "formatter": "simple",
                "level":     level,
                "stream":    "ext://sys.stdout",
            },
            "file": {
                "class":       "logging.handlers.RotatingFileHandler",
                "formatter":   "detailed",
                "level":       "DEBUG",
                "filename":    f"{LOG_DIR}/agent_{ts}.log",
                "maxBytes":    5_000_000,
                "backupCount": 3,
                "encoding":    "utf-8",
            },
        },
        "root": {
            "level":    "DEBUG",
            "handlers": ["console", "file"],
        },
        "loggers": {
            "httpx":    {"level": "WARNING"},
            "httpcore": {"level": "WARNING"},
            "openai":   {"level": "WARNING"},
        },
    }

    logging.config.dictConfig(config)
    logging.getLogger(__name__).info(
        "Logging initialised — level=%s, file=%s/agent_%s.log", level, LOG_DIR, ts
    )
