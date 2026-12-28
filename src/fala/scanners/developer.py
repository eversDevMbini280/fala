"""Inspect developer packages and manually installed toolchains."""

import json
import re
from importlib.metadata import Distribution
from pathlib import Path

from .base import ScannedItem, Scanner


class DeveloperScanner(Scanner):
    """Collect pip, npm and common developer tool directories."""

    name = "developer"

    def available(self) -> bool:
        """Return whether the user's home directory exists."""
        return Path.home().is_dir()

    def scan(self) -> list[ScannedItem]:
        """Return detected developer packages and toolchains."""
        return self._pip_items() + self._npm_items() + self._tool_items()

    def _pip_items(self) -> list[ScannedItem]:
        """Read package metadata from local Python site-packages."""
        roots = list(Path.home().glob(".local/lib/python*/site-packages"))
        roots += list(Path("/usr/local").glob("lib/python*/site-packages"))
        items: list[ScannedItem] = []
        for root in roots:
            try:
                entries = list(root.iterdir())
            except OSError:
                continue
            for entry in entries:
                match = re.match(r"(.+?)-([0-9][^-]*)\.(?:dist|egg)-info$", entry.name)
                if not match:
                    continue
                size = _pip_package_size(entry)
                items.append(
                    ScannedItem(
                        name=match.group(1),
                        path=str(entry),
                        size=size,
                        date=None,
                        source="pip",
                        category="developer-package",
                        version=match.group(2),
                        origin="pip local",
                    )
                )
        return items

    def _npm_items(self) -> list[ScannedItem]:
        """Read package.json files from common global npm roots."""
        home = Path.home()
        roots = [
            Path("/usr/lib/node_modules"),
            Path("/usr/local/lib/node_modules"),
            home / ".npm-global/lib/node_modules",
            home / ".local/lib/node_modules",
        ]
        roots += list((home / ".nvm/versions/node").glob("*/lib/node_modules"))
        items: list[ScannedItem] = []
        for root in roots:
            try:
                entries = list(root.iterdir())
            except OSError:
                continue
            for entry in entries:
                candidates = list(entry.iterdir()) if entry.name.startswith("@") else [entry]
                for package in candidates:
                    metadata = package / "package.json"
                    try:
                        data = json.loads(metadata.read_text(encoding="utf-8"))
                    except (OSError, ValueError):
                        continue
                    items.append(
                        ScannedItem(
                            name=package.name,
                            path=str(package),
                            size=_directory_size(package),
                            date=None,
                            source="npm",
                            category="developer-package",
                            version=str(data.get("version", "")),
                            origin="npm global",
                        )
                    )
        return items

    def _tool_items(self) -> list[ScannedItem]:
        """Inspect well-known manually installed toolchain paths."""
        home = Path.home()
        paths = {
            "nvm": home / ".nvm/versions/node",
            "rustup": home / ".rustup/toolchains",
            "Flutter": home / "flutter",
            "Android SDK": home / "Android/Sdk",
            "Conda": home / "miniconda3",
            "SDKMAN": home / ".sdkman/candidates",
            "VS Code extensions": home / ".vscode/extensions",
            "Cursor extensions": home / ".cursor/extensions",
            "Ollama models": home / ".ollama",
        }
        items: list[ScannedItem] = []
        for name, path in paths.items():
            if not path.exists():
                continue
            items.append(
                ScannedItem(
                    name=name,
                    path=str(path),
                    size=_directory_size(path),
                    date=None,
                    source="developer",
                    category="toolchain",
                    origin="Installation manuelle",
                )
            )
        return items


def _pip_package_size(info: Path) -> int:
    """Sum the files pip recorded for one package.
    Additionne les fichiers que pip a notés pour un paquet.

    Without that list, only the metadata folder is measured.
    Sans cette liste, seul le dossier de métadonnées est mesuré.
    """
    try:
        recorded = Distribution.at(info).files
    except (OSError, ValueError):
        recorded = None
    if not recorded:
        return _directory_size(info)

    # The list is only text: a wrong line must not lead outside the folder.
    # La liste n'est que du texte : une ligne fausse ne doit pas faire sortir.
    root = info.parent.resolve()
    total = 0
    for path in {Path(file.locate()).resolve() for file in recorded}:
        try:
            if path.is_relative_to(root) and path.is_file():
                total += path.stat().st_size
        except OSError:
            continue
    return total


def _directory_size(path: Path) -> int:
    """Sum regular files without following symbolic links."""
    total = 0
    stack = [path]
    while stack:
        current = stack.pop()
        try:
            entries = list(current.iterdir())
        except OSError:
            continue
        for entry in entries:
            try:
                if entry.is_symlink():
                    continue
                if entry.is_dir():
                    stack.append(entry)
                elif entry.is_file():
                    total += entry.stat().st_size
            except OSError:
                continue
    return total
