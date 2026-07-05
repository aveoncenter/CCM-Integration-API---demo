"""Background scheduler that pushes screening results to CCM.

The CCM spec: push every 30 minutes, minimum 30 minutes between connections.
We use a plain asyncio loop (no extra dependency) started/stopped by the FastAPI
lifespan. The interval is settings.CCM_PUSH_INTERVAL_MINUTES and is clamped to a
floor of 30 so we can never violate the minimum-interval rule by mis-config.
"""

from __future__ import annotations

import asyncio

from app.config.logger import logger
from app.config.settings import settings
from app.services.screening_result_service import ScreeningResultService

MIN_INTERVAL_MINUTES = 30


class ResultsScheduler:
    def __init__(self) -> None:
        self._task: asyncio.Task | None = None
        self._service = ScreeningResultService()
        interval = max(settings.CCM_PUSH_INTERVAL_MINUTES, MIN_INTERVAL_MINUTES)
        self._interval_seconds = interval * 60

    def start(self) -> None:
        if not settings.CCM_SCHEDULER_ENABLED:
            logger.info("Results scheduler disabled (CCM_SCHEDULER_ENABLED=false)")
            return
        if self._task is not None:
            return
        self._task = asyncio.create_task(self._run())
        logger.info(
            "Results scheduler started (every %d min, mode=%s)",
            self._interval_seconds // 60,
            "live" if self._service.ccm.live else "mock",
        )

    async def stop(self) -> None:
        if self._task is None:
            return
        self._task.cancel()
        try:
            await self._task
        except asyncio.CancelledError:
            pass
        self._task = None
        logger.info("Results scheduler stopped")

    async def _run(self) -> None:
        while True:
            await asyncio.sleep(self._interval_seconds)
            try:
                # flush() does blocking I/O (SOAP); keep the event loop free.
                await asyncio.to_thread(self._service.flush)
            except Exception as exc:  # never let the loop die
                logger.error("Scheduled flush failed: %s", exc)


scheduler = ResultsScheduler()
