"""Check scan report aggregation.
Vérifie l'agrégation du rapport de scan.
"""

from datetime import datetime

from fala.core.database import SessionLocal
from fala.core.models import Item, Scan, TimelineEvent, create_tables
from fala.core.report import build_report


def test_report_groups_sources_and_counts_timeline() -> None:
    """The report groups sizes and counts historical events."""
    create_tables()
    with SessionLocal() as db:
        scan = Scan(system="linux")
        scan.items = [
            Item(name="a", path="", size=10, source="apt", category="app", risk="inconnu"),
            Item(name="b", path="", size=20, source="snap", category="app", risk="inconnu"),
        ]
        scan.events = [
            TimelineEvent(
                occurred_at=datetime(2026, 1, 1),
                action="install",
                source="apt",
                package="a",
                old_version="<none>",
                new_version="1",
            )
        ]
        db.add(scan)
        db.commit()

        report = build_report(db)

    assert report.total_items == 2
    assert report.total_size == 30
    assert report.sources[0].source == "snap"
    assert report.timeline_count == 1
