# =============================================================================
# SERVICE LAYER  --  Categories
# =============================================================================
# BEGINNER NOTE (applies to EVERY service file):
#
# A "Service" sits between the Route (the front door) and the CCMClient (the
# only thing allowed to talk to the CCM web service).
#
# The Service is where BUSINESS LOGIC would live -- things like: combining two
# CCM calls, filtering results, checking rules, transforming data.
#
# For simple read endpoints like this one there is no real logic yet, so the
# Service just forwards the call. That is intentional and correct: the layer
# exists so that WHEN logic is needed later, there is an obvious place to put it
# without touching the route or the client.
#
# Restaurant analogy: the Service is the chef. The waiter (route) brings the
# order; the chef decides how to prepare it; the pantry (CCMClient) supplies the
# raw ingredients.
# =============================================================================

from app.clients.ccm_client import CCMClient


class CategoryService:
    def __init__(self) -> None:
        # The Service holds ONE CCMClient. The client is the only object in the
        # whole app that knows how to reach the CCM (mock data OR real SOAP).
        self.ccm = CCMClient()

    def get_all_categories(self) -> list[dict]:
        # No business rules needed here -> just ask the client and return.
        # If tomorrow we needed to "hide deleted categories", THIS is where
        # that filtering would go, e.g.:
        #   return [c for c in self.ccm.get_categories() if not c["deleted"]]
        return self.ccm.get_categories()
