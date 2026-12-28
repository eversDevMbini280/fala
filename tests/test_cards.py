"""Check that cards are complete, careful and shown to the user.
Vérifie que les fiches sont complètes, prudentes et montrées à l'utilisateur.
"""

import pytest
from fastapi.testclient import TestClient
from typer.testing import CliRunner

from fala.cli.main import app as cli
from fala.core.cards import CARDS, GREEN, ORANGE, RED, UNKNOWN, card_key, risk_of
from fala.core.storage import save_scan
from fala.i18n import MESSAGES
from fala.scanners.base import UNIDENTIFIED, ScannedItem
from fala.scanners.developer import TOOLS
from fala.scanners.docker import OTHER_USAGE
from fala.scanners.system import SYSTEM_PATHS
from fala.server.main import app
from fala.server.security import TOKEN


def _item(name: str, source: str, category: str) -> ScannedItem:
    """Build an item stored in a home folder.
    Construit un élément rangé dans un dossier personnel.
    """
    path = "/home/me/" + name.removeprefix("~/")
    return ScannedItem(name, path, 2048, None, source, category)


def test_every_card_is_complete_in_both_languages() -> None:
    """No card has an empty text, and each risk is a known level.
    Aucune fiche n'a de texte vide, et chaque risque est un niveau connu.
    """
    for key, card in CARDS.items():
        assert card.risk in {GREEN, ORANGE, RED}, key
        assert all(vars(card.fr).values()), key
        assert all(vars(card.en).values()), key


def test_every_message_exists_in_both_languages() -> None:
    """A message in one language only would show the wrong one.
    Un message dans une seule langue afficherait la mauvaise.
    """
    assert [key for key, texts in MESSAGES.items() if set(texts) != {"fr", "en"}] == []


@pytest.mark.parametrize(
    ("name", "source", "category", "key"),
    [
        ("node_modules", "home", "reconstructible", "node-modules"),
        (".venv", "home", "reconstructible", "venv"),
        ("venv", "home", "large-file", "large-file"),
        ("~/.cache", "home", "personal", "cache"),
        ("~/.ssh", "home", "personal", "app-data"),
        ("~/Documents", "home", "personal", "personal-folder"),
        ("nvm", "developer", "toolchain", "nvm"),
        ("Ollama models", "developer", "ai-models", "ollama"),
        ("bash", "apt", "application", "apt-package"),
        ("postgres", "docker", "container", "docker-image"),
        ("mystery", "other", "other", None),
        (UNIDENTIFIED, UNIDENTIFIED, UNIDENTIFIED, None),
    ],
)
def test_item_gets_the_right_card(name, source, category, key) -> None:
    """The most precise card wins; an unknown item gets none.
    La fiche la plus précise gagne ; un élément inconnu n'en a pas.
    """
    assert card_key(_item(name, source, category)) == key


def test_every_known_category_has_a_card() -> None:
    """A new tool or folder cannot be added without an explanation.
    On ne peut pas ajouter un outil ou un dossier sans explication.
    """
    categories = {category for _, category in TOOLS.values()}
    categories |= {*OTHER_USAGE.values(), *SYSTEM_PATHS.values(), "service-data"}

    assert categories <= set(CARDS)


def test_unknown_item_never_gets_a_color() -> None:
    """Fala does not guess a risk.
    Fala ne devine pas un risque.
    """
    assert risk_of(None) == UNKNOWN


def test_search_and_api_show_the_card() -> None:
    """The terminal and the page give the same card, in the right language.
    Le terminal et la page donnent la même fiche, dans la bonne langue.
    """
    save_scan([_item("node_modules", "home", "reconstructible")])
    try:
        shown = CliRunner().invoke(cli, ["--lang", "fr", "search", "node_mod"]).output
        client = TestClient(app, base_url="http://127.0.0.1")
        headers = {"X-Fala-Token": TOKEN, "X-Fala-Lang": "en"}
        item = client.get("/api/items", headers=headers).json()[0]
        cards = client.get("/api/cards", headers=headers).json()
    finally:
        save_scan([])

    assert "se recrée" in shown
    assert "npm install" in " ".join(shown.split())
    assert (item["card"], item["risk"]) == ("node-modules", GREEN)
    assert cards["node-modules"]["without"] == CARDS["node-modules"].en.without
    assert client.get("/api/cards").status_code == 401
