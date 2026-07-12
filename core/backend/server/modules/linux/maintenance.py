"""Linux maintenance module - controlled and safe operations only."""

import shutil

from server.modules.linux.registry import register_task
from server.services.command_runner import run_command


@register_task(
    task_id="maintenance.fix_broken_packages",
    title="Corrigir Pacotes Quebrados",
    description="Tenta corrigir pacotes quebrados com dpkg --configure e apt-get install -f.",
    category="maintenance",
    danger_level="moderate",
    requires_root=True,
)
async def maintenance_fix_broken_packages(log):
    """Fix broken packages."""
    if not shutil.which("apt-get"):
        await log("apt-get não encontrado.")
        return {"available": False, "message": "apt-get não disponível"}

    await log("Executando dpkg --configure -a...")
    result1 = await run_command(
        ["sudo", "dpkg", "--configure", "-a"],
        timeout=60,
        log_callback=log,
    )

    await log("Executando apt-get install -f -y...")
    result2 = await run_command(
        ["sudo", "apt-get", "install", "-f", "-y"],
        timeout=60,
        log_callback=log,
    )

    return {
        "dpkg_configure": result1["ok"],
        "apt_fix": result2["ok"],
        "output": result1["stdout"] + result2["stdout"],
        "errors": result1["stderr"] + result2["stderr"],
    }


@register_task(
    task_id="maintenance.clean_apt_cache",
    title="Limpar Cache APT",
    description="Limpa o cache do apt-get (autoclean e clean).",
    category="maintenance",
    danger_level="safe",
    requires_root=True,
)
async def maintenance_clean_apt_cache(log):
    """Clean apt cache."""
    if not shutil.which("apt-get"):
        await log("apt-get não encontrado.")
        return {"available": False, "message": "apt-get não disponível"}

    await log("Executando apt-get autoclean...")
    result1 = await run_command(
        ["sudo", "apt-get", "autoclean", "-y"],
        timeout=30,
        log_callback=log,
    )

    await log("Executando apt-get clean...")
    result2 = await run_command(
        ["sudo", "apt-get", "clean", "-y"],
        timeout=30,
        log_callback=log,
    )

    return {
        "autoclean": result1["ok"],
        "clean": result2["ok"],
        "output": result1["stdout"] + result2["stdout"],
        "errors": result1["stderr"] + result2["stderr"],
    }


@register_task(
    task_id="maintenance.clean_journal",
    title="Limpar Journal",
    description="Limpa logs do journalctl com mais de 7 dias.",
    category="maintenance",
    danger_level="safe",
    requires_root=True,
)
async def maintenance_clean_journal(log):
    """Clean old journal logs."""
    if not shutil.which("journalctl"):
        await log("journalctl não encontrado.")
        return {"available": False, "message": "journalctl não disponível"}

    await log("Executando journalctl --vacuum-time=7d...")
    result = await run_command(
        ["sudo", "journalctl", "--vacuum-time=7d"],
        timeout=30,
        log_callback=log,
    )

    return {
        "success": result["ok"],
        "output": result["stdout"],
        "errors": result["stderr"],
    }
