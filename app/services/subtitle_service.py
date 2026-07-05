from app.clients.ccm_client import CCMClient


class SubtitleService:
    def __init__(self) -> None:
        self.ccm = CCMClient()

    def get_all_subtitles(self) -> list[dict]:
        return self.ccm.get_subtitles()
