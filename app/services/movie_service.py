from app.clients.ccm_client import CCMClient


class MovieService:
    def __init__(self) -> None:
        self.ccm = CCMClient()

    def get_movie_by_visa(self, visa: str) -> dict | None:
        return self.ccm.get_movie_by_visa(visa)

    def get_movies_by_title(self, title: str) -> list[dict]:
        return self.ccm.get_movies_by_title(title)

    def get_movies_by_release_period(self, start: str, end: str) -> list[dict]:
        return self.ccm.get_movies_by_release_period(start, end)

    def get_movies_by_update_period(self, start: str, end: str) -> list[dict]:
        return self.ccm.get_movies_by_update_period(start, end)
