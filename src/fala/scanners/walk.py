"""Read the home folder once, sharing the work between processor cores.
Lit le dossier personnel une seule fois, en partageant le travail entre les cœurs.
"""

import heapq
import os
import signal
import sys
from collections import Counter
from collections.abc import Iterable
from concurrent.futures import (
    FIRST_COMPLETED,
    BrokenExecutor,
    Future,
    ProcessPoolExecutor,
    wait,
)
from dataclasses import dataclass, field
from multiprocessing import get_context
from typing import NamedTuple

from .base import file_status

RECONSTRUCTIBLE = {"node_modules", ".venv", "venv"}
MAX_LARGE_FILES = 100

# Files and folders read before giving the rest back, so no core waits long.
# Fichiers et dossiers lus avant de rendre le reste, pour qu'aucun cœur n'attende.
FIRST_PART = 10_000
NEXT_PARTS = 25_000
# Above this, the disk is the limit and each process only costs memory.
# Au-delà, le disque est la limite et chaque processus ne coûte que de la mémoire.
MAX_PROCESSES = 8

# Place of a part in the reading order: (2, 0) comes after (2,) and before (3,).
# Place d'une partie dans l'ordre de lecture : (2, 0) suit (2,) et précède (3,).
Rank = tuple[int, ...]


class Folder(NamedTuple):
    """A folder to read, and the listed folders that contain it.
    Un dossier à lire, et les dossiers listés qui le contiennent.
    """

    path: str
    containers: tuple[str, ...] = ()
    watched: tuple[str, ...] = ()


class LinkedFile(NamedTuple):
    """A file with several names, counted once all parts are known.
    Un fichier à plusieurs noms, compté quand toutes les parties sont connues.
    """

    identity: tuple[int, int]
    size: int
    path: str
    folder: Folder


@dataclass
class Part:
    """What was found in one part of the home folder.
    Ce qui a été trouvé dans une partie du dossier personnel.
    """

    sizes: Counter[str] = field(default_factory=Counter)
    file_counts: Counter[str] = field(default_factory=Counter)
    # Folders another scanner asked for, each measured on its own.
    # Dossiers demandés par un autre scanner, chacun mesuré à part.
    watched: Counter[str] = field(default_factory=Counter)
    top: list[str] = field(default_factory=list)
    reconstructible: list[str] = field(default_factory=list)
    large: list[tuple[int, str]] = field(default_factory=list)
    linked: list[LinkedFile] = field(default_factory=list)
    left: list[Folder] = field(default_factory=list)


def walk_home(home: str, watched: Iterable[str] = ()) -> Part:
    """Measure everything below the home folder in a single reading.
    Mesure tout le dossier personnel en une seule lecture.

    A small home never starts another process: that would cost more than it saves.
    Un petit dossier ne lance aucun processus : cela coûterait plus que le gain.
    """
    wanted = frozenset(watched)
    first = read_part(home, wanted, [Folder(home)], FIRST_PART)
    if not first.left:
        return merge([first])
    try:
        return merge(_share(home, wanted, first))
    except (BrokenExecutor, OSError, NotImplementedError):
        # Some machines refuse new processes: slower, but the scan still ends.
        # Certaines machines refusent les processus : plus lent, mais le scan finit.
        return merge([first, read_part(home, wanted, first.left, sys.maxsize)])


def read_part(
    home: str, wanted: frozenset[str], folders: list[Folder], limit: int
) -> Part:
    """Read folders until the limit, and give back those left.
    Lit des dossiers jusqu'à la limite, et rend ceux qui restent.
    """
    part = Part(left=list(folders))
    seen = 0
    while part.left and seen < limit:
        folder = part.left.pop()
        try:
            entries = list(os.scandir(folder.path))
        except OSError:
            continue
        seen += len(entries)
        _read_entries(part, folder, entries, home, wanted)
    return part


def _read_entries(
    part: Part,
    folder: Folder,
    entries: list[os.DirEntry[str]],
    home: str,
    wanted: frozenset[str],
) -> None:
    """Add the files of one folder, and queue the folders it holds.
    Ajoute les fichiers d'un dossier, et met en attente les dossiers qu'il contient.
    """
    size = files = 0
    for entry in entries:
        try:
            if entry.is_dir(follow_symlinks=False):
                part.left.append(_enter(part, folder, entry, home, wanted))
                continue
            if not entry.is_file(follow_symlinks=False):
                continue
            status = file_status(entry)
        except OSError:
            continue
        files += 1
        if status.st_nlink > 1:
            identity = (status.st_dev, status.st_ino)
            part.linked.append(LinkedFile(identity, status.st_size, entry.path, folder))
        else:
            size += status.st_size
            keep_largest(part.large, status.st_size, entry.path)
    for container in set(folder.containers):
        part.sizes[container] += size
        part.file_counts[container] += files
    for path in folder.watched:
        part.watched[path] += size


