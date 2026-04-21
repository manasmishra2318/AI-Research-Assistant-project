"""
Retry Utility
Exponential-backoff retry decorator for LLM and network calls.
"""

import asyncio
import logging
import functools
import random
from typing import Callable, Tuple, Type

logger = logging.getLogger(__name__)


def async_retry(
    max_attempts:   int                  = 3,
    base_delay:     float                = 1.0,
    max_delay:      float                = 30.0,
    backoff_factor: float                = 2.0,
    jitter:         bool                 = True,
    exceptions:     Tuple[Type[Exception], ...] = (Exception,),
):
    """
    Decorator: retry an async function with exponential backoff.

    Args:
        max_attempts:   Total attempts (including first try)
        base_delay:     Initial wait in seconds
        max_delay:      Cap on wait time
        backoff_factor: Multiplier applied each retry
        jitter:         Add ±20 % random noise to avoid thundering herd
        exceptions:     Only retry on these exception types
    """
    def decorator(func: Callable):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            delay = base_delay
            last_exc = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as exc:
                    last_exc = exc
                    if attempt == max_attempts:
                        break
                    wait = min(delay, max_delay)
                    if jitter:
                        wait *= (0.8 + random.random() * 0.4)
                    logger.warning(
                        "[retry] %s failed (attempt %d/%d): %s — retrying in %.1fs",
                        func.__name__, attempt, max_attempts, exc, wait
                    )
                    await asyncio.sleep(wait)
                    delay *= backoff_factor
            logger.error("[retry] %s exhausted %d attempts", func.__name__, max_attempts)
            raise last_exc
        return wrapper
    return decorator
