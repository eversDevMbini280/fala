"""Database connection and sessions.
Connexion à la base et sessions.
"""

import os
from collections.abc import Iterator
from pathlib import Path

from platformdirs import user_data_dir
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DATA_DIR = Path(os.environ.get("FALA_DATA_DIR") or user_data_dir("fala"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

engine = create_engine(f"sqlite:///{DATA_DIR / 'fala.db'}")
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Parent of every table.
    Parent de toutes les tables.
    """


def get_db() -> Iterator[Session]:
    """Give a session to a request, and close it after.
    Donne une session à une requête, et la ferme ensuite.
    """
    with SessionLocal() as db:
        yield db
