from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config.logger import logger
from app.config.settings import settings
from app.routes.categories import router as categories_router
from app.routes.distributors import router as distributors_router
from app.routes.info import router as info_router
from app.routes.interdictions import router as interdictions_router
from app.routes.movies import router as movies_router
from app.routes.projection_formats import router as projection_formats_router
from app.routes.screening_results import router as screening_results_router
from app.routes.subtitles import router as subtitles_router
from app.routes.versions import router as versions_router
from app.scheduler import scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: launch the 30-minute results push loop.
    mode = "LIVE (SOAP)" if settings.credentials_ready else "MOCK (no credentials)"
    logger.info("Starting %s in %s mode", settings.APP_NAME, mode)
    scheduler.start()
    try:
        yield
    finally:
        # Shutdown: stop the loop cleanly.
        await scheduler.stop()


app = FastAPI(
    title=settings.APP_NAME,
    description="Intermediary REST API between the Cinema application and the CCM SOAP Web Service.",
    version=settings.VERSION,
    lifespan=lifespan,
)

# Register routers
app.include_router(info_router)
app.include_router(categories_router)
app.include_router(interdictions_router)
app.include_router(versions_router)
app.include_router(subtitles_router)
app.include_router(projection_formats_router)
app.include_router(distributors_router)
app.include_router(movies_router)
app.include_router(screening_results_router)


@app.get("/", tags=["Root"])
def root():
    return {
        "status": "running",
        "mode": "live" if settings.credentials_ready else "mock",
        "message": "Welcome to CCM Integration API",
    }
