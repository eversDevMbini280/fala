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
