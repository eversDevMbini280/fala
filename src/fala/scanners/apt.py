"""Scanner for apt packages.
Scanner des paquets apt.
"""

import gzip
import re
import shutil
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from .base import ScannedItem, Scanner


@dataclass(frozen=True)
class AptEvent:
    """Describe one package action recorded by dpkg."""

    occurred_at: datetime
    action: str
    package: str
    old_version: str
    new_version: str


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
        """Return installed packages with size, version and install date."""
        output = self._query_packages()
        install_dates = self._install_dates()
        items: list[ScannedItem] = []
        for line in output.splitlines():
            fields = line.split("\t")
            if len(fields) != 3:
                continue
            name, version, raw_size = fields
            try:
                size = int(raw_size or 0) * 1024
            except ValueError:
                size = 0
            items.append(
                ScannedItem(
                    name=name,
                    path="",
                    size=size,
                    date=install_dates.get(name),
                    source="apt",
                    category="application",
                    version=version,
                    origin="APT installé",
                    installed_at=install_dates.get(name),
                )
            )
        return items

    def events(self) -> list[AptEvent]:
        """Return the chronological actions found in rotated dpkg logs."""
        events: list[AptEvent] = []
        for path in self._log_paths():
            for line in self._read_log(path):
                match = re.match(
                    r"^(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d) "
                    r"(install|upgrade|remove|purge) (\S+) (\S+) (\S+)$",
                    line,
                )
                if not match:
                    continue
                date, time, action, package, old, new = match.groups()
                try:
                    occurred_at = datetime.strptime(
                        f"{date} {time}", "%Y-%m-%d %H:%M:%S"
                    )
                except ValueError:
                    continue
                events.append(
                    AptEvent(
                        occurred_at=occurred_at,
                        action=action,
                        package=package.split(":", 1)[0],
                        old_version=old,
                        new_version=new,
                    )
                )
        return sorted(events, key=lambda event: event.occurred_at)

    def _query_packages(self) -> str:
        """Read installed packages from dpkg-query."""
        fmt = "${Package}\t${Version}\t${Installed-Size}\n"
        try:
            result = subprocess.run(
                ["dpkg-query", "-W", f"-f={fmt}"],
                capture_output=True,
                text=True,
                check=False,
                timeout=30,
            )
        except (OSError, subprocess.TimeoutExpired):
            return ""
        return result.stdout

    def _install_dates(self) -> dict[str, datetime]:
        """Read the latest install date for each package in dpkg.log."""
        dates: dict[str, datetime] = {}
        for path in self._log_paths():
            lines = self._read_log(path)
            for line in lines:
                match = re.match(
                    r"^(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d) install (\S+)",
                    line,
                )
                if not match:
                    continue
                date, time, package = match.groups()
                try:
                    dates[package.split(":", 1)[0]] = datetime.strptime(
                        f"{date} {time}", "%Y-%m-%d %H:%M:%S"
                    )
                except ValueError:
                    continue
        return dates

    @staticmethod
    def _log_paths() -> list[Path]:
        """Return current and rotated dpkg logs that exist."""
        paths = sorted(Path("/var/log").glob("dpkg.log*"))
        return [path for path in paths if path.is_file()]

    @staticmethod
    def _read_log(path: Path) -> list[str]:
        """Read a plain or gzip-compressed dpkg log safely."""
        try:
            if path.suffix == ".gz":
                with gzip.open(path, "rt", encoding="utf-8", errors="replace") as log:
                    return log.read().splitlines()
            return path.read_text(encoding="utf-8", errors="replace").splitlines()
        except (OSError, gzip.BadGzipFile):
            return []
