"""Linux storage monitoring module."""

import psutil

from server.modules.linux.registry import register_task


@register_task(
    task_id="storage.disk_usage",
    title="Uso de Disco",
    description="Retorna detalhes do uso de disco na partição raiz.",
    category="storage",
    danger_level="safe",
)
async def storage_disk_usage(log):
    """Get disk usage for the root partition."""
    await log("Verificando uso de disco...")

    disk = psutil.disk_usage("/")

    result = {
        "mountpoint": "/",
        "disk_percent": round(disk.percent, 1),
        "disk_total_gb": round(disk.total / (1024 ** 3), 2),
        "disk_used_gb": round(disk.used / (1024 ** 3), 2),
        "disk_free_gb": round(disk.free / (1024 ** 3), 2),
        "alerts": [],
    }

    await log(f"Disco /: {disk.percent}% usado")
    await log(f"Total: {result['disk_total_gb']}GB")
    await log(f"Usado: {result['disk_used_gb']}GB")
    await log(f"Livre: {result['disk_free_gb']}GB")

    if disk.percent > 85:
        alert = f"ALERTA: Disco acima de 85%! ({disk.percent}%)"
        result["alerts"].append(alert)
        await log(alert)

    return result
