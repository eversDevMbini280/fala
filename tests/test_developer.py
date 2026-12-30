"""Check developer package discovery.
Vérifie la découverte des paquets développeur.
"""

from pathlib import Path

from fala.scanners.developer import DeveloperScanner


def test_developer_scanner_reads_npm_metadata(tmp_path: Path, monkeypatch) -> None:
    """Global npm package metadata becomes a scanned item."""
    root = tmp_path / ".local/lib/node_modules"
    package = root / "fala-cli"
    package.mkdir(parents=True)
    (package / "package.json").write_text('{"version": "2.0.0"}', encoding="utf-8")
    scanner = DeveloperScanner()
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    items = scanner._npm_items()

    # The scanner also reads /usr: this machine may have its own npm packages.
    # Le scanner lit aussi /usr : cette machine peut avoir ses propres paquets npm.
    found = [item for item in items if item.path == str(package)]
    assert len(found) == 1
    assert found[0].name == "fala-cli"
    assert found[0].version == "2.0.0"


def test_developer_scanner_ignores_missing_tools(tmp_path: Path, monkeypatch) -> None:
    """Missing toolchain paths produce no items."""
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    assert DeveloperScanner()._tool_items() == []


def test_pip_items_have_their_own_path(tmp_path: Path, monkeypatch) -> None:
    """Two pip packages of one folder stay two places, so both sizes count.
    Deux paquets pip d'un même dossier restent deux lieux : les deux comptent.
    """
    root = tmp_path / ".local/lib/python3.12/site-packages"
    for name in ("alpha-1.0.dist-info", "beta-2.0.dist-info"):
        (root / name).mkdir(parents=True)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    paths = {item.path for item in DeveloperScanner()._pip_items()}

    assert {
        str(root / "alpha-1.0.dist-info"),
        str(root / "beta-2.0.dist-info"),
    } <= paths


def test_pip_size_includes_the_package_code(tmp_path: Path, monkeypatch) -> None:
    """The size covers the files pip recorded, but nothing outside the folder.
    La taille couvre les fichiers notés par pip, mais rien hors du dossier.
    """
    root = tmp_path / ".local/lib/python3.12/site-packages"
    info = root / "alpha-1.0.dist-info"
    info.mkdir(parents=True)
    (root / "alpha").mkdir()
    (root / "alpha" / "core.py").write_bytes(b"x" * 1000)
    (tmp_path / "secret.txt").write_bytes(b"x" * 5000)
    record = "alpha/core.py,,\nalpha/gone.py,,\n../../../../secret.txt,,\n"
    (info / "RECORD").write_bytes(record.encode())
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    items = DeveloperScanner()._pip_items()

    sizes = [item.size for item in items if item.path == str(info)]
    assert sizes == [1000]


def test_pip_size_without_file_list_uses_the_metadata(
    tmp_path: Path, monkeypatch
) -> None:
    """Without a list of files, only the metadata folder can be measured.
    Sans liste de fichiers, seul le dossier de métadonnées est mesurable.
    """
    info = tmp_path / ".local/lib/python3.12/site-packages/beta-2.0.dist-info"
    info.mkdir(parents=True)
    (info / "METADATA").write_bytes(b"x" * 30)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    items = DeveloperScanner()._pip_items()

    assert [item.size for item in items if item.path == str(info)] == [30]


def test_pip_size_ignores_links_leading_outside(tmp_path: Path, monkeypatch) -> None:
    """A link inside the package must not count files stored elsewhere.
    Un lien dans le paquet ne doit pas compter des fichiers rangés ailleurs.
    """
    root = tmp_path / ".local/lib/python3.12/site-packages"
    info = root / "gamma-1.0.dist-info"
    info.mkdir(parents=True)
    (tmp_path / "private").mkdir()
    (tmp_path / "private" / "secret.txt").write_bytes(b"x" * 5000)
    (root / "gamma").symlink_to(tmp_path / "private", target_is_directory=True)
    (root / "gamma.py").write_bytes(b"x" * 7)
    (info / "RECORD").write_bytes(b"gamma/secret.txt,,\ngamma.py,,\n")
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    items = DeveloperScanner()._pip_items()

    assert [item.size for item in items if item.path == str(info)] == [7]
