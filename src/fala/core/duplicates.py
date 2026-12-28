"""Find explainable duplicates in the last scan."""

from collections import defaultdict
from dataclasses import dataclass

from .models import Item


@dataclass(frozen=True)
class DuplicateGroup:
    """Describe one group of potentially repeated software."""

    key: str
    reason: str
    size: int
    items: list[Item]


def find_duplicates(items: list[Item]) -> list[DuplicateGroup]:
    """Group items sharing a normalized name across sources or paths."""
    by_name: dict[str, list[Item]] = defaultdict(list)
    for item in items:
        key = _normalize(item.name)
        if key:
            by_name[key].append(item)
    groups: list[DuplicateGroup] = []
    for key, candidates in by_name.items():
        sources = {item.source for item in candidates}
        paths = {item.path for item in candidates if item.path}
        if len(sources) > 1:
            reason = "plusieurs sources"
        elif len(paths) > 1:
            reason = "plusieurs emplacements"
        else:
            continue
        groups.append(
            DuplicateGroup(
                key=key,
                reason=reason,
                size=sum(item.size or 0 for item in candidates),
                items=candidates,
            )
        )
    return sorted(groups, key=lambda group: group.size, reverse=True)


def _normalize(name: str) -> str:
    """Normalize package names for a conservative comparison."""
    return "".join(character.lower() for character in name if character.isalnum())
