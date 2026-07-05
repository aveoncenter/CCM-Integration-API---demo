# =============================================================================
# SCHEMA LAYER  --  Category
# =============================================================================
# BEGINNER NOTE (applies to EVERY schema file):
#
# A "schema" is a CONTRACT that describes the exact shape of the data going in
# or out of the API. We use Pydantic (BaseModel) to define it.
#
# Why bother?
#   * FastAPI reads these classes to VALIDATE data automatically. If the CCM
#     (or the cinema) sends something the wrong type, we find out immediately
#     instead of getting a mysterious crash later.
#   * FastAPI reads these classes to BUILD the interactive /docs page, so the
#     documentation is always in sync with the real code.
#   * It gives clean English field names (id, name, short_name) instead of the
#     raw CCM XML names (Id, Nom, NomCourt).
#
# Think of a schema as the labelled box the data must fit into.
# =============================================================================

from pydantic import BaseModel


class Category(BaseModel):
    """One item returned by GetCategoriesAll (a CategorieCCM in the CCM docs)."""

    # Each line is: field_name: type. The type is enforced at runtime.
    id: int                          # CCM <Id>       -> a whole number, required
    name: str                        # CCM <Nom>      -> text, required
    short_name: str | None = None    # CCM <NomCourt> -> text OR nothing (optional)
    deleted: bool = False            # CCM <Supprime> -> true/false, defaults false
