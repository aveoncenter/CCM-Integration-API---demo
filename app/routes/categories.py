# =============================================================================
# ROUTE LAYER  --  /categories
# =============================================================================
# BEGINNER NOTE (read this once, it applies to EVERY route file):
#
# A "route" is the front door of the API. It is the URL the cinema calls
# (for example GET http://localhost:8000/categories).
#
# The route's ONLY jobs are:
#   1. Describe the URL, the HTTP method (GET/POST), and the shape of the reply.
#   2. Hand the work to a Service.
#   3. Return whatever the Service gives back.
#
# The route NEVER talks to the CCM directly and NEVER contains business logic.
# Think of it as the waiter in a restaurant: it takes your order to the kitchen
# and brings the food back, but it does not cook.
#
# All the other read routes (interdictions, versions, subtitles, distributors,
# movies, ...) follow this EXACT same pattern. This file is the documented
# example -- once you understand this one, you understand all of them.
# =============================================================================

from fastapi import APIRouter

from app.schemas.category_schema import Category
from app.services.category_service import CategoryService

# APIRouter = a small group of related URLs.
# prefix="/categories" means every URL in this file starts with /categories.
# tags=["Categories"] just groups these endpoints together in the /docs page.
router = APIRouter(prefix="/categories", tags=["Categories"])

# We create the Service once and reuse it. The route "owns" a Service.
service = CategoryService()


# @router.get("") = "when someone sends GET /categories, run the function below".
# response_model=list[Category] tells FastAPI: the answer is a LIST of Category
# objects. FastAPI uses this to validate the data and to auto-generate the docs.
# summary="GetCategoriesAll" is the name of the matching CCM SOAP operation, so
# you can always trace an endpoint back to the official CCM documentation.
@router.get("", response_model=list[Category], summary="GetCategoriesAll")
def get_categories():
    # One line: ask the Service to do the work, return the result. That's it.
    return service.get_all_categories()
