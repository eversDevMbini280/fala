"""Check optional package source scanners.
Vérifie les scanners optionnels des sources de paquets.
"""

import pytest

from fala.scanners.docker import DockerScanner, _parse_size
from fala.scanners.flatpak import FlatpakScanner
from fala.scanners.flatpak import _parse_size as parse_flatpak_size
from fala.scanners.snap import SnapScanner


def test_snap_scanner_parses_package(monkeypatch) -> None:
    """Snap output becomes an item with a version and source."""
    monkeypatch.setattr(SnapScanner, "available", lambda self: True)
    monkeypatch.setattr(
        "subprocess.run",
        lambda *args, **kwargs: type(
            "Result",
            (),
            {"stdout": "Name Version Rev Tracking\nfala 1.0 42 latest/stable\n"},
        )(),
    )

    items = SnapScanner().scan()

    assert items[0].name == "fala"
    assert items[0].source == "snap"


def test_flatpak_scanner_parses_size(monkeypatch) -> None:
    """Flatpak sizes are converted to bytes."""
    monkeypatch.setattr(
        "subprocess.run",
        lambda *args, **kwargs: type(
            "Result", (), {"stdout": "org.fala.App\tFala\t1.0\t1.2 MB\n"}
        )(),
    )

    assert FlatpakScanner().scan()[0].size == 1_200_000


def test_docker_scanner_parses_image(monkeypatch) -> None:
    """Docker output keeps the image identifier and creation date."""
    monkeypatch.setattr(
        "subprocess.run",
        lambda *args, **kwargs: type(
            "Result", (), {"stdout": "fala\tlatest\tabc\t2026-10-31 12:00:00\t2 GB\n"}
        )(),
    )

    item = DockerScanner().scan()[0]

    assert item.path == "abc"
    assert item.size == 2_000_000_000


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("1.5GB", 1_500_000_000),
        ("72.8MB", 72_800_000),
        ("13.3kB", 13_300),
        ("0B", 0),
        ("1.2TB", 1_200_000_000_000),
        ("2 GB", 2_000_000_000),
        ("N/A", None),
        ("", None),
    ],
)
def test_docker_size_is_read_with_or_without_space(
    raw: str, expected: int | None
) -> None:
    """Docker prints sizes without a space, such as 1.5GB.
    Docker affiche les tailles sans espace, comme 1.5GB.
    """
    assert _parse_size(raw) == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("1.2\u00a0GB", 1_200_000_000),
        ("12.3\u00a0kB", 12_300),
        ("1.2\u00a0TB", 1_200_000_000_000),
        ("512 bytes", 512),
        ("1 byte", 1),
        ("1,2\u00a0Go", 1_200_000_000),
        ("350,5\u00a0Mo", 350_500_000),
        ("12,3\u00a0ko", 12_300),
        ("1,2\u00a0To", 1_200_000_000_000),
        ("512\u00a0octets", 512),
        ("inconnu", None),
        ("", None),
    ],
)
def test_flatpak_size_is_read_in_english_and_french(
    raw: str, expected: int | None
) -> None:
    """Flatpak translates its units, so a French system prints 1,2 Go.
    Flatpak traduit ses unités : un système en français affiche 1,2 Go.
    """
    assert parse_flatpak_size(raw) == expected
