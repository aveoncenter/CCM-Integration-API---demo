from pydantic import BaseModel


class Distributor(BaseModel):
    """One item returned by the GetDistributeurs* operations (DistributeurCCM)."""

    id: int
    name: str
    manager: str | None = None
    address1: str | None = None
    address2: str | None = None
    address3: str | None = None
    postal_code: str | None = None
    city: str | None = None
    email1: str | None = None
    email2: str | None = None
    phone1: str | None = None
    phone2: str | None = None
    fax1: str | None = None
    fax2: str | None = None
    deleted: bool = False
