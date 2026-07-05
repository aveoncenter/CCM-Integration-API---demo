from app.clients.ccm_client import CCMClient


class InterdictionService:
    def __init__(self) -> None:
        self.ccm = CCMClient()

    def get_all_interdictions(self) -> list[dict]:
        return self.ccm.get_interdictions()
