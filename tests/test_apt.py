"""Check the safe APT scanner.
Vérifie le scanner APT sûr.
"""

from datetime import datetime
from pathlib import Path

from fala.scanners.apt import AptScanner


def test_apt_scan_keeps_version_size_and_install_date(
    monkeypatch, tmp_path: Path
) -> None:
    """The scanner maps package metadata to one item."""
    log = tmp_path / "dpkg.log"
    log.write_text("2026-10-31 12:34:56 install fala:amd64 1 1\n", encoding="utf-8")
    scanner = AptScanner()
    monkeypatch.setattr(scanner, "_log_paths", lambda: [log])
    monkeypatch.setattr(
        scanner,
        "_query_packages",
        lambda: "fala\t1.2.3\t42\nmalformed\n",
    )

    items = scanner.scan()

    assert len(items) == 1
    assert items[0].name == "fala"
    assert items[0].version == "1.2.3"
    assert items[0].size == 42 * 1024
    assert items[0].installed_at == datetime(2026, 10, 31, 12, 34, 56)


def test_apt_scan_returns_empty_when_dpkg_is_unavailable(monkeypatch) -> None:
    """A failed external command does not abort the scan service."""
    scanner = AptScanner()
    monkeypatch.setattr(scanner, "_query_packages", lambda: "")

    assert scanner.scan() == []


def test_apt_events_read_rotated_gzip_logs(tmp_path: Path) -> None:
    """Events include actions from compressed rotated logs."""
    import gzip

    log = tmp_path / "dpkg.log.1.gz"
    with gzip.open(log, "wt", encoding="utf-8") as output:
        output.write("2026-10-30 10:00:00 install fala:amd64 <none> 1.0\n")
        output.write("2026-10-31 10:00:00 upgrade fala:amd64 1.0 1.1\n")

    scanner = AptScanner()
    scanner._log_paths = lambda: [log]

    events = scanner.events()

    assert [event.action for event in events] == ["install", "upgrade"]
    assert events[-1].package == "fala"
    assert events[-1].new_version == "1.1"
