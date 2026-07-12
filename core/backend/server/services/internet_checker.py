"""Internet connectivity checker for the Toolkit."""

import socket


def has_internet(timeout: int = 3) -> bool:
    """Check if the system has internet access by connecting to github.com:443."""
    try:
        with socket.create_connection(("github.com", 443), timeout=timeout):
            return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False
