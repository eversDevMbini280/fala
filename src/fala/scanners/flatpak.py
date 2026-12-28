"""Read installed Flatpak applications without changing the system."""

import shutil
import subprocess

from .base import ScannedItem, Scanner


class FlatpakScanner(Scanner):
    """Collect Flatpak applications and runtimes."""

    name = "flatpak"

    def available(self) -> bool:
        """Return whether the Flatpak command is installed."""
        return shutil.which("flatpak") is not None

    def scan(self) -> list[ScannedItem]:
        """Return installed Flatpak references."""
        try:
            result = subprocess.run(
                ["flatpak", "list", "--columns=application,name,version,size"],
                capture_output=True,
                text=True,
                check=False,
                timeout=30,
            )
        except (OSError, subprocess.TimeoutExpired):
            return []
        items: list[ScannedItem] = []
        for line in result.stdout.splitlines():
            fields = line.split("\t")
            if len(fields) < 4 or not fields[0]:
                continue
            app_id, name, version, raw_size = fields[:4]
            items.append(
                ScannedItem(
                    name=name or app_id,
                    path=app_id,
                    size=_parse_size(raw_size),
                    date=None,
                    source="flatpak",
                    category="application" if "." in app_id else "system",
                    version=version,
                    origin="Flatpak installé",
                )
            )
        return items


def _parse_size(value: str) -> int | None:
    """Convert a Flatpak size such as ``1.2 GB`` to bytes."""
    parts = value.strip().split()
    if len(parts) != 2:
        return None
    try:
        number = float(parts[0].replace(",", "."))
    except ValueError:
        return None
    multiplier = {"B": 1, "kB": 1000, "MB": 1000**2, "GB": 1000**3}
    return int(number * multiplier[parts[1]]) if parts[1] in multiplier else None
