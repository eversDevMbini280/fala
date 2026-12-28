"""Run every scanner available on this machine.
Lance tous les scanners disponibles sur cette machine.
"""

from fala.scanners.apt import AptEvent, AptScanner
from fala.scanners.base import ScannedItem
from fala.scanners.developer import DeveloperScanner
from fala.scanners.docker import DockerScanner
from fala.scanners.flatpak import FlatpakScanner
from fala.scanners.home import HomeScanner
from fala.scanners.snap import SnapScanner
from fala.scanners.trash import TrashScanner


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
    ):
        if scanner.available():
            items += scanner.scan()
    return items


def run_timeline() -> list[AptEvent]:
    """Collect the historical events from available scanners."""
    scanner = AptScanner()
    return scanner.events() if scanner.available() else []
