from pydantic import BaseModel


class Subtitle(BaseModel):
    """One item returned by GetSoustitresAll (SoustitreCCM)."""

    id: int
    name: str
    short_name: str | None = None
    deleted: bool = False
