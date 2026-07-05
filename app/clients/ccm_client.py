"""CCM client: the single boundary that talks to the CCM SOAP Web Service.

This class has two modes and picks one automatically at construction time:

* MOCK mode  -- when the CCM credentials are missing (settings.credentials_ready
  is False). Every method returns the documentation examples. This is what runs
  today and what the whole project was validated against.

* SOAP mode  -- when all four credentials are present. A ``zeep`` client is
  built against the WSDL and every method issues the matching SOAP operation,
  passing in_login / in_password and checking the <Erreur> block on the way out.

Nothing outside this file (routes, services, schemas) knows which mode is active,
so flipping to production is purely a matter of filling in .env.

--------------------------------------------------------------------------------
GO-LIVE NOTE
--------------------------------------------------------------------------------
The SOAP branches below are written against the operation names and parameter
names from the CCM documentation. The exact SHAPE of each response (element and
attribute names) can only be confirmed against the live WSDL. Every place that
depends on that shape is marked with ``# CONFIRM:`` so you know exactly what to
verify against ``<CCM_URL>?WSDL`` on the first real call. The parsing helpers are
defensive (they accept zeep objects, dicts and lists) so most shapes just work.
"""

from __future__ import annotations

import hashlib

from app.clients.ccm_errors import CCMError, raise_if_error
from app.config.logger import logger
from app.config.settings import settings


