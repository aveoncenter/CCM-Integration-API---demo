from app.clients.ccm_client import CCMClient


class InfoService:
    def __init__(self) -> None:
        self.ccm = CCMClient()

    def get_info(self) -> dict:
        return self.ccm.get_info()
