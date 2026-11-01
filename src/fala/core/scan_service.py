"""Run every scanner available on this machine.
Lance tous les scanners disponibles sur cette machine.
"""

from fala.scanners.apt import AptScanner
from fala.scanners.base import ScannedItem


def run_scan() -> list[ScannedItem]:
    """Collect the results of all available scanners.
    Rassemble les résultats de tous les scanners disponibles.
    """
    items: list[ScannedItem] = []
    for scanner in (AptScanner(),):
        if scanner.available():
            items += scanner.scan()
    return items
