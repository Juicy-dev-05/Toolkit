"""Dependency checker for the Toolkit."""

import shutil
import sys


def check_command(name: str) -> bool:
    """Check if a command is available in PATH."""
    return shutil.which(name) is not None


def check_python() -> dict:
    """Check Python installation."""
    return {
        "name": "python3",
        "installed": True,
        "version": sys.version.split()[0],
        "path": sys.executable,
    }


def check_git() -> dict:
    """Check git installation."""
    installed = check_command("git")
    version = None
    if installed:
        import subprocess
        try:
            result = subprocess.run(
                ["git", "--version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            version = result.stdout.strip()
        except Exception:
            pass
    return {
        "name": "git",
        "installed": installed,
        "version": version,
    }


def check_apt() -> dict:
    """Check apt-get installation."""
    installed = check_command("apt-get")
    return {
        "name": "apt-get",
        "installed": installed,
    }


def check_all() -> list:
    """Check all critical dependencies."""
    return [
        check_python(),
        check_git(),
        check_apt(),
    ]
