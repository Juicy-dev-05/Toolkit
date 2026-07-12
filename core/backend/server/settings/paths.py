"""Centralized path configuration for the Toolkit."""

from pathlib import Path


def _find_root():
    """Walk up from this file to find the project root (contains core/)."""
    current = Path(__file__).resolve()
    while current != current.parent:
        if (current / "core").is_dir():
            return current
        current = current.parent
    return Path(__file__).resolve().parent.parent.parent.parent


ROOT_DIR = _find_root()
CORE_DIR = ROOT_DIR / "core"
BACKEND_DIR = CORE_DIR / "backend"
STORAGE_DIR = CORE_DIR / "storage"
DATA_DIR = STORAGE_DIR / "data"
DATABASE_DIR = DATA_DIR / "database"
RUNTIME_DIR = STORAGE_DIR / "runtime"
LOGS_DIR = RUNTIME_DIR / "logs"
CACHE_DIR = RUNTIME_DIR / "cache"
PIDS_DIR = RUNTIME_DIR / "pids"
VENDOR_DIR = STORAGE_DIR / "vendor"
WHEELS_DIR = VENDOR_DIR / "wheels"
UPDATES_DIR = STORAGE_DIR / "updates"
DB_PATH = DATABASE_DIR / "toolkit.db"
PID_FILE = PIDS_DIR / "toolkit.pid"
SERVER_LOG = LOGS_DIR / "server.log"
ENV_FILE = BACKEND_DIR / ".env"
VERSION_FILE = CORE_DIR / "VERSION"


def ensure_storage_dirs():
    """Create all required storage directories."""
    dirs = [
        DATA_DIR,
        DATA_DIR / "config",
        DATA_DIR / "backups",
        DATA_DIR / "reports",
        DATABASE_DIR,
        RUNTIME_DIR,
        LOGS_DIR,
        CACHE_DIR,
        PIDS_DIR,
        VENDOR_DIR,
        WHEELS_DIR,
        UPDATES_DIR,
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        gitkeep = d / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.touch()