class CCMClient:
    def __init__(self) -> None:
        self.url = settings.CCM_URL
        self.username = settings.CCM_USERNAME
        self.password = settings.CCM_PASSWORD
        self.private_key = settings.CCM_PRIVATE_KEY
        self._soap = None

        if settings.credentials_ready:
            self._soap = self._build_soap_client()
            logger.info("CCMClient started in SOAP mode (%s)", self.url)
        else:
            logger.info("CCMClient started in MOCK mode (no credentials set)")

    @property
    def live(self) -> bool:
        """True when real SOAP calls are being made."""
        return self._soap is not None

    def _build_soap_client(self):
        # Imported lazily so the app still boots in mock mode without zeep
        # installed. `pip install -r requirements.txt` installs zeep.
        from zeep import Client
        from zeep.transports import Transport

        transport = Transport(timeout=30, operation_timeout=30)
        wsdl = self.url if self.url.lower().endswith("wsdl") else f"{self.url}?WSDL"
        return Client(wsdl, transport=transport)

    # ==================================================================
    # Information -- GetInfosWebService
    # ==================================================================
    def get_info(self) -> dict:
        if not self.live:
            return {"version": "1.0.0.0 (mock)", "date_heure_utc": "01/01/2025 12:00:00"}

        resp = self._soap.service.GetInfosWebService()
        # CONFIRM: field names on the info response.
        return {
            "version": self._attr(resp, "Version"),
            "date_heure_utc": self._attr(resp, "DateHeureUtc"),
        }

    # ==================================================================
    # Reference data (all require in_login / in_password)
    # ==================================================================
    def get_categories(self) -> list[dict]:
        if not self.live:
            return [
                {"id": 40, "name": "Court-métrage", "short_name": "CM", "deleted": False},
                {"id": 41, "name": "Moyen-métrage", "short_name": "MM", "deleted": False},
                {"id": 42, "name": "Long-métrage", "short_name": "LM", "deleted": False},
                {"id": 43, "name": "Documentaire", "short_name": "DOC", "deleted": False},
            ]
        resp = self._soap.service.GetCategoriesAll(in_login=self.username, in_password=self.password)
        return self._parse_reference_list(resp)

    def get_interdictions(self) -> list[dict]:
        if not self.live:
            return [
                {"id": 4, "name": "-12 ans", "short_name": "-12", "deleted": False},
                {"id": 33, "name": "Tout public", "short_name": "TOUT", "deleted": False},
            ]
        resp = self._soap.service.GetInterdictionsAll(in_login=self.username, in_password=self.password)
        return self._parse_reference_list(resp)

    def get_versions(self) -> list[dict]:
        if not self.live:
            return [
                {"id": 44, "name": "Arabe", "short_name": "VA", "deleted": False},
                {"id": 45, "name": "Française", "short_name": "VF", "deleted": False},
            ]
        resp = self._soap.service.GetVersionsAll(in_login=self.username, in_password=self.password)
        return self._parse_reference_list(resp)

    def get_subtitles(self) -> list[dict]:
        if not self.live:
            return [
                {"id": 46, "name": "Arabe", "short_name": "STA", "deleted": False},
                {"id": 47, "name": "Française", "short_name": "STF", "deleted": False},
            ]
        resp = self._soap.service.GetSoustitresAll(in_login=self.username, in_password=self.password)
        return self._parse_reference_list(resp)

    def get_projection_formats(self) -> list[dict]:
        if not self.live:
            return [
                {"id": 25, "name": "Numérique", "short_name": "NUM", "deleted": False},
                {"id": 35, "name": "35 mm", "short_name": "35", "deleted": False},
            ]
        resp = self._soap.service.GetFormatprojectionsAll(in_login=self.username, in_password=self.password)
        return self._parse_reference_list(resp)

    # ==================================================================
    # Distributors
    # ==================================================================
    def get_distributors(self) -> list[dict]:
        if not self.live:
            return list(self._DISTRIBUTORS)
        resp = self._soap.service.GetDistributeursAll(in_login=self.username, in_password=self.password)
        return self._parse_distributor_list(resp)

    def get_distributor_by_id(self, distributor_id: int) -> dict | None:
        if not self.live:
            for d in self._DISTRIBUTORS:
                if d["id"] == distributor_id:
                    return d
            return None
        resp = self._soap.service.GetDistributeursById(
            in_login=self.username, in_password=self.password, in_distributeurid=distributor_id
        )
        parsed = self._parse_distributor_list(resp)
        return parsed[0] if parsed else None

    def get_distributors_by_name(self, name: str) -> list[dict]:
        if not self.live:
            needle = name.strip().lower()
            return [d for d in self._DISTRIBUTORS if needle in d["name"].lower()]
        resp = self._soap.service.GetDistributeursByNom(
            in_login=self.username, in_password=self.password, in_distributeurnom=name
        )
        return self._parse_distributor_list(resp)

    # ==================================================================
    # Films
    # ==================================================================
    def get_movie_by_visa(self, visa: str) -> dict | None:
        if not self.live:
            for f in self._FILMS:
                if f["visa"] == visa:
                    return f
            return None
        resp = self._soap.service.GetFilmsByVisa(
            in_login=self.username, in_password=self.password, in_filmvisa=visa
        )
        parsed = self._parse_film_list(resp)
        return parsed[0] if parsed else None

    def get_movies_by_title(self, title: str) -> list[dict]:
        if not self.live:
            needle = title.strip().lower()
            return [f for f in self._FILMS if needle in f["title"].lower()]
        resp = self._soap.service.GetFilmsByTitre(
            in_login=self.username, in_password=self.password, in_filmtitre=title
        )
        return self._parse_film_list(resp)

    def get_movies_by_release_period(self, start: str, end: str) -> list[dict]:
        # Dates are CCM format JJ/MM/AAAA. CCM caps the result at 30 films.
        if not self.live:
            return list(self._FILMS)[:30]
        resp = self._soap.service.GetFilmsByPeriodeSortie(
            in_login=self.username,
            in_password=self.password,
            in_filmdatesortiedebut=start,
            in_filmdatesortiefin=end,
        )
        return self._parse_film_list(resp)

    def get_movies_by_update_period(self, start: str, end: str) -> list[dict]:
        if not self.live:
            return list(self._FILMS)[:30]
        resp = self._soap.service.GetFilmsByPeriodeMaj(
            in_login=self.username,
            in_password=self.password,
            in_filmdatemajdebut=start,
            in_filmdatemajfin=end,
        )
        return self._parse_film_list(resp)

    # ==================================================================
    # Write operation -- SetSeancesResultats
    # ==================================================================
    def send_screening_results(self, screening: dict) -> dict:
        """Push ONE screening result to CCM (SetSeancesResultats).

        Raises CCMError if CCM refuses the row so the caller / scheduler can
        keep it queued for retry. Returns {code, message} on success.
        """
        control = self._compute_control(screening)

        if not self.live:
            logger.info(
                "SetSeancesResultats seance=%s control=%s (MOCK, not sent)",
                screening.get("seance_id"),
                control,
            )
            return {"code": 0, "message": "OK"}

        resp = self._soap.service.SetSeancesResultats(
            in_login=self.username,
            in_password=self.password,
            in_seance_id=screening["seance_id"],
            in_salle_code_ccm=screening["salle_code_ccm"],
            in_seance_dateheure=screening["seance_dateheure"],
            in_film_visa=screening["film_visa"],
            in_seance_duree_secondes=screening["seance_duree_secondes"],
            in_version_id=screening["version_id"],
            in_formatprojection_id=screening["formatprojection_id"],
            in_soustitre_id=screening["soustitre_id"],
            in_capacite=screening["capacite"],
            in_payants=screening["payants"],
            in_gratuits=screening["gratuits"],
            in_recette=self._fmt_recette(screening["recette"]),
            in_controle=control,
        )
        # CONFIRM: SetSeancesResultats returns an <Erreur> block.
        raise_if_error(resp)
        return {"code": 0, "message": "OK"}

    # ------------------------------------------------------------------
    # md5 control signature
    # ------------------------------------------------------------------
    def _compute_control(self, s: dict) -> str:
        """md5 of all fields (documented order) + private key.

        Verified against the documentation worked example, which must produce
        8ca3d9b7b6539e608cc22d6474613b06.
        """
        raw = (
            f"{self.username}{self.password}{s['seance_id']}{s['salle_code_ccm']}"
            f"{s['seance_dateheure']}{s['film_visa']}{s['seance_duree_secondes']}"
            f"{s['version_id']}{s['formatprojection_id']}{s['soustitre_id']}"
            f"{s['capacite']}{s['payants']}{s['gratuits']}{self._fmt_recette(s['recette'])}"
            f"{self.private_key}"
        )
        return hashlib.md5(raw.encode("utf-8")).hexdigest()

    def _fmt_recette(self, value) -> str:
        """Serialise the takings EXACTLY as CCM expects them in the md5 string.

        The one worked example uses 2 decimals ("5456.23"). We format with a
        fixed number of decimals (settings.CCM_RECETTE_DECIMALS) so that values
        like 5456.20 become "5456.20" and never the Python-default "5456.2",
        which would break the control (CCM error 1008).
        """
        return f"{float(value):.{settings.CCM_RECETTE_DECIMALS}f}"

    # ------------------------------------------------------------------
    # Response parsing helpers (defensive: zeep object | dict | list)
    # ------------------------------------------------------------------
    @staticmethod
    def _attr(node, name, default=None):
        if node is None:
            return default
        if isinstance(node, dict):
            return node.get(name, default)
        return getattr(node, name, default)

    @staticmethod
    def _as_list(node) -> list:
        """Normalise a SOAP collection into a plain list of item nodes.

        zeep may return: None, a single object, a list, or a wrapper object
        whose only child is the list. We also unwrap a common ArrayOfX shape.
        """
        if node is None:
            return []
        if isinstance(node, list):
            return node
        # Unwrap a wrapper that holds a single list-valued child.
        if not isinstance(node, (str, int, float, bool)):
            values = node.values() if isinstance(node, dict) else vars(node).values() if hasattr(node, "__dict__") else []
            for v in values:
                if isinstance(v, list):
                    return v
        return [node]

    def _parse_reference_list(self, resp) -> list[dict]:
        # CONFIRM: element names Id / Nom / NomCourt / Supprime.
        out = []
        for item in self._as_list(resp):
            out.append(
                {
                    "id": self._to_int(self._attr(item, "Id")),
                    "name": self._attr(item, "Nom"),
                    "short_name": self._attr(item, "NomCourt"),
                    "deleted": self._to_bool(self._attr(item, "Supprime")),
                }
            )
        return out

    def _parse_distributor_list(self, resp) -> list[dict]:
        # CONFIRM: distributor element/attribute names.
        out = []
        for d in self._as_list(resp):
            out.append(
                {
                    "id": self._to_int(self._attr(d, "Id")),
                    "name": self._attr(d, "Nom"),
                    "manager": self._attr(d, "Responsable"),
                    "address1": self._attr(d, "Adresse1"),
                    "address2": self._attr(d, "Adresse2"),
                    "address3": self._attr(d, "Adresse3"),
                    "postal_code": self._attr(d, "CodePostal"),
                    "city": self._attr(d, "Ville"),
                    "email1": self._attr(d, "Email1"),
                    "email2": self._attr(d, "Email2"),
                    "phone1": self._attr(d, "Tel1"),
                    "phone2": self._attr(d, "Tel2"),
                    "fax1": self._attr(d, "Fax1"),
                    "fax2": self._attr(d, "Fax2"),
                    "deleted": self._to_bool(self._attr(d, "Supprime")),
                }
            )
        return out

    def _parse_film_list(self, resp) -> list[dict]:
        # CONFIRM: film element/attribute names.
        out = []
        for f in self._as_list(resp):
            out.append(
                {
                    "visa": self._attr(f, "Visa"),
                    "title": self._attr(f, "Titre"),
                    "production_year": self._to_int(self._attr(f, "AnneeProduction")),
                    "distributor_id": self._to_int(self._attr(f, "DistributeurId")),
                    "distributor_name": self._attr(f, "DistributeurNom"),
                    "interdiction_id": self._to_int(self._attr(f, "InterdictionId")),
                    "interdiction_name": self._attr(f, "InterdictionNom"),
                    "interdiction_short_name": self._attr(f, "InterdictionNomCourt"),
                    "category_id": self._to_int(self._attr(f, "CategorieId")),
                    "category_name": self._attr(f, "CategorieNom"),
                    "category_short_name": self._attr(f, "CategorieNomCourt"),
                    "release_date": self._attr(f, "DateSortie"),
                    "duration_seconds": self._to_int(self._attr(f, "Duree")),
                    "directors": self._attr(f, "Realisateurs"),
                    "actors": self._attr(f, "Acteurs"),
                    "rights_start": self._attr(f, "DroitDebut"),
                    "rights_end": self._attr(f, "DroitFin"),
                    "visa_start": self._attr(f, "VisaDebut"),
                    "visa_end": self._attr(f, "VisaFin"),
                    "registration_number": self._attr(f, "EnregistrementNumero"),
                    "registration_date": self._attr(f, "EnregistrementDate"),
                    "deleted": self._to_bool(self._attr(f, "Supprime")),
                }
            )
        return out

    @staticmethod
    def _to_int(value):
        if value is None or value == "":
            return None
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _to_bool(value):
        if isinstance(value, bool):
            return value
        if value is None:
            return False
        return str(value).strip().lower() in {"true", "1", "oui", "yes"}

