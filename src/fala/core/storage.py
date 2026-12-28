"""Save a scan into the database, replacing the previous one.
Enregistre un scan dans la base, en remplaçant le précédent.
"""

import platform

from sqlalchemy import delete

from fala.scanners.apt import AptEvent
from fala.scanners.base import ScannedItem

from .database import SessionLocal
from .explanations import explain_item
from .models import Item, Scan, TimelineEvent, create_tables

# v1 doesn't judge risk yet; the v0.2 rules will fill this column.
# La v1 ne juge pas encore le risque ; les règles de la v0.2 rempliront cette colonne.
UNKNOWN_RISK = "inconnu"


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
                risk=UNKNOWN_RISK,
                version=item.version,
                origin=item.origin,
                installed_at=item.installed_at or item.date,
                details=item.details,
                confidence=explain_item(item).confidence,
                recommendation=explain_item(item).recommendation,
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
