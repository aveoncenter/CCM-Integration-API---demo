from fastapi import APIRouter

from app.schemas.screening_schema import (
    FlushResponse,
    PendingResponse,
    ScreeningResult,
    SubmitResponse,
)
from app.services.screening_result_service import ScreeningResultService

router = APIRouter(prefix="/screening-results", tags=["Screening Results"])
service = ScreeningResultService()


@router.post("", response_model=SubmitResponse, summary="Queue a screening result (SetSeancesResultats)")
def submit_screening_result(payload: ScreeningResult):
    """Accept a screening result and queue it for the next CCM push cycle."""
    return service.submit(payload)


@router.get("/pending", response_model=PendingResponse, summary="List results awaiting push")
def list_pending():
    """Inspect the screening results that are queued but not yet sent to CCM."""
    return {"pending": service.queue.count(), "items": service.queue.all()}


@router.post("/flush", response_model=FlushResponse, summary="Push all pending results now")
def flush_now():
    """Force an immediate push of every pending result (also runs every 30 min)."""
    return service.flush()
