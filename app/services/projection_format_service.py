from app.clients.ccm_client import CCMClient


class ProjectionFormatService:
    def __init__(self) -> None:
        self.ccm = CCMClient()

    def get_all_projection_formats(self) -> list[dict]:
        return self.ccm.get_projection_formats()
