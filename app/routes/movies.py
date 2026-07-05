from fastapi import APIRouter, HTTPException, Query

from app.schemas.movie_schema import Movie
from app.services.movie_service import MovieService

router = APIRouter(prefix="/movies", tags=["Movies"])
service = MovieService()

# NOTE: CCM has no "list all films" nor "film by numeric id" operation.
# Films are only reachable through the documented search operations below.


@router.get("/visa/{visa}", response_model=Movie, summary="GetFilmsByVisa")
def get_movie_by_visa(visa: str):
    movie = service.get_movie_by_visa(visa)
    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie


@router.get("/search", response_model=list[Movie], summary="GetFilmsByTitre")
def search_movies_by_title(
    title: str = Query(..., min_length=1, max_length=50, description="Text contained in the film title."),
):
    return service.get_movies_by_title(title)


@router.get("/release-period", response_model=list[Movie], summary="GetFilmsByPeriodeSortie")
def get_movies_by_release_period(
    start: str = Query(..., description="Release start date, format JJ/MM/AAAA."),
    end: str = Query(..., description="Release end date, format JJ/MM/AAAA."),
):
    return service.get_movies_by_release_period(start, end)


@router.get("/update-period", response_model=list[Movie], summary="GetFilmsByPeriodeMaj")
def get_movies_by_update_period(
    start: str = Query(..., description="Update start date, format JJ/MM/AAAA."),
    end: str = Query(..., description="Update end date, format JJ/MM/AAAA."),
):
    return service.get_movies_by_update_period(start, end)
