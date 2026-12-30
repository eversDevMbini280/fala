"""Inspect software and data stored outside the home folder, in read-only mode.
Inspecte les logiciels et données hors du dossier personnel, en lecture seule.
"""

import os
import subprocess
import sys
from pathlib import Path

from .base import ScannedItem, Scanner, directory_size

# Folders where software is installed by hand, one entry per child.
# Dossiers où l'on installe des logiciels à la main, une entrée par enfant.
MANUAL_ROOTS = (Path("/opt"), Path("/usr/local"))

SYSTEM_PATHS = {
    Path("/nix"): "manual",
    Path("/home/linuxbrew"): "manual",
    Path("/var/log"): "logs",
    Path("/var/cache"): "system-cache",
    Path("/swapfile"): "swap",
    Path("/swap.img"): "swap",
}
VAR_LIB = Path("/var/lib")

# Other scanners already give the size of these folders.
# D'autres scanners donnent déjà la taille de ces dossiers.
COUNTED_ELSEWHERE = {"docker", "containerd", "flatpak"}


class SystemScanner(Scanner):
    """Collect manual installations, logs, caches and service data.
    Relève les installations manuelles, journaux, caches et données de services.
    """

    name = "system"

    def available(self) -> bool:
        """These folders only make sense on Linux.
        Ces dossiers n'ont de sens que sous Linux.
        """
        return sys.platform == "linux"

    def scan(self) -> list[ScannedItem]:
        """Return the folders that hold something this user can read.
        Renvoie les dossiers dont cet utilisateur peut lire le contenu.
        """
        manual = [path for root in MANUAL_ROOTS for path in _children(root)]
        packaged = _paths_from_packages(manual)
        found = [(path, "manual") for path in manual if path not in packaged]
        found += list(SYSTEM_PATHS.items())
        found += [
            (path, "service-data")
            for path in _children(VAR_LIB)
            if path.name not in COUNTED_ELSEWHERE
        ]
        items = [_item(path, category) for path, category in found]
        return [item for item in items if item.size]


def _children(folder: Path) -> list[Path]:
    """List what a folder holds, or nothing when it cannot be read.
    Liste le contenu d'un dossier, ou rien s'il est illisible.
    """
    try:
        return sorted(folder.iterdir())
    except OSError:
        return []


def _paths_from_packages(paths: list[Path]) -> set[Path]:
    """Tell which paths belong to an apt package, already counted by apt.
    Dit quels chemins viennent d'un paquet apt, déjà compté par apt.
    """
    if not paths:
        return set()
    try:
        result = subprocess.run(
            ["dpkg-query", "-S", *map(str, paths)],
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return set()
    return {
        Path(line.rsplit(": ", 1)[1])
        for line in result.stdout.splitlines()
        if ": " in line
    }


def _item(path: Path, category: str) -> ScannedItem:
    """Measure one file or folder; a link counts for nothing.
    Mesure un fichier ou un dossier ; un lien ne compte pour rien.
    """
    size = 0
    if not path.is_symlink():
        try:
            size = directory_size(path) if path.is_dir() else os.lstat(path).st_size
        except OSError:
            size = 0
    return ScannedItem(
        name=str(path),
        path=str(path),
        size=size,
        date=None,
        source="system",
        category=category,
    )
