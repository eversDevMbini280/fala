"""Provide conservative explanations for scanned items."""

from dataclasses import dataclass

from fala.scanners.base import ScannedItem


@dataclass(frozen=True)
class Explanation:
    """Explain an item without making a destructive decision."""

    confidence: str
    recommendation: str


def explain_item(item: ScannedItem) -> Explanation:
    """Return a source-aware explanation with conservative wording."""
    if item.category == "reconstructible":
        return Explanation("high", "Vérifier si cet environnement est encore utilisé.")
    if item.category == "trash":
        return Explanation("high", "Vérifier avant de vider la corbeille.")
    if item.source in {"apt", "snap", "flatpak", "docker"}:
        return Explanation("medium", "Vérifier les dépendances et l'usage avant toute action.")
    if item.source in {"pip", "npm", "developer"}:
        return Explanation("medium", "Vérifier les projets et environnements qui l'utilisent.")
    return Explanation("low", "Informations insuffisantes : vérifier manuellement.")
