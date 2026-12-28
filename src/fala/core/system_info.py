"""Collect local system facts for the audit header."""

import shutil
from datetime import datetime
from pathlib import Path


def collect_system_info() -> dict[str, object]:
    """Return operating system, disk, install estimate and current time."""
    disk = shutil.disk_usage(Path("/"))
    system = _distribution_name()
    installer_dates = [
        path.stat().st_mtime
        for path in Path("/var/log/installer").glob("*")
        if path.exists()
    ]
    installed = datetime.fromtimestamp(min(installer_dates)) if installer_dates else None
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
