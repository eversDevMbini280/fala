"""Tables stored in SQLite: scans, items, cleanup journal.
Tables stockées dans SQLite : scans, items, journal de nettoyage.
"""

from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base, engine


def create_tables() -> None:
    """Create the tables that don't exist yet.
    Crée les tables qui n'existent pas encore.
    """
    Base.metadata.create_all(engine)


class Scan(Base):
    """One scan run: date and system.
    Un scan lancé : date et système.
    """

    __tablename__ = "scans"
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)
    system: Mapped[str]
    items: Mapped[list["Item"]] = relationship(back_populates="scan")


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
    risk: Mapped[str]  # "inconnu" en v1 ; la v0.2 met "rouge", "orange" ou "vert"
    scan: Mapped[Scan] = relationship(back_populates="items")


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
