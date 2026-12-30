"""Check that badly encoded file names never stop Fala.
Vérifie qu'un nom de fichier mal encodé n'arrête jamais Fala.
"""

import pytest
from sqlalchemy import select
from typer.testing import CliRunner

from fala.cli.main import app
from fala.core.database import SessionLocal
from fala.core.models import Item
from fala.core.storage import save_scan
from fala.scanners.base import ScannedItem

# How Python shows the Latin-1 byte 0xE9 of an old "café" file name.
# Ce que Python donne pour l'octet Latin-1 0xE9 d'un vieux nom « café ».
BAD_NAME = "caf\udce9.bin"


@pytest.fixture
def emptied_database():
    """Leave no item behind: every test shares the same database.
    Ne laisse aucun élément : tous les tests partagent la même base.
    """
    yield
    save_scan([])


def test_scan_survives_a_badly_encoded_name(monkeypatch, emptied_database) -> None:
    """The scan is shown and stored, the unreadable letter becomes a mark.
    Le scan est affiché et enregistré, la lettre illisible devient un signe.
    """
    item = ScannedItem(
        name=BAD_NAME,
        path=f"/home/me/{BAD_NAME}",
        size=2048,
        date=None,
        source="home",
        category="large-file",
        version="1\ud800",
    )
    monkeypatch.setattr("fala.core.scan_service.run_scan", lambda: [item])
    monkeypatch.setattr("fala.core.scan_service.run_timeline", list)

    result = CliRunner().invoke(app, ["--lang", "en", "scan"])

    assert result.exit_code == 0, result.exception
    assert "caf?.bin" in result.output
    with SessionLocal() as db:
        stored = db.scalars(select(Item)).one()
    assert (stored.path, stored.version) == ("/home/me/caf?.bin", "1?")


def test_normal_accents_are_kept() -> None:
    """A valid name is never changed.
    Un nom valide n'est jamais modifié.
    """
    item = ScannedItem("été 日本.txt", "/été 日本.txt", 1, None, "home", "personal")

    assert (item.name, item.path) == ("été 日本.txt", "/été 日本.txt")
