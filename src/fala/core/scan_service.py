"""Run every scanner available on this machine.
Lance tous les scanners disponibles sur cette machine.
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fala.scanners.apt import AptEvent, AptScanner
from fala.scanners.base import UNIDENTIFIED, ScannedItem, Scanner
from fala.scanners.developer import DeveloperScanner
from fala.scanners.docker import DockerScanner
from fala.scanners.flatpak import FlatpakScanner
from fala.scanners.home import HomeScanner
from fala.scanners.snap import SnapScanner
from fala.scanners.system import SystemScanner
from fala.scanners.trash import TrashScanner

from .report import size_by_source
from .system_info import used_space


def run_scan() -> list[ScannedItem]:
    """Collect the results of all available scanners.
    Rassemble les résultats de tous les scanners disponibles.

    Home takes the longest, so the others work, or wait for Docker, meanwhile.
    Home est le plus long : les autres travaillent, ou attendent Docker, en parallèle.
    """
    before = (AptScanner(), SnapScanner(), FlatpakScanner(), DockerScanner())
    after = (TrashScanner(), SystemScanner())
    with ThreadPoolExecutor() as pool:
        jobs = [pool.submit(_scan, scanner) for scanner in (*before, *after)]
        personal = _scan_home()
    found = [job.result() for job in jobs]
    groups = [*found[: len(before)], personal, *found[len(before) :]]
    items = [item for group in groups for item in group]
    return items + _unidentified(items)


def _scan(scanner: Scanner) -> list[ScannedItem]:
    """Run one scanner, if its source exists here.
    Lance un scanner, si sa source existe ici.
    """
    return scanner.scan() if scanner.available() else []


def _scan_home() -> list[ScannedItem]:
    """Read the home folder once, for the developer tools too.
    Lit le dossier personnel une fois, aussi pour les outils de développement.
    """
    developer = DeveloperScanner()
    home = HomeScanner(developer.folders())
    items = _scan(home)
    developer.known_sizes = home.watched_sizes
    return _scan(developer) + items


def _unidentified(items: list[ScannedItem]) -> list[ScannedItem]:
    """Admit what no scanner explained, so the total matches the disk.
    Avoue ce qu'aucun scanner n'explique, pour que le total colle au disque.
    """
    if sys.platform != "linux":
        return []
    folders = [Path("/"), Path.home(), Path("/opt"), Path("/usr/local"), Path("/var")]
    missing = used_space(folders) - sum(size_by_source(items).values())
    if missing <= 0:
        return []
    return [ScannedItem(UNIDENTIFIED, "", missing, None, UNIDENTIFIED, UNIDENTIFIED)]


def run_timeline() -> list[AptEvent]:
    """Collect the historical events from available scanners."""
    scanner = AptScanner()
    return scanner.events() if scanner.available() else []
