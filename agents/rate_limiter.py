"""Simple token-bucket rate limiter for API calls.

Prevents accidental API credit exhaustion during the hackathon.
Default: max 10 pipeline runs per minute.
"""

import asyncio
import time


class RateLimiter:
    """Simple token-bucket rate limiter for API calls.

    Prevents accidental API credit exhaustion during the hackathon.
    Default: max 10 pipeline runs per minute.
    """

    def __init__(self, max_calls: int = 10, period_seconds: int = 60):
        self.max_calls = max_calls
        self.period_seconds = period_seconds
        self.calls: list[float] = []

    async def acquire(self) -> None:
        """Wait until a call slot is available."""
        now = time.time()
        self.calls = [t for t in self.calls if now - t < self.period_seconds]
        if len(self.calls) >= self.max_calls:
            wait_time = self.period_seconds - (now - self.calls[0])
            if wait_time > 0:
                await asyncio.sleep(wait_time)
        self.calls.append(time.time())


rate_limiter = RateLimiter(max_calls=10, period_seconds=60)
