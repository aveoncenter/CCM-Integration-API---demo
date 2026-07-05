from fastapi import APIRouter

from app.schemas.interdiction_schema import Interdiction
from app.services.interdiction_service import InterdictionService

router = APIRouter(prefix="/interdictions", tags=["Interdictions"])
service = InterdictionService()


@router.get("", response_model=list[Interdiction], summary="GetInterdictionsAll")
def get_interdictions():
    return service.get_all_interdictions()
