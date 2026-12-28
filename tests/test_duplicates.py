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