# ======================================================================
# Mock data (modelled on the CCM documentation examples)
# ======================================================================
# The two "anchor" records below are copied verbatim from the CCM documentation
# so the documented visa (231256) and the md5 control-signature example keep
# working exactly. Everything else is generated deterministically at import
# time so the demo exposes a full, realistic-looking catalogue:
#   * 100 films
#   * 100 distributors
# All of this still lives inside the CCM client layer, so routes/services never
# touch mock data directly. When real credentials are set the client switches
# to SOAP mode and none of this is used.

_CATEGORIES_REF = [
    (40, "Court-metrage", "CM"),
    (41, "Moyen-metrage", "MM"),
    (42, "Long-metrage", "LM"),
    (43, "Documentaire", "DOC"),
]

# Only the two interdictions documented by CCM, to stay consistent with
# get_interdictions().
_INTERDICTIONS_REF = [
    (33, "Tout public", "TOUT"),
    (4, "-12 ans", "-12"),
]

_ANCHOR_DISTRIBUTORS = [
    {
        "id": 1,
        "name": "3 DIS FILMS SARL",
        "manager": "Saad Chraibi /Omar Chraibi/ Mostafa Derkaoui",
        "address1": "Residence de l'amitie - Rdc App n2",
        "address2": "Rue Roussillon",
        "address3": "Quartier des hopitaux",
        "postal_code": None,
        "city": "Casablanca",
        "email1": None,
        "email2": None,
        "phone1": "0522 48 51 06",
        "phone2": None,
        "fax1": "0522 48 51 07",
        "fax2": None,
        "deleted": False,
    },
    {
        "id": 2,
        "name": "AGENCE UNIVERSELLE CINE-THEATRE",
        "manager": "Kamal BARAKAT",
        "address1": "BP n 120",
        "address2": None,
        "address3": None,
        "postal_code": None,
        "city": "Tanger",
        "email1": None,
        "email2": None,
        "phone1": "0539 94 61 33",
        "phone2": "0539 94 25 65",
        "fax1": "0539 34 22 03",
        "fax2": None,
        "deleted": False,
    },
    {
        "id": 5,
        "name": "CANAL 4",
        "manager": None,
        "address1": None,
        "address2": None,
        "address3": None,
        "postal_code": None,
        "city": None,
        "email1": None,
        "email2": None,
        "phone1": None,
        "phone2": None,
        "fax1": None,
        "fax2": None,
        "deleted": False,
    },
    {
        "id": 27,
        "name": "ZAZA FILMS",
        "manager": None,
        "address1": None,
        "address2": None,
        "address3": None,
        "postal_code": None,
        "city": None,
        "email1": None,
        "email2": None,
        "phone1": None,
        "phone2": None,
        "fax1": None,
        "fax2": None,
        "deleted": False,
    },
]

