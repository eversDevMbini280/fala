"""Inspect the user's home directory in read-only mode."""

import heapq
import os
from pathlib import Path

from .base import ScannedItem, Scanner


class HomeScanner(Scanner):
    """Collect large home entries and reconstructible directories."""

    name = "home"

    def available(self) -> bool:
        """Return whether the current home directory can be read."""
        return Path.home().is_dir()

    def scan(self) -> list[ScannedItem]:
        """Return top-level directories, large files and build directories."""
        home = Path.home()
        top: dict[str, tuple[int, int]] = {}
        large: list[tuple[int, Path]] = []
        special: list[tuple[Path, str]] = []
        stack = [home]
        while stack:
            directory = stack.pop()
            try:
                entries = list(os.scandir(directory))
            except OSError:
                continue
            directory_size = 0
            directory_files = 0
            for entry in entries:
                try:
                    if entry.is_symlink():
                        continue
                    path = Path(entry.path)
                    if entry.is_dir(follow_symlinks=False):
                        if entry.name in {"node_modules", ".venv", "venv"}:
                            special.append((path, entry.name))
                        stack.append(path)
                        continue
                    if not entry.is_file(follow_symlinks=False):
                        continue
                    size = entry.stat(follow_symlinks=False).st_size
                    directory_size += size
                    directory_files += 1
                    if len(large) < 100:
                        heapq.heappush(large, (size, path))
                    elif size > large[0][0]:
                        heapq.heapreplace(large, (size, path))
                except OSError:
                    continue
            if directory == home:
                continue
            relative = directory.relative_to(home)
            root = relative.parts[0]
            previous_size, previous_files = top.get(root, (0, 0))
            top[root] = (
                previous_size + directory_size,
                previous_files + directory_files,
            )
        items = [
            ScannedItem(
                name=f"~/{name}",
                path=str(home / name),
                size=size,
                date=None,
                source="home",
                category="personal",
                origin=f"{files} fichiers",
            )
            for name, (size, files) in top.items()
            if size
        ]
        items.extend(self._special_item(path, kind) for path, kind in special)
        items.extend(
            ScannedItem(
                name=path.name,
                path=str(path),
                size=size,
                date=None,
                source="home",
                category="large-file",
                origin="Gros fichier personnel",
            )
            for size, path in sorted(large, reverse=True)
        )
        return items

    @staticmethod
    def _special_item(path: Path, kind: str) -> ScannedItem:
        """Build an item for a directory that can usually be rebuilt."""
        size = _directory_size(path)
        return ScannedItem(
            name=path.name,
            path=str(path),
            size=size,
            date=None,
            source="home",
            category="reconstructible",
            origin=kind,
        )


def _directory_size(path: Path) -> int:
    """Sum regular file sizes below a directory without following links."""
    total = 0
    stack = [path]
    while stack:
        current = stack.pop()
        try:
            entries = list(os.scandir(current))
        except OSError:
            continue
        for entry in entries:
            try:
                if entry.is_symlink():
                    continue
                if entry.is_dir(follow_symlinks=False):
                    stack.append(Path(entry.path))
                elif entry.is_file(follow_symlinks=False):
                    total += entry.stat(follow_symlinks=False).st_size
            except OSError:
                continue
    return total
