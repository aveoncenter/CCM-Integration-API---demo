from pydantic import BaseModel


class ProjectionFormat(BaseModel):
    """One item returned by GetFormatprojectionsAll (FormatprojectionCCM)."""

    id: int
    name: str
    short_name: str | None = None
    deleted: bool = False