_ANCHOR_FILMS = [
    {
        "visa": "231256",
        "title": "ZERO",
        "production_year": 2010,
        "distributor_id": 5,
        "distributor_name": "CANAL 4",
        "interdiction_id": 33,
        "interdiction_name": "Tout public",
        "interdiction_short_name": "TOUT",
        "category_id": 43,
        "category_name": "Documentaire",
        "category_short_name": "DOC",
        "release_date": "09/04/2013 15:23:06",
        "duration_seconds": 5400,
        "directors": None,
        "actors": None,
        "rights_start": "22/04/2013 18:33:35",
        "rights_end": "28/04/2013 18:33:35",
        "visa_start": "01/04/2013 18:33:35",
        "visa_end": "09/06/2013 18:33:35",
        "registration_number": "4444/2013",
        "registration_date": "17/04/2013 18:33:35",
        "deleted": False,
    },
    {
        "visa": "134/2012",
        "title": "LES CHEVAUX DE DIEU",
        "production_year": 2012,
        "distributor_id": 27,
        "distributor_name": "ZAZA FILMS",
        "interdiction_id": 4,
        "interdiction_name": "-12 ans",
        "interdiction_short_name": "-12",
        "category_id": 42,
        "category_name": "Long-metrage",
        "category_short_name": "LM",
        "release_date": "23/04/2013 15:16:31",
        "duration_seconds": 6900,
        "directors": "NABIL AYOUCH",
        "actors": "Abdelhakim Rachid, Abdelilah Rachid",
        "rights_start": "23/04/2013 15:16:31",
        "rights_end": None,
        "visa_start": "27/12/2012 15:16:31",
        "visa_end": "23/04/2013 15:16:31",
        "registration_number": "2325",
        "registration_date": "27/12/2012 15:16:31",
        "deleted": False,
    },
]

