"""Build read-only summaries from the last stored scan."""

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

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


def build_report(db: Session, limit: int = 12) -> Report:
    """Build a bounded report from the last scan."""
    items = list(db.scalars(select(Item)).all())
    grouped: dict[str, SourceSummary] = {}
    for item in items:
        current = grouped.get(item.source)
        size = item.size or 0
        if current is None:
            grouped[item.source] = SourceSummary(item.source, 1, size)
        else:
            grouped[item.source] = SourceSummary(
                current.source, current.count + 1, current.size + size
            )
    sources = sorted(grouped.values(), key=lambda summary: summary.size, reverse=True)
    largest = sorted(items, key=lambda item: item.size or 0, reverse=True)[:limit]
    timeline_count = db.scalar(select(TimelineEvent.id).limit(1))
    return Report(
        total_items=len(items),
        total_size=sum(item.size or 0 for item in items),
        sources=sources,
        largest=largest,
        timeline_count=0 if timeline_count is None else len(
            db.scalars(select(TimelineEvent.id)).all()
        ),
    )
