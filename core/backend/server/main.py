"""Toolkit Backend - Main FastAPI Application."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from server.settings.version import get_version
from server.routes import auth, system, tasks, updates
from server.settings.paths import ensure_storage_dirs, ROOT_DIR

# Ensure storage directories exist on startup
ensure_storage_dirs()

app = FastAPI(
    title="Toolkit",
    description="Sistema local/offline de manutenção de computadores",
    version=get_version(),
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(system.router)
app.include_router(tasks.router)
app.include_router(auth.router)
app.include_router(updates.router)


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "ok",
        "version": get_version(),
    }


@app.get("/api/status")
async def root():
    """API status endpoint."""
    return {
        "name": "Toolkit",
        "status": "online",
        "mode": "offline-local",
        "platform": "linux",
    }


# Serve frontend static files (must be last)
FRONTEND_DIR = ROOT_DIR / "core" / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