_DIST_PREFIXES = [
    "ATLAS", "SAHARA", "MEDINA", "OCEAN", "ROYAL", "NASSIM", "ANFA", "ZENITH",
    "HORIZON", "KASBAH", "ORIENT", "LUMIERE", "PHENIX", "SIROCCO", "ALHAMBRA",
]
_DIST_SUFFIXES = [
    "FILMS", "PRODUCTIONS", "DISTRIBUTION", "CINEMA", "VISION", "STUDIOS",
    "PICTURES", "MEDIA", "ART PROD", "ECRAN",
]
_CITIES = [
    "Casablanca", "Rabat", "Marrakech", "Tanger", "Fes", "Agadir", "Meknes",
    "Oujda", "Tetouan", "Kenitra",
]
_MANAGERS = [
    "Youssef Alaoui", "Salma Bennani", "Karim Idrissi", "Nadia Tazi",
    "Hicham El Fassi", "Leila Berrada", "Omar Sqalli", "Fatima Zahra",
    "Rachid Guerraoui", "Sanaa Alami",
]


def _build_mock_distributors() -> list:
    out = [dict(d) for d in _ANCHOR_DISTRIBUTORS]
    n = 0
    while len(out) < 100:
        prefix = _DIST_PREFIXES[n % len(_DIST_PREFIXES)]
        suffix = _DIST_SUFFIXES[(n // len(_DIST_PREFIXES)) % len(_DIST_SUFFIXES)]
        city = _CITIES[n % len(_CITIES)]
        manager = _MANAGERS[n % len(_MANAGERS)]
        did = 100 + n
        slug = (prefix + suffix.split()[0]).lower()
        out.append(
            {
                "id": did,
                "name": prefix + " " + suffix,
                "manager": manager,
                "address1": str(10 + (n % 80)) + " Avenue Mohammed V",
                "address2": None,
                "address3": None,
                "postal_code": str(20000 + (n * 137) % 60000),
                "city": city,
                "email1": "contact@" + slug + ".ma",
                "email2": None,
                "phone1": "05{:02d} {:02d} {:02d} {:02d}".format(
                    22 + (n % 9), 10 + n % 80, 10 + (n * 3) % 80, 10 + (n * 7) % 80
                ),
                "phone2": None,
                "fax1": None,
                "fax2": None,
                "deleted": False,
            }
        )
        n += 1
    return out


_TITLE_A = [
    "LE SILENCE", "LA NUIT", "LES RACINES", "UN RETOUR", "OMBRE", "SOLEIL",
    "LE VENT", "MEMOIRE", "HORIZON", "VOYAGE", "LA PROMESSE", "L'ENVOL",
    "TRACES", "LE SERMENT",
]
_TITLE_B = [
    "DE CASABLANCA", "DES SABLES", "D'ATLAS", "OUBLIE", "PERDU", "D'ORIENT",
    "DU SUD", "BRISE", "ETERNEL", "SECRET", "DE LA MEDINA", "INTERDIT",
]
_DIRECTORS = [
    "Nabil Ayouch", "Faouzi Bensaidi", "Leila Kilani", "Hicham Lasri",
    "Maryam Touzani", "Ismael Ferroukhi", "Narjiss Nejjar", "Hakim Belabbes",
]
_ACTORS = [
    "Lubna Azabal, Nisrin Erradi", "Younes Bouab, Amine Ennaji",
    "Said Bey, Fatima Attif", "Aziz Hattab, Rawia",
    "Mohamed Choubi, Hind Saadidi",
]


def _build_mock_films() -> list:
    out = [dict(f) for f in _ANCHOR_FILMS]
    distributors = _build_mock_distributors()
    n = 0
    while len(out) < 100:
        cat = _CATEGORIES_REF[n % len(_CATEGORIES_REF)]
        inter = _INTERDICTIONS_REF[n % len(_INTERDICTIONS_REF)]
        dist = distributors[n % len(distributors)]
        year = 2005 + (n % 20)
        day = (n % 28) + 1
        month = (n % 12) + 1
        stamp = "{:02d}/{:02d}/{} 14:30:00".format(day, month, year)
        visa = str(300000 + n)
        title = _TITLE_A[n % len(_TITLE_A)] + " " + _TITLE_B[(n // len(_TITLE_A)) % len(_TITLE_B)]
        out.append(
            {
                "visa": visa,
                "title": title,
                "production_year": year,
                "distributor_id": dist["id"],
                "distributor_name": dist["name"],
                "interdiction_id": inter[0],
                "interdiction_name": inter[1],
                "interdiction_short_name": inter[2],
                "category_id": cat[0],
                "category_name": cat[1],
                "category_short_name": cat[2],
                "release_date": stamp,
                "duration_seconds": 3600 + (n % 60) * 60,
                "directors": _DIRECTORS[n % len(_DIRECTORS)],
                "actors": _ACTORS[n % len(_ACTORS)],
                "rights_start": stamp,
                "rights_end": None,
                "visa_start": stamp,
                "visa_end": None,
                "registration_number": str(1000 + n) + "/" + str(year),
                "registration_date": stamp,
                "deleted": False,
            }
        )
        n += 1
    return out


CCMClient._DISTRIBUTORS = _build_mock_distributors()
CCMClient._FILMS = _build_mock_films()
