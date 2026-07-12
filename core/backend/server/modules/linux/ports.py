"""Linux ports monitoring module."""

import shutil

import psutil

from server.modules.linux.registry import register_task
from server.services.command_runner import run_command


# Ports that commonly conflict with development tools
COMMON_PORTS = [3000, 5173, 8000, 8080, 8787, 3306, 5432, 6379]


@register_task(
    task_id="ports.listening",
    title="Portas em Escuta",
    description="Lista todas as portas TCP/UDP que estão escutando.",
    category="ports",
    danger_level="safe",
)
async def ports_listening(log):
    """List all listening ports."""
    await log("Listando portas em escuta...")

    listening = []
    for conn in psutil.net_connections(kind="inet"):
        if conn.status == "LISTEN":
            entry = {
                "port": conn.laddr.port,
                "address": conn.laddr.ip,
                "protocol": "TCP" if conn.type == 1 else "UDP",
                "pid": conn.pid,
                "process_name": None,
            }
            if conn.pid:
                try:
                    proc = psutil.Process(conn.pid)
                    entry["process_name"] = proc.name()
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            listening.append(entry)

    await log(f"Portas em escuta: {len(listening)}")
    for p in listening[:10]:
        await log(f"  {p['protocol']} {p['address']}:{p['port']} ({p['process_name'] or 'N/A'})")

    return {
        "total": len(listening),
        "ports": listening,
    }


@register_task(
    task_id="ports.check_conflicts",
    title="Verificar Conflitos de Porta",
    description="Verifica se portas comuns de desenvolvimento estão em uso.",
    category="ports",
    danger_level="safe",
)
async def ports_check_conflicts(log):
    """Check for conflicts on common development ports."""
    await log("Verificando conflitos de portas...")

    conflicts = []
    used_ports = {}
    for conn in psutil.net_connections(kind="inet"):
        if conn.status == "LISTEN":
            used_ports[conn.laddr.port] = conn.pid

    for port in COMMON_PORTS:
        if port in used_ports:
            pid = used_ports[port]
            proc_name = "N/A"
            if pid:
                try:
                    proc_name = psutil.Process(pid).name()
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            conflicts.append({
                "port": port,
                "pid": pid,
                "process_name": proc_name,
            })
            await log(f"  Porta {port} em uso por {proc_name} (PID: {pid})")
        else:
            await log(f"  Porta {port}: livre")

    return {
        "checked_ports": COMMON_PORTS,
        "conflicts": conflicts,
        "total_conflicts": len(conflicts),
    }
