from app.clients.ccm_client import CCMClient


class DistributorService:
    def __init__(self) -> None:
        self.ccm = CCMClient()

    def get_all_distributors(self) -> list[dict]:
        return self.ccm.get_distributors()

    def get_distributor_by_id(self, distributor_id: int) -> dict | None:
        return self.ccm.get_distributor_by_id(distributor_id)

    def get_distributors_by_name(self, name: str) -> list[dict]:
        return self.ccm.get_distributors_by_name(name)
