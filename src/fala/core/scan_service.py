"""Run every scanner available on this machine.
Lance tous les scanners disponibles sur cette machine.
"""

import sys
from pathlib import Path

from fala.scanners.apt import AptEvent, AptScanner
from fala.scanners.base import ScannedItem
from fala.scanners.developer import DeveloperScanner
from fala.scanners.docker import DockerScanner
from fala.scanners.flatpak import FlatpakScanner
from fala.scanners.home import HomeScanner
from fala.scanners.snap import SnapScanner
from fala.scanners.system import SystemScanner
from fala.scanners.trash import TrashScanner

from .report import size_by_source
from .system_info import used_space

UNIDENTIFIED = "unidentified"


def run_scan() -> list[ScannedItem]:
    """Collect the results of all available scanners.
    Rassemble les résultats de tous les scanners disponibles.
    """
    items: list[ScannedItem] = []
    for scanner in (
        AptScanner(),
        SnapScanner(),
        FlatpakScanner(),
        DockerScanner(),
        DeveloperScanner(),
        HomeScanner(),
        TrashScanner(),
        SystemScanner(),
    ):
        if scanner.available():
            items += scanner.scan()
    return items + _unidentified(items)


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
