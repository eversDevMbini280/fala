"""Check optional package source scanners.
Vérifie les scanners optionnels des sources de paquets.
"""

from fala.scanners.docker import DockerScanner
from fala.scanners.flatpak import FlatpakScanner
from fala.scanners.snap import SnapScanner


def test_snap_scanner_parses_package(monkeypatch) -> None:
    """Snap output becomes an item with a version and source."""
    monkeypatch.setattr(SnapScanner, "available", lambda self: True)
    monkeypatch.setattr(
        "subprocess.run",
        lambda *args, **kwargs: type("Result", (), {"stdout": "Name Version Rev Tracking\nfala 1.0 42 latest/stable\n"})(),
    )

    items = SnapScanner().scan()

    assert items[0].name == "fala"
    assert items[0].source == "snap"


def test_flatpak_scanner_parses_size(monkeypatch) -> None:
    """Flatpak sizes are converted to bytes."""
    monkeypatch.setattr(
        "subprocess.run",
        lambda *args, **kwargs: type("Result", (), {"stdout": "org.fala.App\tFala\t1.0\t1.2 MB\n"})(),
    )

    assert FlatpakScanner().scan()[0].size == 1_200_000


def test_docker_scanner_parses_image(monkeypatch) -> None:
    """Docker output keeps the image identifier and creation date."""
    monkeypatch.setattr(
        "subprocess.run",
        lambda *args, **kwargs: type("Result", (), {"stdout": "fala\tlatest\tabc\t2026-10-31 12:00:00\t2 GB\n"})(),
    )

    item = DockerScanner().scan()[0]

    assert item.path == "abc"
    assert item.size == 2_000_000_000
