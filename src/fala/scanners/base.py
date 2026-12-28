"""Common model for every scan source.
Modèle commun à toutes les sources de scan.
"""

from dataclasses import dataclass
from datetime import datetime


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
