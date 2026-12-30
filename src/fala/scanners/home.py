"""Inspect the user's home directory in read-only mode.
Inspecte le dossier personnel de l'utilisateur, en lecture seule.
"""

from collections.abc import Iterable
from pathlib import Path

from .base import ScannedItem, Scanner
from .walk import walk_home


class HomeScanner(Scanner):
    """Collect large home entries and reconstructible directories.
    Relève les gros éléments personnels et les dossiers reconstructibles.
    """

    name = "home"

    def __init__(self, watched: Iterable[str] = ()) -> None:
        """Remember the folders to measure on behalf of another scanner.
        Retient les dossiers à mesurer pour le compte d'un autre scanner.
        """
        self.watched = watched
        self.watched_sizes: dict[str, int] = {}

    def available(self) -> bool:
        """Return whether the current home directory can be read.
        Dit si le dossier personnel peut être lu.
        """
        return Path.home().is_dir()

    def scan(self) -> list[ScannedItem]:
        """Return top-level directories, large files and build directories.
        Renvoie les dossiers principaux, les gros fichiers et les reconstructibles.
        """
        found = walk_home(str(Path.home()), self.watched)
        self.watched_sizes = dict(found.watched)
        sizes = found.sizes
        folders = [
            _item(path, sizes[path], "personal", f"{found.file_counts[path]} fichiers")
            for path in found.top
            if sizes[path]
        ]
        reconstructible = [
            _item(path, sizes[path], "reconstructible", Path(path).name)
            for path in found.reconstructible
        ]
        large = [
            _item(path, size, "large-file", "Gros fichier personnel")
            for size, path in sorted(found.large, reverse=True)
        ]
        return folders + reconstructible + large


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
