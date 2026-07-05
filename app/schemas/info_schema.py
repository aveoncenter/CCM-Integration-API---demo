from pydantic import BaseModel


class WebServiceInfo(BaseModel):
    """Response of GetInfosWebService."""

    version: str
    date_heure_utc: str
