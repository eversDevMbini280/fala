"""Save a scan into the database, replacing the previous one.
Enregistre un scan dans la base, en remplaçant le précédent.
"""

import platform

from sqlalchemy import delete

from fala.scanners.base import ScannedItem

from .database import SessionLocal
from .models import Item, Scan, create_tables

# v1 doesn't judge risk yet; the v0.2 rules will fill this column.
# La v1 ne juge pas encore le risque ; les règles de la v0.2 rempliront cette colonne.
UNKNOWN_RISK = "inconnu"


def save_scan(found: list[ScannedItem]) -> None:
    """Replace the last scan with this one.
    Remplace le dernier scan par celui-ci.
    """
    create_tables()
    with SessionLocal() as db:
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
            )
            for item in found
        ]
        db.add(scan)
        db.commit()
