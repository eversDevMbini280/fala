"""Read Docker images without changing the Docker daemon."""

import re
import shutil
import subprocess
from datetime import datetime

from .base import ScannedItem, Scanner


class DockerScanner(Scanner):
    """Collect locally available Docker images."""

    name = "docker"

    def available(self) -> bool:
        """Return whether the Docker command is installed."""
        return shutil.which("docker") is not None

    def scan(self) -> list[ScannedItem]:
        """Return Docker images and their reported sizes."""
        try:
            result = subprocess.run(
                [
                    "docker",
                    "images",
                    "--format",
                    "{{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.CreatedAt}}\t{{.Size}}",
                ],
                capture_output=True,
                text=True,
                check=False,
                timeout=30,
            )
        except (OSError, subprocess.TimeoutExpired):
            return []
        items: list[ScannedItem] = []
        for line in result.stdout.splitlines():
            fields = line.split("\t")
            if len(fields) != 5:
                continue
            repository, tag, image_id, created, raw_size = fields
            items.append(
                ScannedItem(
                    name=repository,
                    path=image_id,
                    size=_parse_size(raw_size),
                    date=_parse_date(created),
                    source="docker",
                    category="container",
                    version=tag,
                    origin="Image Docker",
                )
            )
        return items


def _parse_size(value: str) -> int | None:
    """Convert a Docker size such as ``1.5GB`` to bytes.
    Convertit une taille Docker comme ``1.5GB`` en octets.
    """
    match = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(B|kB|MB|GB|TB)", value.strip())
    if match is None:
        return None
    number, unit = match.groups()
    multiplier = {"B": 1, "kB": 1000, "MB": 1000**2, "GB": 1000**3, "TB": 1000**4}
    return round(float(number.replace(",", ".")) * multiplier[unit])


def _parse_date(value: str) -> datetime | None:
    """Parse Docker's local creation date when available."""
    try:
        return datetime.strptime(value[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None
