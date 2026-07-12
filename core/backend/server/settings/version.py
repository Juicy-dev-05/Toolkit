"""Version information for the Toolkit backend."""

from pathlib import Path

from server.settings.paths import VERSION_FILE


def get_version():
    """Read the version from core/VERSION."""
    if VERSION_FILE.exists():
        return VERSION_FILE.read_text().strip()
    return "0.1.0"
