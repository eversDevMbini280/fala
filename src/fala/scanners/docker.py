"""Read Docker images without changing the Docker daemon."""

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
    """Convert a Docker size such as ``1.5GB`` to bytes."""
    parts = value.strip().split()
    if len(parts) != 2:
        return None
    try:
        number = float(parts[0].replace(",", "."))
    except ValueError:
        return None
    multiplier = {"B": 1, "kB": 1000, "MB": 1000**2, "GB": 1000**3}
    return int(number * multiplier[parts[1]]) if parts[1] in multiplier else None


def _parse_date(value: str) -> datetime | None:
    """Parse Docker's local creation date when available."""
    try:
        return datetime.strptime(value[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None
