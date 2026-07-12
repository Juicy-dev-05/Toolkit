"""Safe command execution for the Toolkit."""

import asyncio
from typing import Callable, List, Optional


async def run_command(
    command: List[str],
    timeout: Optional[int] = 30,
    log_callback: Optional[Callable] = None,
) -> dict:
    """Execute a command safely without shell=True.

    Args:
        command: Command and arguments as a list.
        timeout: Maximum seconds to wait. None for no timeout.
        log_callback: Optional async function to receive log lines.

    Returns:
        dict with command, exit_code, stdout, stderr, ok.
    """
    if log_callback:
        await log_callback(f"Executando: {' '.join(command)}")

    try:
        proc = await asyncio.create_subprocess_exec(
            *command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        try:
            stdout_bytes, stderr_bytes = await asyncio.wait_for(
                proc.communicate(), timeout=timeout
            )
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()
            result = {
                "command": command,
                "exit_code": -1,
                "stdout": [],
                "stderr": [f"Comando excedeu timeout de {timeout}s"],
                "ok": False,
            }
            if log_callback:
                await log_callback(f"Timeout: {' '.join(command)}")
            return result

        stdout_lines = stdout_bytes.decode("utf-8", errors="replace").strip().splitlines()
        stderr_lines = stderr_bytes.decode("utf-8", errors="replace").strip().splitlines()

        exit_code = proc.returncode or 0
        ok = exit_code == 0

        if log_callback:
            await log_callback(f"Comando finalizado com exit_code={exit_code}")

        return {
            "command": command,
            "exit_code": exit_code,
            "stdout": stdout_lines,
            "stderr": stderr_lines,
            "ok": ok,
        }

    except FileNotFoundError:
        result = {
            "command": command,
            "exit_code": -1,
            "stdout": [],
            "stderr": [f"Comando não encontrado: {command[0]}"],
            "ok": False,
        }
        if log_callback:
            await log_callback(f"Comando não encontrado: {command[0]}")
        return result

    except Exception as e:
        result = {
            "command": command,
            "exit_code": -1,
            "stdout": [],
            "stderr": [str(e)],
            "ok": False,
        }
        if log_callback:
            await log_callback(f"Erro ao executar comando: {e}")
        return result
