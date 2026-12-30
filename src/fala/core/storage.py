"""Save a scan into the database, replacing the previous one.
Enregistre un scan dans la base, en remplaçant le précédent.
"""

import platform

from sqlalchemy import delete, insert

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
        db.flush()  # donne son numéro au scan
        if found:
            # One request for all items: a developer's disk has thousands.
            # Une seule requête pour tous : un disque de développeur en a des milliers.
            db.execute(insert(Item), [_row(item, scan.id) for item in found])
        db.commit()


def _row(item: ScannedItem, scan_id: int) -> dict[str, object]:
    """Turn a scanned item into a database row, with its card and its risk.
    Transforme un élément scanné en ligne de la base, avec sa fiche et son risque.
    """
    card = card_key(item)
    return {
        "scan_id": scan_id,
        "name": item.name,
        "path": item.path,
        "size": item.size,
        "source": item.source,
        "category": item.category,
        "risk": risk_of(card),
        "version": item.version,
        "origin": item.origin,
        "installed_at": item.installed_at or item.date,
        "details": item.details,
        "card": card,
    }
