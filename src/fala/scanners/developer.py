"""Inspect developer packages and manually installed toolchains."""

import json
import os
import re
import stat
from importlib.metadata import Distribution
from pathlib import Path

from .base import ScannedItem, Scanner, directory_size

# Name: (folder inside the home, category).
# Nom : (dossier dans le dossier personnel, catégorie).
TOOLS = {
    "nvm": (".nvm/versions/node", "toolchain"),
    "rustup": (".rustup/toolchains", "toolchain"),
    "Flutter": ("flutter", "toolchain"),
    "Android SDK": ("Android/Sdk", "toolchain"),
    "Conda": ("miniconda3", "toolchain"),
    "SDKMAN": (".sdkman/candidates", "toolchain"),
    "pyenv": (".pyenv/versions", "toolchain"),
    "rbenv": (".rbenv/versions", "toolchain"),
    "Bun": (".bun", "toolchain"),
    "VS Code extensions": (".vscode/extensions", "extensions"),
    "Cursor extensions": (".cursor/extensions", "extensions"),
    "Ollama models": (".ollama", "ai-models"),
    "Hugging Face models": (".cache/huggingface/hub", "ai-models"),
    "npm cache": (".npm", "download-cache"),
    "pip cache": (".cache/pip", "download-cache"),
    "uv cache": (".cache/uv", "download-cache"),
    "Playwright browsers": (".cache/ms-playwright", "download-cache"),
    "pnpm store": (".local/share/pnpm/store", "download-cache"),
    "Cargo registry": (".cargo/registry", "download-cache"),
    "Go modules": ("go/pkg/mod", "download-cache"),
    "Gradle caches": (".gradle/caches", "download-cache"),
    "Maven repository": (".m2/repository", "download-cache"),
}


class DeveloperScanner(Scanner):
    """Collect pip, npm and common developer tool directories."""

    name = "developer"

    def __init__(self) -> None:
        """Start without any size measured by another scanner.
        Démarre sans taille déjà mesurée par un autre scanner.
        """
        self.known_sizes: dict[str, int] = {}

    def available(self) -> bool:
        """Return whether the user's home directory exists."""
        return Path.home().is_dir()

    def scan(self) -> list[ScannedItem]:
        """Return detected developer packages and toolchains."""
        return self._pip_items() + self._npm_items() + self._tool_items()

    def folders(self) -> list[str]:
        """List the folders to measure, so home can do it while reading.
        Liste les dossiers à mesurer, pour que home le fasse pendant sa lecture.
        """
        packages = [package for package, _ in _npm_packages()]
        return [str(path) for path in (*packages, *_tool_paths().values())]

    def _size(self, path: Path) -> int:
        """Use the size home already measured, or measure the folder now.
        Reprend la taille déjà mesurée par home, ou mesure le dossier maintenant.
        """
        known = self.known_sizes.get(str(path))
        return directory_size(path) if known is None else known

    def _pip_items(self) -> list[ScannedItem]:
        """Read package metadata from local Python site-packages."""
        roots = list(Path.home().glob(".local/lib/python*/site-packages"))
        roots += list(Path("/usr/local").glob("lib/python*/site-packages"))
        # On Debian and Ubuntu, "sudo pip" installs here.
        # Sous Debian et Ubuntu, « sudo pip » installe ici.
        roots += list(Path("/usr/local").glob("lib/python*/dist-packages"))
        # One name may be a link to the other: read the real folder once.
        # Un nom peut être un lien vers l'autre : on lit le vrai dossier une fois.
        roots = list({root.resolve(): root for root in reversed(roots)}.values())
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
        """Return the packages installed globally with npm.
        Renvoie les paquets installés globalement avec npm.
        """
        return [
            ScannedItem(
                name=package.name,
                path=str(package),
                size=self._size(package),
                date=None,
                source="npm",
                category="developer-package",
                version=version,
                origin="npm global",
            )
            for package, version in _npm_packages()
        ]

    def _tool_items(self) -> list[ScannedItem]:
        """Inspect well-known toolchains, models and download caches.
        Inspecte les outils, modèles et caches de téléchargement connus.
        """
        return [
            ScannedItem(
                name=name,
                path=str(path),
                size=self._size(path),
                date=None,
                source="developer",
                category=TOOLS[name][1],
                origin="Installation manuelle",
            )
            for name, path in _tool_paths().items()
        ]


def _tool_paths() -> dict[str, Path]:
    """Give the folder of each known tool found on this machine.
    Donne le dossier de chaque outil connu présent sur cette machine.
    """
    paths = {name: Path.home() / relative for name, (relative, _) in TOOLS.items()}
    return {name: path for name, path in paths.items() if path.exists()}


def _npm_packages() -> list[tuple[Path, str]]:
    """Find the global npm packages and their version.
    Trouve les paquets npm globaux et leur version.
    """
    home = Path.home()
    roots = [
        Path("/usr/lib/node_modules"),
        Path("/usr/local/lib/node_modules"),
        home / ".npm-global/lib/node_modules",
        home / ".local/lib/node_modules",
    ]
    roots += (home / ".nvm/versions/node").glob("*/lib/node_modules")
    packages: list[tuple[Path, str]] = []
    for root in roots:
        for entry in _children(root):
            for package in _children(entry) if entry.name.startswith("@") else [entry]:
                try:
                    text = (package / "package.json").read_text(encoding="utf-8")
                    packages.append((package, str(json.loads(text).get("version", ""))))
                except (OSError, ValueError):
                    continue
    return packages


def _children(folder: Path) -> list[Path]:
    """List what a folder holds, or nothing when it cannot be read.
    Liste le contenu d'un dossier, ou rien s'il est illisible.
    """
    try:
        return list(folder.iterdir())
    except OSError:
        return []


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
        return directory_size(info)

    # The list is only text: a wrong line must not lead outside the folder.
    # La liste n'est que du texte : une ligne fausse ne doit pas faire sortir.
    root = info.parent.resolve()
    paths = {os.path.join(root, file) for file in recorded}
    folders = {os.path.dirname(path) for path in paths}
    allowed = {
        folder for folder in folders if Path(folder).resolve().is_relative_to(root)
    }
    total = 0
    for path in paths:
        if os.path.dirname(path) not in allowed:
            continue
        try:
            status = os.lstat(path)
        except OSError:
            continue
        if stat.S_ISREG(status.st_mode):
            total += status.st_size
    return total
