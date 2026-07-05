from fastapi import APIRouter, HTTPException, Query

from app.schemas.distributor_schema import Distributor
from app.services.distributor_service import DistributorService

router = APIRouter(prefix="/distributors", tags=["Distributors"])
service = DistributorService()


@router.get("", response_model=list[Distributor], summary="GetDistributeursAll")
def get_distributors():
    return service.get_all_distributors()


@router.get("/search", response_model=list[Distributor], summary="GetDistributeursByNom")
def search_distributors(
    name: str = Query(..., min_length=1, max_length=50, description="Text contained in the distributor name."),
):
    return service.get_distributors_by_name(name)


@router.get("/{distributor_id}", response_model=Distributor, summary="GetDistributeursById")
def get_distributor(distributor_id: int):
    distributor = service.get_distributor_by_id(distributor_id)
    if distributor is None:
        raise HTTPException(status_code=404, detail="Distributor not found")
    return distributor
