from fastapi import APIRouter

from app.schemas.version_schema import Version
from app.services.version_service import VersionService

router = APIRouter(prefix="/versions", tags=["Versions"])
service = VersionService()


@router.get("", response_model=list[Version], summary="GetVersionsAll")
def get_versions():
    return service.get_all_versions()
