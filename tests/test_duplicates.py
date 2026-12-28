"""Check conservative duplicate detection.
Vérifie la détection prudente des doublons.
"""

from fala.core.duplicates import find_duplicates
from fala.core.models import Item


def test_duplicates_group_same_name_from_different_sources() -> None:
    """The same normalized name from two sources forms one group."""
    items = [
        Item(name="My-App", path="/a", size=10, source="apt", category="app", risk="inconnu"),
        Item(name="my_app", path="/b", size=20, source="snap", category="app", risk="inconnu"),
    ]

    groups = find_duplicates(items)

    assert len(groups) == 1
    assert groups[0].reason == "plusieurs sources"
    assert groups[0].size == 30


def test_duplicates_ignore_single_item() -> None:
    """A single item is never reported as a duplicate."""
    item = Item(name="fala", path="/a", size=10, source="apt", category="app", risk="inconnu")

    assert find_duplicates([item]) == []


def test_duplicates_ignore_files_that_only_share_a_name() -> None:
    """Two README files in two projects are not duplicates.
    Deux fichiers README dans deux projets ne sont pas des doublons.
    """
    items = [
        Item(name="README.md", path="/a/README.md", size=2, source="home"),
        Item(name="README.md", path="/b/README.md", size=6, source="home"),
        Item(name="README.md", path="/trash/README.md", size=6, source="trash"),
    ]

    assert find_duplicates(items) == []
