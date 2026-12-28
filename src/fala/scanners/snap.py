"""Read installed Snap packages without changing the system."""

import shutil
import subprocess
from pathlib import Path

from .base import ScannedItem, Scanner


class SnapScanner(Scanner):
    """Collect active Snap revisions and their local sizes."""

    name = "snap"

    def available(self) -> bool:
        """Return whether the Snap command is installed."""
        return shutil.which("snap") is not None

    def scan(self) -> list[ScannedItem]:
        """Return active Snap packages."""
        try:
            result = subprocess.run(
                ["snap", "list"],
                capture_output=True,
                text=True,
                check=False,
                timeout=30,
            )
        except (OSError, subprocess.TimeoutExpired):
            return []
        items: list[ScannedItem] = []
        for line in result.stdout.splitlines()[1:]:
            fields = line.split()
            if len(fields) < 3:
                continue
            name, version, revision = fields[:3]
            snap_path = Path("/var/lib/snapd/snaps") / f"{name}_{revision}.snap"
            try:
                size = snap_path.stat().st_size
            except OSError:
                size = None
            items.append(
                ScannedItem(
                    name=name,
                    path=str(snap_path),
                    size=size,
                    date=None,
                    source="snap",
                    category="application",
                    version=version,
                    origin="Snap installé",
                )
            )
        return items
