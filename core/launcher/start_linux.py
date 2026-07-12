#!/usr/bin/env python3
"""Toolkit - Start Linux. Starts the backend server."""

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
BACKEND_DIR = ROOT_DIR / "core" / "backend"
VENV_PYTHON = BACKEND_DIR / ".venv" / "bin" / "python"
PID_FILE = ROOT_DIR / "core" / "storage" / "runtime" / "pids" / "toolkit.pid"
SERVER_LOG = ROOT_DIR / "core" / "storage" / "runtime" / "logs" / "server.log"
HOST = "127.0.0.1"
PORT = 8787


def is_running():
    """Check if the backend is already running."""
    if not PID_FILE.exists():
        return False
    try:
        pid = int(PID_FILE.read_text().strip())
        os.kill(pid, 0)
        return True
    except (ValueError, ProcessLookupError, PermissionError):
        return False


def wait_for_server(host, port, timeout=30):
    """Wait for the server to respond."""
    import socket
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=2):
                return True
        except (ConnectionRefusedError, OSError):
            time.sleep(0.5)
    return False


def open_browser(host, port):
    """Open the browser to the Toolkit URL."""
    import webbrowser
    url = f"http://{host}:{port}"
    try:
        webbrowser.open(url)
    except Exception:
        pass


def main():
    if not VENV_PYTHON.exists():
        print("Erro: virtual environment não encontrado.")
        print("Execute ./run_linux.sh primeiro para instalar as dependências.")
        sys.exit(1)

    if is_running():
        pid = int(PID_FILE.read_text().strip())
        print(f"Toolkit já está rodando (PID: {pid}).")
        print(f"Acesse: http://{HOST}:{PORT}")
        sys.exit(0)

    PID_FILE.parent.mkdir(parents=True, exist_ok=True)
    SERVER_LOG.parent.mkdir(parents=True, exist_ok=True)

    log_fd = open(SERVER_LOG, "a")

    proc = subprocess.Popen(
        [
            str(VENV_PYTHON),
            "-m",
            "uvicorn",
            "server.main:app",
            "--host",
            HOST,
            "--port",
            str(PORT),
        ],
        cwd=str(BACKEND_DIR),
        stdout=log_fd,
        stderr=log_fd,
        start_new_session=True,
    )

    PID_FILE.write_text(str(proc.pid))
    print(f"Backend iniciado (PID: {proc.pid}).")
    print(f"Log: {SERVER_LOG}")

    if wait_for_server(HOST, PORT):
        print(f"Servidor respondendo em http://{HOST}:{PORT}")
        open_browser(HOST, PORT)
    else:
        print("Aviso: servidor não respondeu no tempo esperado.")
        print(f"Verifique o log em: {SERVER_LOG}")


if __name__ == "__main__":
    main()
