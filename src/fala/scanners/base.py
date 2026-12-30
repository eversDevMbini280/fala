"""Common model for every scan source.
Modèle commun à toutes les sources de scan.
"""

import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# Source of the item that stands for the space no scanner explained.
# Source de l'élément qui représente la place qu'aucun scanner n'explique.
UNIDENTIFIED = "unidentified"


def readable(text: str) -> str:
    """Replace what UTF-8 cannot write, so any name can be shown and stored.
    Remplace ce que l'UTF-8 ne sait pas écrire, pour afficher et enregistrer tout nom.

    Old files may have names in another encoding; each bad byte becomes ``?``.
    De vieux fichiers ont un autre encodage ; chaque octet fautif devient ``?``.
    """
    return text.encode("utf-8", errors="replace").decode("utf-8")


@dataclass
class ScannedItem:
    """One element found on the machine.
    Un élément trouvé sur la machine.
    """

    name: str
    path: str
    size: int | None
    date: datetime | None
    source: str  # "apt", "snap", "files"...
    category: str  # "application", "systeme", "perso"...
    version: str | None = None
    origin: str | None = None
    installed_at: datetime | None = None
    details: str | None = None

    def __post_init__(self) -> None:
        """Clean the texts that come from the disk, before any use.
        Nettoie les textes venus du disque, avant tout usage.
        """
        self.name = readable(self.name)
        self.path = readable(self.path)
        if self.version is not None:
            self.version = readable(self.version)


class Scanner:
    """Base class each source inherits from.
    Classe de base dont hérite chaque source.
    """

    name = "base"

    def available(self) -> bool:
        """Say whether this source exists on the machine.
        Dit si cette source existe sur la machine.
        """
        return True

    def scan(self) -> list[ScannedItem]:
        """Return everything this source found.
        Renvoie tout ce que cette source a trouvé.
        """
        raise NotImplementedError


def file_status(entry: os.DirEntry[str]) -> os.stat_result:
    """Read a file's size and how many names it has, without following links.
    Lit la taille d'un fichier et son nombre de noms, sans suivre les liens.
    """
    status = entry.stat(follow_symlinks=False)
    if status.st_nlink == 0:
        # On Windows, os.scandir leaves this out: ask for the full details.
        # Sous Windows, os.scandir ne le dit pas : on demande le détail complet.
        status = os.stat(entry.path, follow_symlinks=False)
    return status


def new_bytes(entry: os.DirEntry[str], linked: set[tuple[int, int]]) -> int:
    """Give a file's size, or 0 when another name of it was already counted.
    Donne la taille d'un fichier, ou 0 si un autre de ses noms est déjà compté.

    uv and pnpm link the same file into many projects: the disk holds it once.
    uv et pnpm lient un même fichier dans plusieurs projets : il existe une fois.
    """
    info = file_status(entry)
    if info.st_nlink > 1:
        identity = (info.st_dev, info.st_ino)
        if identity in linked:
            return 0
        linked.add(identity)
    return info.st_size


def directory_size(path: Path) -> int:
    """Sum the regular files below a folder, without following links.
    Additionne les fichiers d'un dossier, sans suivre les liens.
    """
    total = 0
    linked: set[tuple[int, int]] = set()
    stack = [str(path)]
    while stack:
        try:
            entries = list(os.scandir(stack.pop()))
        except OSError:
            continue
        for entry in entries:
            try:
                if entry.is_dir(follow_symlinks=False):
                    stack.append(entry.path)
                elif entry.is_file(follow_symlinks=False):
                    total += new_bytes(entry, linked)
            except OSError:
                continue
    return total
