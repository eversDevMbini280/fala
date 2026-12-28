"""Read installed Flatpak applications without changing the system."""

import re
import shutil
import subprocess
from pathlib import Path

from .base import ScannedItem, Scanner

COLUMNS = "application,name,version,size,arch,branch,installation"

# Flatpak translates its units with the system language.
# Flatpak traduit ses unités selon la langue du système.
UNITS = {
    **dict.fromkeys(("b", "byte", "bytes", "octet", "octets"), 1),
    **dict.fromkeys(("kb", "ko"), 1000),
    **dict.fromkeys(("mb", "mo"), 1000**2),
    **dict.fromkeys(("gb", "go"), 1000**3),
    **dict.fromkeys(("tb", "to"), 1000**4),
}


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
                ["flatpak", "list", f"--columns={COLUMNS}"],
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
                    path=_location(app_id, *fields[4:7]) if len(fields) > 6 else app_id,
                    size=_parse_size(raw_size),
                    date=None,
                    source="flatpak",
                    category="application" if "." in app_id else "system",
                    version=version,
                    origin="Flatpak installé",
                )
            )
        return items


def _location(app_id: str, arch: str, branch: str, installation: str) -> str:
    """Give the folder of a Flatpak, so its bytes are not counted twice.
    Donne le dossier d'un Flatpak, pour ne pas compter ses octets deux fois.
    """
    root = Path("/var/lib/flatpak")
    if installation == "user":
        root = Path.home() / ".local/share/flatpak"
    kinds = (root / kind / app_id / arch / branch for kind in ("app", "runtime"))
    return str(next((path for path in kinds if path.is_dir()), app_id))


def _parse_size(value: str) -> int | None:
    """Convert a Flatpak size such as ``1.2 GB`` or ``1,2 Go`` to bytes.
    Convertit une taille Flatpak comme ``1.2 GB`` ou ``1,2 Go`` en octets.
    """
    match = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*([A-Za-z]+)", value.strip())
    if match is None:
        return None
    number, unit = match.groups()
    multiplier = UNITS.get(unit.lower())
    if multiplier is None:
        return None
    return round(float(number.replace(",", ".")) * multiplier)
