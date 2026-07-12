#!/usr/bin/env python3
"""Toolkit - Restart Linux. Stops then starts the backend server."""

import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent


def main():
    stop_script = ROOT_DIR / "core" / "launcher" / "stop_linux.py"
    start_script = ROOT_DIR / "core" / "launcher" / "start_linux.py"

    print("=== Toolkit - Reiniciando ===")
    print()

    print("Parando backend...")
    subprocess.run([sys.executable, str(stop_script)], check=False)

    print()
    print("Iniciando backend...")
    subprocess.run([sys.executable, str(start_script)], check=False)


if __name__ == "__main__":
    main()
