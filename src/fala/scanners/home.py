"""Inspect the user's home directory in read-only mode.
Inspecte le dossier personnel de l'utilisateur, en lecture seule.
"""

import heapq
import os
from collections import Counter
from pathlib import Path

from .base import ScannedItem, Scanner, new_bytes

RECONSTRUCTIBLE = {"node_modules", ".venv", "venv"}
MAX_LARGE_FILES = 100


class HomeScanner(Scanner):
    """Collect large home entries and reconstructible directories.
    Relève les gros éléments personnels et les dossiers reconstructibles.
    """

    name = "home"

    def available(self) -> bool:
        """Return whether the current home directory can be read.
        Dit si le dossier personnel peut être lu.
        """
        return Path.home().is_dir()

    def scan(self) -> list[ScannedItem]:
        """Return top-level directories, large files and build directories.
        Renvoie les dossiers principaux, les gros fichiers et les reconstructibles.

        The home is read only once: each file is added to every folder that needs it.
        Le dossier n'est lu qu'une fois : chaque fichier compte pour ses dossiers.
        """
        home = str(Path.home())
        sizes: Counter[str] = Counter()
        file_counts: Counter[str] = Counter()
        top: list[str] = []
        special: list[str] = []
        large: list[tuple[int, str]] = []
        linked: set[tuple[int, int]] = set()
        # Each folder travels with the listed folders that contain it.
        # Chaque dossier voyage avec les dossiers listés qui le contiennent.
        stack: list[tuple[str, tuple[str, ...]]] = [(home, ())]
        while stack:
            directory, containers = stack.pop()
            try:
                entries = list(os.scandir(directory))
            except OSError:
                continue
            size = 0
            files = 0
            for entry in entries:
                try:
                    if entry.is_dir(follow_symlinks=False):
                        inside = containers
                        if directory == home:
                            top.append(entry.path)
                            inside = (entry.path,)
                        if entry.name in RECONSTRUCTIBLE:
                            special.append(entry.path)
                            inside = (*inside, entry.path)
                        stack.append((entry.path, inside))
                    elif entry.is_file(follow_symlinks=False):
                        file_size = new_bytes(entry, linked)
                        size += file_size
                        files += 1
                        _keep_largest(large, file_size, entry.path)
                except OSError:
                    continue
            for container in set(containers):
                sizes[container] += size
                file_counts[container] += files
        return (
            [
                _item(path, sizes[path], "personal", f"{file_counts[path]} fichiers")
                for path in top
                if sizes[path]
            ]
            + [
                _item(path, sizes[path], "reconstructible", Path(path).name)
                for path in special
            ]
            + [
                _item(path, size, "large-file", "Gros fichier personnel")
                for size, path in sorted(large, reverse=True)
            ]
        )


def _keep_largest(large: list[tuple[int, str]], size: int, path: str) -> None:
    """Keep this file only if it is among the largest seen so far.
    Garde ce fichier seulement s'il est parmi les plus gros déjà vus.
    """
    if len(large) < MAX_LARGE_FILES:
        heapq.heappush(large, (size, path))
    elif size > large[0][0]:
        heapq.heapreplace(large, (size, path))


def _item(path: str, size: int, category: str, origin: str) -> ScannedItem:
    """Build one home item; main folders are shown as ``~/name``.
    Construit un élément ; les dossiers principaux s'affichent ``~/nom``.
    """
    name = Path(path).name
    return ScannedItem(
        name=f"~/{name}" if category == "personal" else name,
        path=path,
        size=size,
        date=None,
        source="home",
        category=category,
        origin=origin,
    )
