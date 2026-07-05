from pydantic import BaseModel


class Interdiction(BaseModel):
    """One item returned by GetInterdictionsAll (InterdictionCCM)."""

    id: int
    name: str
    short_name: str | None = None
    deleted: bool = False
