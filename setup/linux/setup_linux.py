#!/usr/bin/env python3
"""Toolkit - Setup Linux."""

import os
import subprocess
import sys
from pathlib import Path


def find_root():
    """Locate the project root directory."""
    current = Path(__file__).resolve().parent
    while current != current.parent:
        if (current / "core").is_dir():
            return current
        current = current.parent
    return Path(__file__).resolve().parent.parent.parent


def ensure_storage_dirs(root):
    """Create all storage directories."""
    dirs = [
        root / "core" / "storage" / "data" / "database",
        root / "core" / "storage" / "data" / "config",
        root / "core" / "storage" / "data" / "backups",
        root / "core" / "storage" / "data" / "reports",
        root / "core" / "storage" / "runtime" / "logs",
        root / "core" / "storage" / "runtime" / "cache",
        root / "core" / "storage" / "runtime" / "pids",
        root / "core" / "storage" / "vendor" / "wheels",
        root / "core" / "storage" / "updates",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        gitkeep = d / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.touch()
    print("[setup] Pastas de storage criadas/verificadas.")


def create_env_file(root):
    """Create .env from .env.example if it doesn't exist."""
    env_example = root / "core" / "backend" / ".env.example"
    env_file = root / "core" / "backend" / ".env"
    if env_file.exists():
        print("[setup] Arquivo .env já existe. Pulando.")
        return
    if env_example.exists():
        env_file.write_text(env_example.read_text())
        print("[setup] Arquivo .env criado a partir de .env.example.")
    else:
        print("[setup] AVISO: .env.example não encontrado.")


def create_venv(root):
    """Create virtual environment and install dependencies."""
    venv_dir = root / "core" / "backend" / ".venv"
    python_bin = venv_dir / "bin" / "python"
    pip_bin = venv_dir / "bin" / "pip"
    requirements = root / "core" / "backend" / "requirements.txt"
    wheels_dir = root / "core" / "storage" / "vendor" / "wheels"

    if python_bin.exists():
        print("[setup] Virtual environment já existe. Pulando criação.")
    else:
        print("[setup] Criando virtual environment...")
        subprocess.run(
            [sys.executable, "-m", "venv", str(venv_dir)],
            check=True,
        )
        print("[setup] Virtual environment criado.")

    print("[setup] Instalando dependências Python...")

    # Try offline wheels first
    wheel_files = list(wheels_dir.glob("*.whl")) if wheels_dir.exists() else []
    if wheel_files:
        print(f"[setup] Encontradas {len(wheel_files)} wheels offline. Instalando...")
        subprocess.run(
            [str(pip_bin), "install", "--no-index", "--find-links", str(wheels_dir), "-r", str(requirements)],
            check=True,
        )
        print("[setup] Dependências instaladas via wheels offline.")
    else:
        print("[setup] Nenhuma wheel encontrada. Instalando via pip online...")
        subprocess.run(
            [str(pip_bin), "install", "-r", str(requirements)],
            check=True,
        )
        print("[setup] Dependências instaladas via pip.")


def run_migrations(root):
    """Run database migration if available."""
    migrate_module = root / "core" / "backend" / "server" / "database" / "migrate.py"
    if migrate_module.exists():
        print("[setup] Executando migração do banco de dados...")
        venv_python = root / "core" / "backend" / ".venv" / "bin" / "python"
        backend_dir = root / "core" / "backend"
        subprocess.run(
            [str(venv_python), "-m", "server.database.migrate"],
            cwd=str(backend_dir),
            check=True,
        )
        print("[setup] Migração concluída.")
    else:
        print("[setup] Arquivo de migração não encontrado. Pulando.")


def main():
    root = find_root()
    print(f"[setup] Raiz do projeto: {root}")
    print("[setup] Iniciando setup do Toolkit...")
    print("")

    ensure_storage_dirs(root)
    create_env_file(root)
    create_venv(root)
    run_migrations(root)

    print("")
    print("[setup] Setup do Toolkit concluído com sucesso.")


if __name__ == "__main__":
    main()
