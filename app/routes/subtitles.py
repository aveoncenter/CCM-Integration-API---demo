from fastapi import APIRouter

from app.schemas.subtitle_schema import Subtitle
from app.services.subtitle_service import SubtitleService

router = APIRouter(prefix="/subtitles", tags=["Subtitles"])
service = SubtitleService()


@router.get("", response_model=list[Subtitle], summary="GetSoustitresAll")
def get_subtitles():
    return service.get_all_subtitles()
