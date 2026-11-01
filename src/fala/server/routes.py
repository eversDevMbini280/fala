"""API routes, mounted under /api.
Routes de l'API, montées sous /api.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from fala.core.database import get_db
from fala.core.models import Item
from fala.i18n import resolve_lang, t

from . import jobs
from .schemas import ItemOut, ScanStartedOut, ScanStateOut, StatusOut

router = APIRouter()
DbSession = Annotated[Session, Depends(get_db)]


@router.get("/status", response_model=StatusOut)
def status() -> StatusOut:
    """Say the server is alive.
    Dit que le serveur est vivant.
    """
    return StatusOut(app="fala", version="0.1.0")


@router.post("/scans", response_model=ScanStartedOut)
def start_scan() -> ScanStartedOut:
    """Start a scan in the background.
    Lance un scan en tâche de fond.
    """
    return ScanStartedOut(job_id=jobs.start_scan())


@router.get("/scans/{job_id}", response_model=ScanStateOut)
def scan_state(job_id: str, request: Request) -> ScanStateOut:
    """Give the state of a running scan.
    Donne l'état d'un scan en cours.
    """
    if job_id not in jobs.JOBS:
        lang = resolve_lang(request.headers.get("x-fala-lang"))
        raise HTTPException(404, t("error.scan_unknown", lang))
    return ScanStateOut(**jobs.JOBS[job_id])


@router.get("/items", response_model=list[ItemOut])
def list_items(
    db: DbSession,
    category: str | None = None,
    q: str | None = None,
) -> list[ItemOut]:
    """List the items of the last scan, biggest first.
    Liste les éléments du dernier scan, du plus gros au plus petit.
    """
    query = select(Item)
    if category:
        query = query.where(Item.category == category)
    if q:
        query = query.where(Item.name.ilike(f"%{q}%"))
    return db.scalars(query.order_by(Item.size.desc()).limit(500)).all()
