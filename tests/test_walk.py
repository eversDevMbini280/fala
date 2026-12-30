"""Check that sharing the reading between processes changes no size.
Vérifie que partager la lecture entre processus ne change aucune taille.
"""

import os
from concurrent.futures import BrokenExecutor
from pathlib import Path

import pytest

from fala.core import scan_service
from fala.scanners import walk
from fala.scanners.base import directory_size
from fala.scanners.home import HomeScanner


@pytest.fixture
def home(tmp_path: Path, monkeypatch) -> Path:
    """A home with nested projects, tools and files that have two names.
    Un dossier personnel avec des projets imbriqués, des outils et des liens.
    """
    for number in range(12):
        project = tmp_path / f"code{number % 3}" / f"app{number}"
        for folder in ("src", "node_modules/a", "node_modules/a/node_modules/b"):
            _write(project / folder / "file.js", 10 * number + len(folder))
        cached = _write(tmp_path / f".cache/uv/lib{number}.so", 1000 + number)
        for venv in (project / ".venv", project / "venv"):
            venv.mkdir()
            os.link(cached, venv / "lib.so")
    npm = tmp_path / ".nvm/versions/node/v20/lib/node_modules"
    _write(npm / "tool" / "index.js", 700)
    (npm / "tool" / "package.json").write_text('{"version": "3.1.0"}')
    (npm / "@scope" / "other").mkdir(parents=True)
    (npm / "@scope" / "other" / "package.json").write_text("{}")
    (tmp_path / ".cargo" / "registry").mkdir(parents=True)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    return tmp_path


def _write(path: Path, size: int) -> Path:
    """Create a file of a given size, with its folders.
    Crée un fichier d'une taille donnée, avec ses dossiers.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x" * size)
    return path


def _share_everything(monkeypatch) -> None:
    """Cut the reading in tiny parts, so even a small home is shared.
    Coupe la lecture en parties minuscules, pour partager même un petit dossier.
    """
    monkeypatch.setattr(walk, "FIRST_PART", 1)
    monkeypatch.setattr(walk, "NEXT_PARTS", 5)


def test_sharing_changes_nothing(home: Path, monkeypatch) -> None:
    """One process or several: same items, same sizes, same order.
    Un processus ou plusieurs : mêmes éléments, mêmes tailles, même ordre.
    """
    alone = HomeScanner().scan()
    _share_everything(monkeypatch)
    parts: list[int] = []
    merge = walk.merge
    monkeypatch.setattr(walk, "merge", lambda p: parts.append(len(p)) or merge(p))

    assert HomeScanner().scan() == alone
    assert parts[0] > 5


def test_tools_measured_by_home_keep_their_size(home: Path, monkeypatch) -> None:
    """Each tool gets the size it had when it was read on its own.
    Chaque outil a la même taille que s'il était lu à part.
    """
    _share_everything(monkeypatch)
    items = scan_service._scan_home()

    measured = [item for item in items if item.source in ("developer", "npm")]
    assert {item.name for item in measured} >= {"uv cache", "nvm", "tool", "other"}
    assert all(item.size == directory_size(Path(item.path)) for item in measured)


def test_tools_are_not_read_twice(home: Path, monkeypatch) -> None:
    """Home already measured them, even an empty one.
    Home les a déjà mesurés, même un dossier vide.
    """
    inside: list[Path] = []
    monkeypatch.setattr(
        "fala.scanners.developer.directory_size",
        lambda path: inside.append(path) or 0,
    )

    scan_service._scan_home()

    assert not [path for path in inside if path.is_relative_to(home)]


def test_tool_behind_a_link_is_still_measured(home: Path, monkeypatch) -> None:
    """Home never follows links, so this tool is read on its own.
    Home ne suit jamais les liens : cet outil est donc lu à part.
    """
    elsewhere = home.parent / f"{home.name}-disk"
    _write(elsewhere / "model.bin", 4000)
    (home / ".ollama").symlink_to(elsewhere, target_is_directory=True)

    sizes = {item.name: item.size for item in scan_service._scan_home()}

    assert sizes["Ollama models"] == 4000


def test_scan_ends_without_processes(home: Path, monkeypatch) -> None:
    """A machine that refuses processes gets the same result, only slower.
    Une machine qui refuse les processus a le même résultat, mais plus lentement.
    """
    alone = HomeScanner().scan()

    def refuse(*args: object, **kwargs: object) -> None:
        raise BrokenExecutor

    _share_everything(monkeypatch)
    monkeypatch.setattr(walk, "ProcessPoolExecutor", refuse)

    assert HomeScanner().scan() == alone
