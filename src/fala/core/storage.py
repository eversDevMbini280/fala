"""Save a scan into the database, replacing the previous one.
Enregistre un scan dans la base, en remplaçant le précédent.
"""

import platform

from sqlalchemy import delete

from fala.scanners.apt import AptEvent
from fala.scanners.base import ScannedItem

from .cards import card_key, risk_of
from .database import SessionLocal
from .models import Item, Scan, TimelineEvent, create_tables


def save_scan(found: list[ScannedItem], events: list[AptEvent] | None = None) -> None:
    """Replace the last scan with this one.
    Remplace le dernier scan par celui-ci.
    """
    create_tables()
    with SessionLocal() as db:
        db.execute(delete(TimelineEvent))
        db.execute(delete(Item))
        db.execute(delete(Scan))
        scan = Scan(system=platform.system().lower())
        scan.items = [
            Item(
                name=item.name,
                path=item.path,
                size=item.size,
                source=item.source,
                category=item.category,
                risk=risk_of(card_key(item)),
                version=item.version,
                origin=item.origin,
                installed_at=item.installed_at or item.date,
                details=item.details,
                card=card_key(item),
            )
            for item in found
        ]
        scan_events = events or []
        scan.events = [
            TimelineEvent(
                occurred_at=event.occurred_at,
                action=event.action,
                source="apt",
                package=event.package,
                old_version=event.old_version,
                new_version=event.new_version,
            )
            for event in scan_events
        ]
        db.add(scan)
        db.commit()
