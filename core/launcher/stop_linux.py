#!/usr/bin/env python3
"""Toolkit - Stop Linux. Stops the backend server."""

import os
import signal
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
PID_FILE = ROOT_DIR / "core" / "storage" / "runtime" / "pids" / "toolkit.pid"


def main():
    if not PID_FILE.exists():
        print("Nenhum PID encontrado. Toolkit pode não estar rodando.")
        sys.exit(0)

    try:
        pid = int(PID_FILE.read_text().strip())
    except ValueError:
        print("Arquivo PID inválido. Removendo...")
        PID_FILE.unlink(missing_ok=True)
        sys.exit(1)

    try:
        os.kill(pid, signal.SIGTERM)
        print(f"Sinal SIGTERM enviado para o processo {pid}.")
    except ProcessLookupError:
        print(f"Processo {pid} não encontrado. Pode já ter encerrado.")
    except PermissionError:
        print(f"Sem permissão para encerrar o processo {pid}.")
        sys.exit(1)

    # Wait briefly and check
    import time
    time.sleep(1)
    try:
        os.kill(pid, 0)
        print(f"Processo {pid} ainda ativo. Enviando SIGKILL...")
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass

    PID_FILE.unlink(missing_ok=True)
    print("Toolkit encerrado.")


if __name__ == "__main__":
    main()
