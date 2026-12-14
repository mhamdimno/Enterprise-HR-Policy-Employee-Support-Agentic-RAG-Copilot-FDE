import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.api.routes import router
from app.core.config import BASE_DIR, get_settings
from app.core.logging import configure_logging
from app.services.audit import init_db
from app.services.bootstrap import bootstrap_index


configure_logging()
logger = logging.getLogger(__name__)
settings = get_settings()
init_db()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Seed the vector index on first boot so a fresh container answers."""
    try:
        stats = bootstrap_index()
        logger.info("Index bootstrap: %s", stats)
    except Exception:  # noqa: BLE001 - never block startup on seeding
        logger.exception("Index bootstrap failed; answers may lack private evidence")
    yield


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)
app.include_router(router)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "app_name": settings.app_name})
