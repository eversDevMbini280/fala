"""Check conservative item explanations.
Vérifie les explications prudentes des éléments.
"""

from fala.core.explanations import explain_item
from fala.scanners.base import ScannedItem


def test_reconstructible_item_gets_a_verification_recommendation() -> None:
    """Rebuildable directories are explained without deletion advice."""
    item = ScannedItem(".venv", "/home/me/.venv", 100, None, "home", "reconstructible")

    explanation = explain_item(item)

    assert explanation.confidence == "high"
    assert "Vérifier" in explanation.recommendation


def test_unknown_item_stays_low_confidence() -> None:
    """Unknown categories never receive a strong recommendation."""
    item = ScannedItem("mystery", "/tmp/mystery", 1, None, "unknown", "other")

    assert explain_item(item).confidence == "low"
