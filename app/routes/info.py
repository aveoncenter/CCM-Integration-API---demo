from fastapi import APIRouter

from app.schemas.info_schema import WebServiceInfo
from app.services.info_service import InfoService

router = APIRouter(prefix="/info", tags=["Info"])
service = InfoService()


@router.get("", response_model=WebServiceInfo, summary="GetInfosWebService")
def get_info():
    return service.get_info()
