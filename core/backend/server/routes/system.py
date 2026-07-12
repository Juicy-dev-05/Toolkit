"""Toolkit Backend Routes - System."""

from fastapi import APIRouter

import psutil
import platform
import socket

router = APIRouter(prefix="/api/system", tags=["system"])


@router.get("/health")
async def system_health():
    """System health check."""
    return {
        "status": "online",
        "mode": "offline-local",
        "platform": "linux",
    }


@router.get("/info")
async def system_info():
    """Get detailed system information."""
    import time

    hostname = socket.gethostname()
    system = platform.system()
    kernel = platform.release()

    try:
        import distro
        distro_name = distro.name(pretty=False) + " " + distro.version()
    except ImportError:
        distro_name = "N/A"

    cpu_percent = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    uptime = int(time.time() - psutil.boot_time())

    return {
        "hostname": hostname,
        "system": system,
        "kernel": kernel,
        "distro": distro_name,
        "cpu_percent": cpu_percent,
        "memory_percent": round(mem.percent, 1),
        "disk_percent": round(disk.percent, 1),
        "uptime_seconds": uptime,
    }
