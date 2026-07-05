from pydantic import BaseModel, Field


class ScreeningResult(BaseModel):
    """Request body for POST /screening-results -> SetSeancesResultats.

    The CCM ``in_login``, ``in_password`` and ``in_controle`` (md5 signature)
    parameters are intentionally NOT part of this model. They are secrets /
    derived values and are added by the CCMClient, never by the caller.
    """

    seance_id: int = Field(..., description="Unique screening id within the cinema (in_seance_id).")
    salle_code_ccm: str = Field(..., description="CCM code of the room (in_salle_code_ccm).")
    seance_dateheure: str = Field(..., description="Screening date/time, format JJ/MM/AAAA HH:MM:SS.")
    film_visa: str = Field(..., description="Film visa (in_film_visa).")
    seance_duree_secondes: int = Field(..., description="Screening duration in seconds.")
    version_id: int = Field(..., description="Version id from GetVersionsAll.")
    formatprojection_id: int = Field(..., description="Projection format id from GetFormatprojectionsAll.")
    soustitre_id: int = Field(..., description="Subtitle id from GetSoustitresAll.")
    capacite: int = Field(..., description="Room capacity.")
    payants: int = Field(..., description="Number of paying spectators.")
    gratuits: int = Field(..., description="Number of free spectators.")
    recette: float = Field(..., description="Box-office takings.")


class ScreeningResultResponse(BaseModel):
    """CCM response for SetSeancesResultats (Erreur block). Code 0 means OK."""

    code: int
    message: str


class SubmitResponse(BaseModel):
    """Returned when a screening result is accepted and queued."""

    accepted: bool
    seance_id: int
    pending: int
    mode: str = Field(..., description="'live' when talking to CCM, 'mock' otherwise.")
    message: str


class PendingResponse(BaseModel):
    """The results currently queued but not yet pushed to CCM."""

    pending: int
    items: list[ScreeningResult]


class FlushError(BaseModel):
    seance_id: int
    code: int | None = None
    message: str


class FlushResponse(BaseModel):
    """Outcome of pushing the queued results to CCM."""

    sent: int
    failed: int
    pending: int
    errors: list[FlushError] = []
