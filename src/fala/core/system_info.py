"""Collect local system facts for the audit header."""

import shutil
from datetime import datetime
from pathlib import Path

import psutil


def collect_system_info() -> dict[str, object]:
    """Return operating system, disk, install estimate and current time."""
    disk = shutil.disk_usage(Path("/"))
    system = _distribution_name()
    installer_dates = [
        path.stat().st_mtime
        for path in Path("/var/log/installer").glob("*")
        if path.exists()
    ]
    installed = (
        datetime.fromtimestamp(min(installer_dates)) if installer_dates else None
    )
    return {
        "system": system,
        "generated_at": datetime.now(),
        "installed_at": installed,
        "disk_total": disk.total,
        "disk_used": disk.used,
        "disk_free": disk.free,
    }


def _distribution_name() -> str:
    """Read the friendly Linux distribution name when available."""
    try:
        for line in Path("/etc/os-release").read_text(encoding="utf-8").splitlines():
            if line.startswith("PRETTY_NAME="):
                return line.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    return "Linux"


def used_space(paths: list[Path]) -> int:
    """Sum the used space of the disks holding these folders, each disk once.
    Additionne la place utilisée des disques de ces dossiers, chacun une fois.

    /home is often on its own partition, and btrfs shows one disk several times.
    /home a souvent sa partition, et btrfs montre un même disque plusieurs fois.
    """
    disks = {
        Path(disk.mountpoint): disk.device for disk in psutil.disk_partitions(all=True)
    }
    used: dict[str, int] = {}
    for path in paths:
        mount = next(
            (folder for folder in (path, *path.parents) if folder in disks), Path("/")
        )
        used[disks.get(mount, "/")] = shutil.disk_usage(mount).used
    return sum(used.values())
