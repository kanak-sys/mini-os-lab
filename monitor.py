import os
from dataclasses import dataclass

import psutil


@dataclass
class SystemSnapshot:
    cpu_percent: float     # how busy the CPU is, 0-100
    memory_total: int      # bytes
    memory_used: int       # bytes
    memory_percent: float  # 0-100
    disk_total: int        # bytes
    disk_used: int         # bytes
    disk_percent: float    # 0-100


@dataclass
class ProcessInfo:
    pid: int               # process ID
    name: str
    status: str            # running, sleeping, ...
    memory_mb: float       # resident memory (RSS) in megabytes


def get_snapshot(interval=1.0):
    """Read CPU, RAM and disk usage. CPU needs `interval` seconds to measure."""
    cpu = psutil.cpu_percent(interval=interval)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(os.path.abspath(os.sep))   # "/" on Mac, "C:\" on Windows

    return SystemSnapshot(
        cpu_percent=cpu,
        memory_total=mem.total,
        memory_used=mem.total - mem.available,
        memory_percent=mem.percent,
        disk_total=disk.total,
        disk_used=disk.used,
        disk_percent=disk.percent,
    )


def list_processes(limit=10):
    """Return running processes, biggest memory users first. limit=None returns all."""
    found = []
    for p in psutil.process_iter(["pid", "name", "status", "memory_info"]):
        try:
            info = p.info
            mem = info["memory_info"]
            if mem is None:                  # OS refused access to this process
                continue
            found.append(ProcessInfo(
                pid=info["pid"],
                name=info["name"] or "?",
                status=info["status"] or "?",
                memory_mb=mem.rss / (1024 * 1024),
            ))
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue                         # process ended or is protected

    found.sort(key=lambda p: p.memory_mb, reverse=True)
    return found if limit is None else found[:limit]