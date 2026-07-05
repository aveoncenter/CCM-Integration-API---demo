"""Screening-results service.

Incoming results are buffered in the shared ResultsQueue and pushed to CCM by
the background scheduler on the 30-minute cycle. ``flush`` is what the scheduler
(and the manual /flush endpoint) calls to actually send everything pending.
"""

from app.clients.ccm_client import CCMClient
from app.clients.ccm_errors import CCMError
from app.config.logger import logger
from app.schemas.screening_schema import ScreeningResult
from app.services.results_queue import results_queue


class ScreeningResultService:
    def __init__(self) -> None:
        self.ccm = CCMClient()
        self.queue = results_queue

    def submit(self, screening: ScreeningResult) -> dict:
        """Accept a screening result and queue it for the next push."""
        self.queue.enqueue(screening.model_dump())
        return {
            "accepted": True,
            "seance_id": screening.seance_id,
            "pending": self.queue.count(),
            "mode": "live" if self.ccm.live else "mock",
            "message": "Result queued; it will be pushed to CCM on the next cycle.",
        }

    def flush(self) -> dict:
        """Push every pending result to CCM. Successful ones are removed;
        failed ones stay queued so the next cycle retries them."""
        pending = self.queue.all()
        sent, failed = 0, 0
        errors: list[dict] = []

        for screening in pending:
            try:
                self.ccm.send_screening_results(screening)
                self.queue.remove(screening["seance_id"])
                sent += 1
            except CCMError as exc:
                failed += 1
                errors.append({"seance_id": screening["seance_id"], "code": exc.code, "message": exc.message})
                logger.error("CCM rejected seance=%s: %s", screening["seance_id"], exc)
            except Exception as exc:  # network / SOAP transport problems -> retry later
                failed += 1
                errors.append({"seance_id": screening["seance_id"], "code": None, "message": str(exc)})
                logger.error("Could not push seance=%s: %s", screening["seance_id"], exc)

        logger.info("Flush complete: %d sent, %d failed, %d still pending", sent, failed, self.queue.count())
        return {"sent": sent, "failed": failed, "pending": self.queue.count(), "errors": errors}
