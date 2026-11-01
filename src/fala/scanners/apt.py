"""Scanner for apt packages.
Scanner des paquets apt.
"""

import shutil
import subprocess

from .base import ScannedItem, Scanner


class AptScanner(Scanner):
    """Read packages installed with dpkg.
    Lit les paquets installés avec dpkg.
    """

    name = "apt"

    def available(self) -> bool:
        """True when dpkg-query is on this machine.
        Vrai quand dpkg-query est présent sur la machine.
        """
        return shutil.which("dpkg-query") is not None

    def scan(self) -> list[ScannedItem]:
        """Return installed packages with their size.
        Renvoie les paquets installés avec leur taille.
        """
        fmt = "${Package}\t${Version}\t${Installed-Size}\n"
        result = subprocess.run(
            ["dpkg-query", "-W", f"-f={fmt}"],
            capture_output=True,
            text=True,
            check=False,
        )
        items: list[ScannedItem] = []
        for line in result.stdout.splitlines():
            name, _version, size_kb = line.split("\t")
            items.append(
                ScannedItem(
                    name=name,
                    path="",
                    size=int(size_kb or 0) * 1024,
                    date=None,
                    source="apt",
                    category="application",
                )
            )
        return items
