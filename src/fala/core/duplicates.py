"""Find files with identical content, without changing anything.
Trouve les fichiers au contenu identique, sans rien modifier.
"""

import hashlib
import os
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from fala.scanners.home import RECONSTRUCTIBLE

MEGABYTE = 1024 * 1024
START_LENGTH = 64 * 1024


@dataclass(frozen=True)
class DuplicateGroup:
    """Files that hold exactly the same bytes.
    Fichiers qui contiennent exactement les mêmes octets.
    """

    size: int
    paths: list[str]

    @property
    def wasted(self) -> int:
        """Space taken by the copies, one file being kept.
        Place prise par les copies, en gardant un fichier.
        """
        return self.size * (len(self.paths) - 1)


def find_duplicates(root: Path, min_size: int = MEGABYTE) -> list[DuplicateGroup]:
    """Group identical files below a folder, biggest waste first.
    Regroupe les fichiers identiques d'un dossier, le plus gros gaspillage d'abord.

    Only files of the same size are opened, and most differ from the first bytes.
    Seuls les fichiers de même taille sont ouverts, et souvent leur début suffit.
    """
    groups = [
        DuplicateGroup(size, sorted(_readable(path) for path in same_content))
        for size, same_size in _files_by_size(root, max(min_size, 1)).items()
        for same_start in _split(same_size, _start_digest)
        for same_content in _split(same_start, _full_digest)
    ]
    return sorted(groups, key=lambda group: group.wasted, reverse=True)


def _files_by_size(root: Path, min_size: int) -> dict[int, list[str]]:
    """List files by size, leaving out trash and folders that can be rebuilt.
    Liste les fichiers par taille, sans la corbeille ni les dossiers reconstructibles.
    """
    trash = str(root / ".local" / "share" / "Trash")
    by_size: dict[int, list[str]] = defaultdict(list)
    linked: set[tuple[int, int]] = set()
    stack = [str(root)]
    while stack:
        try:
            entries = list(os.scandir(stack.pop()))
        except OSError:
            continue
        for entry in entries:
            try:
                if entry.is_dir(follow_symlinks=False):
                    if entry.name not in RECONSTRUCTIBLE and entry.path != trash:
                        stack.append(entry.path)
                    continue
                if not entry.is_file(follow_symlinks=False):
                    continue
                info = entry.stat(follow_symlinks=False)
            except OSError:
                continue
            if info.st_size < min_size:
                continue
            # Hard links are several names for the same bytes: no space to win.
            # Des liens physiques sont plusieurs noms des mêmes octets : rien à gagner.
            if info.st_nlink > 1:
                identity = (info.st_dev, info.st_ino)
                if identity in linked:
                    continue
                linked.add(identity)
            by_size[info.st_size].append(entry.path)
    return by_size


def _split(paths: list[str], digest: Callable[[str], bytes]) -> list[list[str]]:
    """Split files by digest and drop those left alone or unreadable.
    Sépare les fichiers par empreinte, sans ceux qui sont seuls ou illisibles.
    """
    if len(paths) < 2:
        return []
    by_digest: dict[bytes, list[str]] = defaultdict(list)
    for path in paths:
        try:
            by_digest[digest(path)].append(path)
        except OSError:
            continue
    return [group for group in by_digest.values() if len(group) > 1]


def _start_digest(path: str) -> bytes:
    """Digest of the first bytes, to avoid reading most files in full.
    Empreinte du début, pour éviter de lire la plupart des fichiers en entier.
    """
    with open(path, "rb") as file:
        return hashlib.sha256(file.read(START_LENGTH)).digest()


def _full_digest(path: str) -> bytes:
    """Digest of the whole content.
    Empreinte de tout le contenu.
    """
    with open(path, "rb") as file:
        return hashlib.file_digest(file, "sha256").digest()


def _readable(path: str) -> str:
    """Make any file name printable, even one that is not valid UTF-8.
    Rend tout nom de fichier affichable, même s'il n'est pas en UTF-8 valide.
    """
    return os.fsencode(path).decode("utf-8", errors="replace")
