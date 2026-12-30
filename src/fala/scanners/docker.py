"""Read Docker images without changing the Docker daemon."""

import re
import shutil
import subprocess
from datetime import datetime

from .base import ScannedItem, Scanner

# What "docker system df" lists besides images, and our category for it.
# Ce que « docker system df » liste hors images, et notre catégorie.
OTHER_USAGE = {
    "Containers": "docker-containers",
    "Local Volumes": "docker-volumes",
    "Build Cache": "docker-build-cache",
}


class DockerScanner(Scanner):
    """Collect locally available Docker images."""

    name = "docker"

    def available(self) -> bool:
        """Return whether the Docker command is installed."""
        return shutil.which("docker") is not None

    def scan(self) -> list[ScannedItem]:
        """Return images, then containers, volumes and build cache as totals.
        Renvoie les images, puis les totaux des conteneurs, volumes et caches.
        """
        return self._images() + self._other_usage()

    def _other_usage(self) -> list[ScannedItem]:
        """Read what Docker stores besides its images.
        Lit ce que Docker garde en plus de ses images.
        """
        try:
            result = subprocess.run(
                [
                    "docker",
                    "system",
                    "df",
                    "--format",
                    "{{.Type}}\t{{.TotalCount}}\t{{.Size}}",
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
            if len(fields) != 3 or fields[0] not in OTHER_USAGE:
                continue
            kind, count, raw_size = fields
            size = _parse_size(raw_size)
            if not size:
                continue
            items.append(
                ScannedItem(
                    name=f"Docker {kind} ({count})",
                    path=kind,
                    size=size,
                    date=None,
                    source="docker",
                    category=OTHER_USAGE[kind],
                )
            )
        return items

    def _images(self) -> list[ScannedItem]:
        """Return Docker images and their reported sizes.
        Renvoie les images Docker et leur taille annoncée.
        """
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
