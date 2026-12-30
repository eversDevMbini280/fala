"""Build read-only summaries from the last stored scan."""

import os
from collections import Counter
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from fala.scanners.base import ScannedItem

from .models import Item, TimelineEvent


@dataclass(frozen=True)
class SourceSummary:
    """Summarize the size and count of one source."""

    source: str
    count: int
    size: int


@dataclass(frozen=True)
class Report:
    """Contain the main facts of the last scan."""

    total_items: int
    total_size: int
    sources: list[SourceSummary]
    largest: list[Item]
    timeline_count: int
    risks: dict[str, int] = field(default_factory=dict)


def _holders(path: str, known: dict[str, Item]) -> Iterator[Item]:
    """Give the listed folders that contain this path, the closest first.
    Donne les dossiers listés qui contiennent ce chemin, le plus proche d'abord.
    """
    parent = os.path.dirname(path)
    while parent != path:
        if parent in known:
            yield known[parent]
        path, parent = parent, os.path.dirname(parent)


def _counts_alone(path: str, known: dict[str, Item]) -> bool:
    """False when home lists something that belongs to its container.
    Faux quand home liste une chose qui appartient à son contenant.

    A big file follows its folder; node_modules inside a tool follows the tool.
    Un gros fichier suit son dossier ; node_modules dans un outil suit l'outil.
    """
    item = known[path]
    if item.source != "home":
        return True
    holders = list(_holders(path, known))
    if item.category == "large-file" and holders:
        return False
    return all(holder.source == "home" for holder in holders)


def size_by_source(items: list[Item] | list[ScannedItem]) -> dict[str, int]:
    """Sum the sizes per source, counting each byte only once.
    Additionne les tailles par source, en comptant chaque octet une seule fois.
    """
    return _size_by(items, lambda item: item.source)


def size_by_risk(items: list[Item]) -> dict[str, int]:
    """Sum the sizes per risk level, counting each byte only once.
    Additionne les tailles par niveau de risque, chaque octet une seule fois.
    """
    return _size_by(items, lambda item: item.risk)


def _size_by(
    items: list[Item] | list[ScannedItem], group: Callable[..., str]
) -> dict[str, int]:
    """Sum the sizes per group.
    Additionne les tailles par groupe.

    An item stored inside another one is taken out of its container's share.
    Un élément rangé dans un autre est retiré de la part de son contenant.
    """
    sizes = Counter({group(item): 0 for item in items})
    # Texts, not Path objects: with many items, those take seconds to compare.
    # Des textes, pas des Path : avec beaucoup d'éléments, ils sont lents à comparer.
    located: dict[str, Item] = {}
    images: set[str] = set()
    for item in items:
        # Docker lists one line per tag: the same image can come back.
        # Docker affiche une ligne par étiquette : une image peut revenir.
        if item.source == "docker":
            if item.path in images:
                continue
            images.add(item.path)
        path = os.path.normcase(Path(item.path))
        if not os.path.isabs(path):
            sizes[group(item)] += item.size or 0
        elif path not in located or located[path].source == "home":
            located[path] = item

    places = {
        path: item for path, item in located.items() if _counts_alone(path, located)
    }
    for path, item in places.items():
        size = item.size or 0
        sizes[group(item)] += size
        parent = next(_holders(path, places), None)
        if parent is not None:
            sizes[group(parent)] -= size
    # A folder may change between two scanners: never show a negative size.
    # Un dossier peut changer entre deux scanners : jamais de taille négative.
    return {name: max(size, 0) for name, size in sizes.items()}


def build_report(db: Session, limit: int = 12) -> Report:
    """Build a bounded report from the last scan."""
    items = list(db.scalars(select(Item)).all())
    counts = Counter(item.source for item in items)
    sizes = size_by_source(items)
    sources = sorted(
        (SourceSummary(source, counts[source], size) for source, size in sizes.items()),
        key=lambda summary: summary.size,
        reverse=True,
    )
    largest = sorted(items, key=lambda item: item.size or 0, reverse=True)[:limit]
    timeline_count = db.scalar(select(TimelineEvent.id).limit(1))
    return Report(
        total_items=len(items),
        total_size=sum(sizes.values()),
        sources=sources,
        largest=largest,
        timeline_count=0
        if timeline_count is None
        else len(db.scalars(select(TimelineEvent.id)).all()),
        risks=size_by_risk(items),
    )
