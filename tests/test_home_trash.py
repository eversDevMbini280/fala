"""Check the home and trash scanners.
Vérifie les scanners du dossier personnel et de la corbeille.
"""

import os
from pathlib import Path

from fala.scanners.home import HomeScanner
from fala.scanners.trash import TrashScanner


def test_home_scanner_skips_symlinks_and_finds_large_file(
    tmp_path: Path, monkeypatch
) -> None:
    """Home scanning ignores links and reports regular files."""
    (tmp_path / "Documents").mkdir()
    (tmp_path / "Documents" / "note.txt").write_bytes(b"hello")
    (tmp_path / "Documents" / "link").symlink_to(tmp_path / "outside")
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    items = HomeScanner().scan()

    assert any(item.name == "note.txt" for item in items)
    assert not any(item.name == "link" for item in items)


def test_trash_scanner_reads_metadata(tmp_path: Path, monkeypatch) -> None:
    """Trash metadata becomes an item with its deletion date."""
    root = tmp_path / ".local" / "share" / "Trash"
    (root / "info").mkdir(parents=True)
    (root / "files").mkdir()
    (root / "files" / "old.txt").write_text("old", encoding="utf-8")
    (root / "info" / "old.txt.trashinfo").write_text(
        "[Trash Info]\nPath=/tmp/old.txt\nDeletionDate=2026-10-31T12:00:00\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    items = TrashScanner().scan()

    assert len(items) == 1
    assert items[0].name == "old.txt"
    assert items[0].source == "trash"


def test_home_scanner_reads_each_folder_once(tmp_path: Path, monkeypatch) -> None:
    """Nested node_modules get their full size without a second reading.
    Des node_modules imbriqués ont leur taille complète sans seconde lecture.
    """
    outer = tmp_path / "project" / "node_modules"
    inner = outer / "lib" / "node_modules"
    inner.mkdir(parents=True)
    (tmp_path / "project" / "main.js").write_bytes(b"x" * 1)
    (outer / "a.js").write_bytes(b"x" * 10)
    (inner / "b.js").write_bytes(b"x" * 100)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    read: list[str] = []
    scandir = os.scandir

    def counting_scandir(path):
        read.append(os.fspath(path))
        return scandir(path)

    monkeypatch.setattr(os, "scandir", counting_scandir)

    items = HomeScanner().scan()

    sizes = {item.path: item.size for item in items if item.category != "large-file"}
    assert sizes == {
        str(tmp_path / "project"): 111,
        str(outer): 110,
        str(inner): 100,
    }
    assert len(read) == len(set(read)) == 5
