"""Toolkit Backend Routes - Updates."""

from fastapi import APIRouter

from server.settings.config import AUTO_UPDATE

router = APIRouter(prefix="/api/updates", tags=["updates"])


@router.get("/status")
async def update_status():
    """Check update status."""
    return {
        "auto_update": AUTO_UPDATE,
        "status": "not_implemented_yet",
    }
