"""Check compatibility with the current SQLite schema.
Vérifie la compatibilité avec le schéma SQLite actuel.
"""

from sqlalchemy import inspect

from fala.core.database import engine
from fala.core.models import create_tables


def test_current_schema_contains_item_metadata_columns() -> None:
    """Schema setup exposes all metadata columns used by storage."""
    create_tables()

    columns = {column["name"] for column in inspect(engine).get_columns("items")}

    assert {"version", "confidence", "recommendation"} <= columns
