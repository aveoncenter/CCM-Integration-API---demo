from app.clients.ccm_client import CCMClient


class VersionService:
    def __init__(self) -> None:
        self.ccm = CCMClient()

    def get_all_versions(self) -> list[dict]:
        return self.ccm.get_versions()
