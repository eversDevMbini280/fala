"""Tables stored in SQLite: scans, items, cleanup journal.
Tables stockées dans SQLite : scans, items, journal de nettoyage.
"""

from datetime import datetime

from sqlalchemy import ForeignKey, inspect, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base, engine


def create_tables() -> None:
    """Create the tables that don't exist yet.
    Crée les tables qui n'existent pas encore.
    """
    Base.metadata.create_all(engine)
    _migrate_item_columns()


def _migrate_item_columns() -> None:
    """Add nullable item columns missing from an older Fala database."""
    inspector = inspect(engine)
    columns = {column["name"] for column in inspector.get_columns("items")}
    additions = {
        "version": "TEXT",
        "origin": "TEXT",
        "installed_at": "DATETIME",
        "details": "TEXT",
        "card": "TEXT",
    }
    missing = (
        (name, column_type)
        for name, column_type in additions.items()
        if name not in columns
    )
    with engine.begin() as connection:
        for name, column_type in missing:
            connection.execute(
                text(f"ALTER TABLE items ADD COLUMN {name} {column_type}")
            )


class Scan(Base):
    """One scan run: date and system.
    Un scan lancé : date et système.
    """

    __tablename__ = "scans"
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)
    system: Mapped[str]
    items: Mapped[list["Item"]] = relationship(back_populates="scan")
    events: Mapped[list["TimelineEvent"]] = relationship(back_populates="scan")


class Item(Base):
    """One element found by a scan.
    Un élément trouvé par un scan.
    """

    __tablename__ = "items"
    id: Mapped[int] = mapped_column(primary_key=True)
    scan_id: Mapped[int] = mapped_column(ForeignKey("scans.id"))
    name: Mapped[str]
    path: Mapped[str]
    size: Mapped[int | None]
    source: Mapped[str]
    category: Mapped[str]
    risk: Mapped[str]  # celui de la fiche : "vert", "orange", "rouge" ou "inconnu"
    version: Mapped[str | None]
    origin: Mapped[str | None]
    installed_at: Mapped[datetime | None]
    details: Mapped[str | None]
    card: Mapped[str | None]  # clé de la fiche dans cards.py, vide si inconnue
    scan: Mapped[Scan] = relationship(back_populates="items")


class TimelineEvent(Base):
    """One historical package action from a scan.
    Une action historique de paquet issue d'un scan.
    """

    __tablename__ = "timeline_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    scan_id: Mapped[int] = mapped_column(ForeignKey("scans.id"))
    occurred_at: Mapped[datetime]
    action: Mapped[str]
    source: Mapped[str]
    package: Mapped[str]
    old_version: Mapped[str]
    new_version: Mapped[str]
    scan: Mapped[Scan] = relationship(back_populates="events")


class CleanupJournal(Base):
    """One line per deleted element, so it can be restored.
    Une ligne par élément supprimé, pour pouvoir le restaurer.
    """

    __tablename__ = "cleanup_journal"
    id: Mapped[int] = mapped_column(primary_key=True)
    done_at: Mapped[datetime] = mapped_column(default=datetime.now)
    original_path: Mapped[str]
    trash_path: Mapped[str | None]
    restored: Mapped[bool] = mapped_column(default=False)
