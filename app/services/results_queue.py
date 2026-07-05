"""Pending screening-results queue.

The CCM documentation requires screening results to be pushed:
  * every 30 minutes, and
  * whenever a screening changes (ticket sold / cancelled),
  * with a minimum of 30 minutes between connections.

So the API must NOT call CCM on every incoming request. Instead each incoming
result is buffered here (keyed by seance_id so a later update overwrites the
earlier value for the same screening), and the background scheduler flushes the
buffer to CCM on the 30-minute cycle.

The buffer is persisted to a small JSON file so a restart does not lose results
that were accepted but not yet pushed. This is deliberately simple (single
process). For a multi-worker deployment, swap this class for a real store
(Redis / a database table) -- nothing else has to change.
"""

from __future__ import annotations

import json
import os
import threading

from app.config.logger import logger
from app.config.settings import settings


class ResultsQueue:
    def __init__(self, path: str | None = None) -> None:
        self._path = path or settings.CCM_QUEUE_FILE
        self._lock = threading.RLock()
        # keyed by seance_id (as str) -> screening dict
        self._pending: dict[str, dict] = self._load()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def enqueue(self, screening: dict) -> None:
        """Add or replace a screening result awaiting push to CCM."""
        key = str(screening["seance_id"])
        with self._lock:
            self._pending[key] = screening
            self._save()
        logger.info("Queued screening result seance=%s (%d pending)", key, len(self._pending))

    def all(self) -> list[dict]:
        with self._lock:
            return list(self._pending.values())

    def count(self) -> int:
        with self._lock:
            return len(self._pending)

    def remove(self, seance_id) -> None:
        key = str(seance_id)
        with self._lock:
            self._pending.pop(key, None)
            self._save()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------
    def _load(self) -> dict[str, dict]:
        if not os.path.exists(self._path):
            return {}
        try:
            with open(self._path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            return {str(k): v for k, v in data.items()}
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Could not read queue file %s: %s", self._path, exc)
            return {}

    def _save(self) -> None:
        try:
            with open(self._path, "w", encoding="utf-8") as fh:
                json.dump(self._pending, fh, ensure_ascii=False, indent=2)
        except OSError as exc:
            logger.error("Could not write queue file %s: %s", self._path, exc)


# One shared queue instance for the whole app.
results_queue = ResultsQueue()
