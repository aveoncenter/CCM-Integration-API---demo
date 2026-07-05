"""CCM error handling.

The CCM Web Service does NOT use SOAP faults for business errors. Instead every
response can carry an ``<Erreur>`` block:

    <Erreur><Code>2</Code><Message>Identification incorrecte</Message></Erreur>

Code 0 means success. Any other code is an error. This module centralises the
code table (straight from the documentation) and gives us one exception type
and one helper to detect an error block in a parsed SOAP response.
"""

from __future__ import annotations

# Error code -> human label, copied from the CCM documentation.
CCM_ERROR_CODES: dict[int, str] = {
    0: "OK",
    2: "Identification incorrecte",
    4: "CLEF INCORRECTE",
    8: "PARAMETRES INCOHERENTS",
    9: "ELEMENT INCORRECT",
    1000: "IN_TEST",
    1001: "IN_LOGIN",
    1002: "IN_PASSWORD",
    1003: "IN_DISTRIBUTEURNOM",
    1004: "IN_DISTRIBUTEURID",
    1005: "IN_FILMTITRE",
    1006: "IN_FILMID",
    1007: "IN_FILMVISA",
    1008: "IN_CONTROLE INCORRECT",
    1009: "AUTHENTIFICATION INCORRECTE",
    1010: "IN_SEANCEID",
    1011: "IN_SALLEID",
    1012: "IN_VERSIONID",
    1013: "IN_FORMATPROJECTIONID",
    1014: "IN_SOUSTITREID",
    1015: "IN_DATEHEURE (format)",
    1016: "IN_PAYANTS",
    1017: "IN_GRATUITS",
    1018: "IN_RECETTE",
    1019: "IN_DUREE",
    1020: "IN_CAPACITE",
    1021: "GRATUITS + PAYANTS > CAPACITE",
    1022: "IN_DATE (format)",
}


class CCMError(Exception):
    """Raised when CCM returns an <Erreur> with a non-zero code."""

    def __init__(self, code: int, message: str | None = None) -> None:
        self.code = code
        self.message = message or CCM_ERROR_CODES.get(code, "Unknown CCM error")
        super().__init__(f"CCM error {code}: {self.message}")


def label_for(code: int) -> str:
    return CCM_ERROR_CODES.get(code, "Unknown CCM error")


def raise_if_error(erreur: object) -> None:
    """Inspect a parsed ``Erreur`` node and raise CCMError if code != 0.

    ``erreur`` is whatever zeep deserialised the <Erreur> element into. zeep
    typically exposes child elements as attributes (``erreur.Code``,
    ``erreur.Message``) but may also return a dict, so we handle both.
    """
    if erreur is None:
        return

    if isinstance(erreur, dict):
        code = erreur.get("Code")
        message = erreur.get("Message")
    else:
        code = getattr(erreur, "Code", None)
        message = getattr(erreur, "Message", None)

    if code is None:
        return

    code = int(code)
    if code != 0:
        raise CCMError(code, message)
