"""Read the user's desktop trash metadata without changing it."""

import configparser
from datetime import datetime
from pathlib import Path

from .base import ScannedItem, Scanner


class TrashScanner(Scanner):
    """Collect files currently present in the user's trash."""

    name = "trash"

    def available(self) -> bool:
        """Return whether the desktop trash directory exists."""
        return self._root().is_dir()

    def scan(self) -> list[ScannedItem]:
        """Return trashed files with deletion dates and sizes."""
        info_dir = self._root() / "info"
        files_dir = self._root() / "files"
        items: list[ScannedItem] = []
        try:
            metadata = list(info_dir.glob("*.trashinfo"))
        except OSError:
            return items
        for metadata_path in metadata:
            parser = configparser.ConfigParser()
            try:
                parser.read(metadata_path, encoding="utf-8")
                section = parser["Trash Info"]
                name = metadata_path.stem
                path = files_dir / name
                deleted = datetime.fromisoformat(section.get("DeletionDate", ""))
            except (KeyError, OSError, ValueError):
                continue
            try:
                size = path.stat().st_size if path.is_file() else None
            except OSError:
                size = None
            items.append(
                ScannedItem(
                    name=name,
                    path=str(path),
                    size=size,
                    date=deleted,
                    source="trash",
                    category="trash",
                    origin=section.get("Path", "Emplacement inconnu"),
                )
            )
        return items

    @staticmethod
    def _root() -> Path:
        """Return the freedesktop trash directory for this user."""
        return Path.home() / ".local" / "share" / "Trash"
