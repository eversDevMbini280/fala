"""Check that only files with identical content are reported.
Vérifie que seuls les fichiers au contenu identique sont signalés.
"""

import os
import time
from pathlib import Path

from fastapi.testclient import TestClient
from typer.testing import CliRunner

from fala.cli.main import app as cli
from fala.core.duplicates import START_LENGTH, find_duplicates
from fala.server.main import app
from fala.server.security import TOKEN


def _write(path: Path, content: bytes) -> str:
    """Create a file and its folders, and return its path.
    Crée un fichier et ses dossiers, et renvoie son chemin.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return str(path)


def test_same_content_is_grouped_whatever_the_name(tmp_path: Path) -> None:
    """Two copies with different names form one group.
    Deux copies de noms différents forment un groupe.
    """
    first = _write(tmp_path / "a" / "film.mp4", b"x" * 100)
    second = _write(tmp_path / "b" / "copie.mp4", b"x" * 100)

    groups = find_duplicates(tmp_path, min_size=1)

    assert [group.paths for group in groups] == [[first, second]]
    assert groups[0].wasted == 100


def test_same_name_and_size_is_not_enough(tmp_path: Path) -> None:
    """Files that differ only by their last byte are not duplicates.
    Des fichiers qui diffèrent par leur dernier octet ne sont pas des doublons.
    """
    _write(tmp_path / "a" / "data.bin", b"x" * START_LENGTH + b"1")
    _write(tmp_path / "b" / "data.bin", b"x" * START_LENGTH + b"2")

    assert find_duplicates(tmp_path, min_size=1) == []


def test_small_and_empty_files_are_ignored(tmp_path: Path) -> None:
    """The size limit applies, and empty files never count.
    La limite de taille s'applique, et un fichier vide ne compte jamais.
    """
    for name in ("a", "b"):
        _write(tmp_path / name / "small", b"x" * 9)
        _write(tmp_path / name / "empty", b"")

    assert find_duplicates(tmp_path, min_size=10) == []
    assert [group.size for group in find_duplicates(tmp_path, min_size=0)] == [9]


def test_expected_copies_are_ignored(tmp_path: Path) -> None:
    """Rebuildable folders, trash and links are not duplicates to show.
    Dossiers reconstructibles, corbeille et liens ne sont pas à signaler.
    """
    original = Path(_write(tmp_path / "real.bin", b"x" * 50))
    _write(tmp_path / "app" / "node_modules" / "lib" / "copy.bin", b"x" * 50)
    _write(tmp_path / "app" / ".venv" / "copy.bin", b"x" * 50)
    _write(tmp_path / ".local/share/Trash/files/copy.bin", b"x" * 50)
    (tmp_path / "soft.bin").symlink_to(original)
    os.link(original, tmp_path / "hard.bin")

    assert find_duplicates(tmp_path, min_size=1) == []


def test_biggest_waste_comes_first(tmp_path: Path) -> None:
    """Three small copies can waste more than two bigger ones.
    Trois petites copies peuvent gaspiller plus que deux plus grosses.
    """
    for name in ("a", "b"):
        _write(tmp_path / name / "big", b"B" * 30)
    for name in ("a", "b", "c"):
        _write(tmp_path / name / "medium", b"M" * 20)

    groups = find_duplicates(tmp_path, min_size=1)

    assert [(group.size, group.wasted) for group in groups] == [(20, 40), (30, 30)]


def test_command_prints_names_as_they_are(tmp_path: Path, monkeypatch) -> None:
    """A name that looks like rich markup is printed in full.
    Un nom qui ressemble à une balise rich s'affiche en entier.
    """
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    for name in ("[red]a", "b"):
        _write(tmp_path / name, b"x" * 2000)

    shown = CliRunner().invoke(cli, ["--lang", "en", "duplicates", "--min-size", "0"])
    default = CliRunner().invoke(cli, ["--lang", "fr", "duplicates"])

    assert shown.exit_code == 0
    assert f"  {tmp_path / '[red]a'}\n" in shown.output
    assert "Nothing is deleted" in shown.output
    assert "Aucun fichier identique" in default.output


def test_api_searches_in_the_background(tmp_path: Path, monkeypatch) -> None:
    """The page starts a search, then reads its result; both need the token.
    La page lance une recherche, puis lit son résultat ; le jeton est exigé.
    """
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    paths = [_write(tmp_path / name, b"x" * 1024 * 1024) for name in ("a", "b")]
    client = TestClient(app, base_url="http://127.0.0.1")
    headers = {"X-Fala-Token": TOKEN}

    job_id = client.post("/api/duplicates", headers=headers).json()["job_id"]
    for _ in range(100):
        job = client.get(f"/api/duplicates/{job_id}", headers=headers).json()
        if job["status"] != "running":
            break
        time.sleep(0.05)

    assert job["status"] == "done"
    assert job["found"] == 1
    assert job["groups"] == [{"size": 1024 * 1024, "paths": paths}]
    assert client.post("/api/duplicates").status_code == 401
    assert client.get("/api/duplicates/nope", headers=headers).status_code == 404
