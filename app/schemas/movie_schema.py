from pydantic import BaseModel


class Movie(BaseModel):
    """One film returned by the GetFilms* operations (FilmCCM).

    Note: CCM identifies a film by its ``visa`` (a string such as ``"231256"``
    or ``"134/2012"``), NOT by an integer id. There is no "get film by numeric
    id" nor "list all films" SOAP operation, so this API exposes the documented
    search operations instead.
    """

    visa: str
    title: str
    production_year: int | None = None
    distributor_id: int | None = None
    distributor_name: str | None = None
    interdiction_id: int | None = None
    interdiction_name: str | None = None
    interdiction_short_name: str | None = None
    category_id: int | None = None
    category_name: str | None = None
    category_short_name: str | None = None
    release_date: str | None = None
    duration_seconds: int | None = None
    directors: str | None = None
    actors: str | None = None
    rights_start: str | None = None
    rights_end: str | None = None
    visa_start: str | None = None
    visa_end: str | None = None
    registration_number: str | None = None
    registration_date: str | None = None
    deleted: bool = False
