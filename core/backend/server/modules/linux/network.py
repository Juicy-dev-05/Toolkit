"""Linux network diagnostic module."""

import socket

from server.modules.linux.registry import register_task
from server.services.command_runner import run_command


@register_task(
    task_id="network.ping",
    title="Ping de Rede",
    description="Testa conectividade com ping em 1.1.1.1.",
    category="network",
    danger_level="safe",
)
async def network_ping(log):
    """Ping 1.1.1.1 to test connectivity."""
    await log("Executando ping para 1.1.1.1...")

    result = await run_command(
        ["ping", "-c", "4", "1.1.1.1"],
        timeout=15,
        log_callback=log,
    )

    return {
        "target": "1.1.1.1",
        "success": result["ok"],
        "output": result["stdout"],
        "errors": result["stderr"],
    }


@register_task(
    task_id="network.dns",
    title="Teste de DNS",
    description="Testa resolução DNS para google.com.",
    category="network",
    danger_level="safe",
)
async def network_dns(log):
    """Test DNS resolution."""
    await log("Testando resolução DNS para google.com...")

    result = await run_command(
        ["getent", "hosts", "google.com"],
        timeout=10,
        log_callback=log,
    )

    resolved = result["ok"] and len(result["stdout"]) > 0
    await log(f"DNS resolve: {'OK' if resolved else 'FALHOU'}")

    return {
        "target": "google.com",
        "resolved": resolved,
        "output": result["stdout"],
        "errors": result["stderr"],
    }


@register_task(
    task_id="network.open_ports",
    title="Portas de Rede",
    description="Lista portas TCP/UDP abertas no sistema.",
    category="network",
    danger_level="safe",
)
async def network_open_ports(log):
    """List open network ports."""
    await log("Listando portas de rede abertas...")

    result = await run_command(
        ["ss", "-tulpen"],
        timeout=10,
        log_callback=log,
    )

    if not result["ok"]:
        await log("Não foi possível listar portas. Comando ss pode não estar disponível.")

    return {
        "success": result["ok"],
        "output": result["stdout"],
        "errors": result["stderr"],
    }
