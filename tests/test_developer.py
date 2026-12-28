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

    # The scanner also reads real system packages, so order can't be trusted.
    # Le scanner lit aussi les vrais paquets du système : l'ordre n'est pas fiable.
    versions = {item.name: item.version for item in scanner._npm_items()}

    assert versions["fala-cli"] == "2.0.0"


def test_developer_scanner_ignores_missing_tools(tmp_path: Path, monkeypatch) -> None:
    """Missing toolchain paths produce no items."""
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    assert DeveloperScanner()._tool_items() == []
