"""Linux performance monitoring module."""

import psutil

from server.modules.linux.registry import register_task


@register_task(
    task_id="performance.top_processes",
    title="Top Processos",
    description="Retorna os processos que mais consomem CPU e memória.",
    category="performance",
    danger_level="safe",
)
async def performance_top_processes(log):
    """Get top processes by CPU and memory usage."""
    await log("Coletando processos...")

    processes = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            info = proc.info
            processes.append({
                "pid": info["pid"],
                "name": info["name"],
                "cpu_percent": round(info["cpu_percent"] or 0, 1),
                "memory_percent": round(info["memory_percent"] or 0, 1),
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    # Sort by CPU
    by_cpu = sorted(processes, key=lambda x: x["cpu_percent"], reverse=True)[:10]

    # Sort by memory
    by_memory = sorted(processes, key=lambda x: x["memory_percent"], reverse=True)[:10]

    # Alerts
    alerts = []
    cpu_total = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    if cpu_total > 80:
        alerts.append(f"CPU total acima de 80%: {cpu_total}%")
        await log(f"ALERTA: CPU total em {cpu_total}%")
    if mem.percent > 80:
        alerts.append(f"RAM acima de 80%: {mem.percent}%")
        await log(f"ALERTA: RAM em {mem.percent}%")
    if disk.percent > 85:
        alerts.append(f"Disco acima de 85%: {disk.percent}%")
        await log(f"ALERTA: Disco em {disk.percent}%")

    await log(f"Total de processos: {len(processes)}")
    await log(f"Top CPU: {by_cpu[0]['name']} ({by_cpu[0]['cpu_percent']}%)" if by_cpu else "Nenhum processo")

    return {
        "total_processes": len(processes),
        "top_by_cpu": by_cpu,
        "top_by_memory": by_memory,
        "system_cpu_percent": cpu_total,
        "system_memory_percent": round(mem.percent, 1),
        "system_disk_percent": round(disk.percent, 1),
        "alerts": alerts,
    }
