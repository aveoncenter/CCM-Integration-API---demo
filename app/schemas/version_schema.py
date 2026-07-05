from pydantic import BaseModel


class Version(BaseModel):
    """One item returned by GetVersionsAll (VersionCCM)."""

    id: int
    name: str
    short_name: str | None = None
    deleted: bool = False
