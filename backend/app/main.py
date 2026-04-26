from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.app.core.config import settings
from backend.app.database import engine, Base
from backend.app.api.configs import router as configs_router
from backend.app.api.datasets import router as datasets_router
from backend.app.api.runs import router as runs_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: create tables and upload directory on startup."""
    # Ensure upload directory exists
    settings.upload_path.mkdir(parents=True, exist_ok=True)

    # Create all database tables
    Base.metadata.create_all(bind=engine)

    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Local-first dashboard for evaluating LLMs using DeepEval",
    lifespan=lifespan,
)


# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Routers ──────────────────────────────────────────────────────────────────
app.include_router(configs_router)
app.include_router(datasets_router)
app.include_router(runs_router)


# ── Health check ─────────────────────────────────────────────────────────────
@app.get("/api/health", tags=["Health"])
def health_check():
    """Simple health check endpoint."""
    return {"status": "ok", "version": settings.VERSION}


# ── Serve frontend static files in production ────────────────────────────────
_FRONTEND_DIST = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
if _FRONTEND_DIST.is_dir():
    app.mount(
        "/",
        StaticFiles(directory=str(_FRONTEND_DIST), html=True),
        name="frontend",
    )