def _enter(
    part: Part,
    parent: Folder,
    entry: os.DirEntry[str],
    home: str,
    wanted: frozenset[str],
) -> Folder:
    """Say which listed folders the files of this one belong to.
    Dit à quels dossiers listés appartiennent les fichiers de celui-ci.
    """
    containers = parent.containers
    watched = parent.watched
    if parent.path == home:
        part.top.append(entry.path)
        containers = (entry.path,)
    if entry.name in RECONSTRUCTIBLE:
        part.reconstructible.append(entry.path)
        containers = (*containers, entry.path)
    if entry.path in wanted:
        part.watched[entry.path] = 0  # même vide, il est mesuré
        watched = (*watched, entry.path)
    return Folder(entry.path, containers, watched)


def _share(home: str, wanted: frozenset[str], first: Part) -> list[Part]:
    """Read what is left on every core, and return the parts in reading order.
    Lit le reste sur tous les cœurs, et renvoie les parties dans l'ordre de lecture.
    """
    done: dict[Rank, Part] = {(): first}
    running: dict[Future[Part], Rank] = {}
    # "spawn": the web server has threads, and copying them can block forever.
    # « spawn » : le serveur web a des threads, et les copier peut tout bloquer.
    pool = ProcessPoolExecutor(
        min(os.cpu_count() or 1, MAX_PROCESSES),
        mp_context=get_context("spawn"),
        initializer=_leave_interrupt_to_the_parent,
    )

    def give(rank: Rank, folders: list[Folder]) -> None:
        # The last folder is read first, exactly as one process would do.
        # Le dernier dossier est lu en premier, comme le ferait un seul processus.
        share = max(1, len(folders) // MAX_PROCESSES)
        for index, end in enumerate(range(len(folders), 0, -share)):
            batch = folders[max(0, end - share) : end]
            job = pool.submit(read_part, home, wanted, batch, NEXT_PARTS)
            running[job] = (*rank, index)

    try:
        give((), first.left)
        while running:
            for job in wait(running, return_when=FIRST_COMPLETED).done:
                rank = running.pop(job)
                done[rank] = job.result()
                give(rank, done[rank].left)
    finally:
        pool.shutdown(cancel_futures=True)
    return [done[rank] for rank in sorted(done)]


def _leave_interrupt_to_the_parent() -> None:
    """On Ctrl+C, only the main process answers: no wall of error text.
    Avec Ctrl+C, seul le processus principal répond : pas de mur d'erreurs.
    """
    signal.signal(signal.SIGINT, signal.SIG_IGN)


def merge(parts: list[Part]) -> Part:
    """Add the parts; a file with several names goes to the first folder read.
    Additionne les parties ; un fichier à plusieurs noms va au premier dossier lu.
    """
    total = Part()
    counted: set[tuple[int, int]] = set()
    counted_in: set[tuple[str, tuple[int, int]]] = set()
    for part in parts:
        total.sizes.update(part.sizes)
        total.file_counts.update(part.file_counts)
        total.watched.update(part.watched)
        total.top += part.top
        total.reconstructible += part.reconstructible
        for size, path in part.large:
            keep_largest(total.large, size, path)
        for file in part.linked:
            _count_linked(total, file, counted, counted_in)
    return total


def _count_linked(
    total: Part,
    file: LinkedFile,
    counted: set[tuple[int, int]],
    counted_in: set[tuple[str, tuple[int, int]]],
) -> None:
    """Count a file with several names once at home, and once per watched folder.
    Compte un fichier à plusieurs noms une fois, et une fois par dossier surveillé.
    """
    if file.identity not in counted:
        counted.add(file.identity)
        keep_largest(total.large, file.size, file.path)
        for container in set(file.folder.containers):
            total.sizes[container] += file.size
    for path in file.folder.watched:
        if (path, file.identity) not in counted_in:
            counted_in.add((path, file.identity))
            total.watched[path] += file.size


def keep_largest(large: list[tuple[int, str]], size: int, path: str) -> None:
    """Keep this file only if it is among the largest seen so far.
    Garde ce fichier seulement s'il est parmi les plus gros déjà vus.

    Equal sizes are settled by name, so the reading order changes nothing.
    À taille égale, le nom décide : l'ordre de lecture ne change donc rien.
    """
    if len(large) < MAX_LARGE_FILES:
        heapq.heappush(large, (size, path))
    elif (size, path) > large[0]:
        heapq.heapreplace(large, (size, path))
