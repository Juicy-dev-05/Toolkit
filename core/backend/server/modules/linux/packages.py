"""Linux packages management module."""

import shutil

from server.modules.linux.registry import register_task
from server.services.command_runner import run_command


@register_task(
    task_id="packages.apt_check",
    title="Verificação APT",
    description="Verifica integridade dos pacotes instalados com apt-get check.",
    category="packages",
    danger_level="safe",
)
async def packages_apt_check(log):
    """Check apt package integrity."""
    if not shutil.which("apt-get"):
        await log("apt-get não encontrado. Sistema não é Debian/Ubuntu.")
        return {"available": False, "message": "apt-get não disponível"}

    await log("Executando apt-get check...")
    result = await run_command(
        ["apt-get", "check"],
        timeout=30,
        log_callback=log,
    )

    return {
        "available": True,
        "success": result["ok"],
        "output": result["stdout"],
        "errors": result["stderr"],
    }


@register_task(
    task_id="packages.updates_available",
    title="Atualizações Disponíveis",
    description="Lista pacotes que têm atualizações disponíveis (sem instalar).",
    category="packages",
    danger_level="safe",
)
async def packages_updates_available(log):
    """Check for available package updates."""
    if not shutil.which("apt-get"):
        await log("apt-get não encontrado.")
        return {"available": False, "message": "apt-get não disponível"}

    await log("Verificando atualizações disponíveis...")
    await log("Executando apt-get update (somente lista)...")
    await run_command(
        ["apt-get", "update", "-qq"],
        timeout=60,
        log_callback=log,
    )

    await log("Executando apt-get -s upgrade (simulação)...")
    result = await run_command(
        ["apt-get", "-s", "upgrade"],
        timeout=60,
        log_callback=log,
    )

    return {
        "available": True,
        "success": result["ok"],
        "output": result["stdout"],
        "errors": result["stderr"],
    }
