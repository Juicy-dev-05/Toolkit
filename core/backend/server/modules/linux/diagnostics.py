"""Linux diagnostics module."""

import platform
import socket

import psutil

from server.modules.linux.registry import register_task


def _get_distro():
    """Get distribution info."""
    try:
        import distro
        return distro.name(pretty=False) + " " + distro.version()
    except ImportError:
        try:
            with open("/etc/os-release") as f:
                for line in f:
                    if line.startswith("PRETTY_NAME="):
                        return line.split("=", 1)[1].strip().strip('"')
        except Exception:
            pass
        return "Desconhecida"


@register_task(
    task_id="diagnostic.general",
    title="Diagnóstico Geral",
    description="Retorna informações gerais do sistema: hostname, OS, kernel, CPU, RAM, disco e uptime.",
    category="diagnostic",
    danger_level="safe",
)
async def diagnostic_general(log):
    """Run a general system diagnostic."""
    await log("Coletando informações do sistema...")

    hostname = socket.gethostname()
    system = platform.system()
    kernel = platform.release()
    distro_info = _get_distro()
    cpu_percent = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    uptime = psutil.boot_time()

    import time
    uptime_seconds = int(time.time() - uptime)

    result = {
        "hostname": hostname,
        "system": system,
        "kernel": kernel,
        "distro": distro_info,
        "cpu_percent": cpu_percent,
        "memory_percent": round(mem.percent, 1),
        "memory_total_gb": round(mem.total / (1024 ** 3), 2),
        "memory_used_gb": round(mem.used / (1024 ** 3), 2),
        "disk_percent": round(disk.percent, 1),
        "disk_total_gb": round(disk.total / (1024 ** 3), 2),
        "disk_used_gb": round(disk.used / (1024 ** 3), 2),
        "uptime_seconds": uptime_seconds,
    }

    await log(f"Hostname: {hostname}")
    await log(f"Sistema: {system} {kernel}")
    await log(f"Distribuição: {distro_info}")
    await log(f"CPU: {cpu_percent}%")
    await log(f"RAM: {mem.percent}% ({result['memory_used_gb']}GB / {result['memory_total_gb']}GB)")
    await log(f"Disco: {disk.percent}% ({result['disk_used_gb']}GB / {result['disk_total_gb']}GB)")
    await log(f"Uptime: {uptime_seconds}s")

    return result


@register_task(
    task_id="diagnostic.cpu",
    title="Diagnóstico de CPU",
    description="Retorna informações detalhadas da CPU.",
    category="diagnostic",
    danger_level="safe",
)
async def diagnostic_cpu(log):
    """Run CPU diagnostic."""
    await log("Coletando informações da CPU...")

    cpu_percent = psutil.cpu_percent(interval=1)
    cpu_count = psutil.cpu_count()
    cpu_freq = psutil.cpu_freq()

    result = {
        "cpu_percent": cpu_percent,
        "cpu_count": cpu_count,
        "cpu_freq_current": round(cpu_freq.current, 0) if cpu_freq else None,
        "cpu_freq_max": round(cpu_freq.max, 0) if cpu_freq and cpu_freq.max else None,
    }

    await log(f"Uso da CPU: {cpu_percent}%")
    await log(f"Núcleos: {cpu_count}")
    if cpu_freq:
        await log(f"Frequência: {cpu_freq.current:.0f} MHz")

    if cpu_percent > 80:
        await log("ALERTA: Uso da CPU acima de 80%!")

    return result


@register_task(
    task_id="diagnostic.memory",
    title="Diagnóstico de Memória",
    description="Retorna informações detalhadas de memória RAM.",
    category="diagnostic",
    danger_level="safe",
)
async def diagnostic_memory(log):
    """Run memory diagnostic."""
    await log("Coletando informações de memória...")

    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()

    result = {
        "ram_percent": round(mem.percent, 1),
        "ram_total_gb": round(mem.total / (1024 ** 3), 2),
        "ram_used_gb": round(mem.used / (1024 ** 3), 2),
        "ram_available_gb": round(mem.available / (1024 ** 3), 2),
        "swap_percent": round(swap.percent, 1),
        "swap_total_gb": round(swap.total / (1024 ** 3), 2),
        "swap_used_gb": round(swap.used / (1024 ** 3), 2),
    }

    await log(f"RAM: {mem.percent}% ({result['ram_used_gb']}GB / {result['ram_total_gb']}GB)")
    await log(f"Swap: {swap.percent}% ({result['swap_used_gb']}GB / {result['swap_total_gb']}GB)")

    if mem.percent > 80:
        await log("ALERTA: Uso da RAM acima de 80%!")

    return result


@register_task(
    task_id="diagnostic.disk",
    title="Diagnóstico de Disco",
    description="Retorna informações de uso de disco.",
    category="diagnostic",
    danger_level="safe",
)
async def diagnostic_disk(log):
    """Run disk diagnostic."""
    await log("Coletando informações de disco...")

    disk = psutil.disk_usage("/")

    result = {
        "disk_percent": round(disk.percent, 1),
        "disk_total_gb": round(disk.total / (1024 ** 3), 2),
        "disk_used_gb": round(disk.used / (1024 ** 3), 2),
        "disk_free_gb": round(disk.free / (1024 ** 3), 2),
    }

    await log(f"Disco /: {disk.percent}% ({result['disk_used_gb']}GB / {result['disk_total_gb']}GB)")
    await log(f"Espaço livre: {result['disk_free_gb']}GB")

    if disk.percent > 85:
        await log("ALERTA: Uso do disco acima de 85%!")

    return result
