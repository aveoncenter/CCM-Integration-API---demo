from fastapi import APIRouter

from app.schemas.projection_format_schema import ProjectionFormat
from app.services.projection_format_service import ProjectionFormatService

router = APIRouter(prefix="/projection-formats", tags=["Projection Formats"])
service = ProjectionFormatService()


@router.get("", response_model=list[ProjectionFormat], summary="GetFormatprojectionsAll")
def get_projection_formats():
    return service.get_all_projection_formats()
