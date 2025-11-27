# Resource Monitoring Tool

import psutil
import subprocess
import json
import time
from rich.console import Console
from rich.table import Table
from rich.live import Live

console = Console()

def get_ai_terminal_processes():
    """
    Find processes related to AI-Terminal.
    """
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info', 'cmdline']):
        try:
            cmdline = proc.info['cmdline'] or []
            if 'ai-terminal' in ' '.join(cmdline) or 'ollama' in proc.info['name'] or 'podman' in proc.info['name']:
                processes.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return processes

def get_podman_stats():
    """
    Get Podman container stats.
    """
    try:
        result = subprocess.run(['podman', 'stats', '--no-stream', '--format', 'json'], capture_output=True, text=True)
        if result.returncode == 0:
            return json.loads(result.stdout)
    except Exception:
        pass
    return []

def display_monitor():
    """
    Display real-time resource monitor.
    """
    table = Table(title="AI-Terminal Resource Monitor")
    table.add_column("Component", style="cyan")
    table.add_column("CPU %", justify="right")
    table.add_column("Memory MB", justify="right")
    table.add_column("Status", style="green")

    with Live(table, refresh_per_second=2) as live:
        while True:
            table.rows.clear()

            # AI-Terminal processes
            processes = get_ai_terminal_processes()
            for proc in processes:
                cpu = proc.get('cpu_percent', 0)
                mem = proc['memory_info'].rss / 1024 / 1024 if proc.get('memory_info') else 0
                name = proc['name']
                table.add_row(f"Process: {name}", f"{cpu:.1f}", f"{mem:.1f}", "Running")

            # Podman containers
            containers = get_podman_stats()
            for cont in containers:
                cpu = cont.get('cpu_percent', 0)
                mem = cont.get('mem_usage', '0B')
                # Parse memory
                if 'MB' in mem:
                    mem_mb = float(mem.split()[0])
                else:
                    mem_mb = 0
                name = cont.get('name', 'unknown')
                table.add_row(f"Container: {name}", f"{cpu:.1f}", f"{mem_mb:.1f}", "Running")

            # System overview
            cpu_total = psutil.cpu_percent()
            mem_total = psutil.virtual_memory().percent
            table.add_row("System Total", f"{cpu_total:.1f}", f"{mem_total:.1f}", "Active")

            time.sleep(2)

if __name__ == "__main__":
    display_monitor()

def get_system_stats():
    """
    Get basic system statistics.
    """
    return {
        "cpu_percent": psutil.cpu_percent(),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage('/').percent
    }