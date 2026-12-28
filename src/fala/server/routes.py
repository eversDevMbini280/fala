"""API routes, mounted under /api.
Routes de l'API, montées sous /api.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from fala.core.cards import CARDS
from fala.core.database import get_db
from fala.core.models import Item, TimelineEvent
from fala.core.report import build_report
from fala.core.report_export import render_csv, render_html
from fala.core.system_info import collect_system_info
from fala.i18n import resolve_lang, t

from . import jobs
from .schemas import (
    CardOut,
    CpuOut,
    DuplicatesStateOut,
    ItemOut,
    ProcessOut,
    ReportOut,
    ScanStartedOut,
    ScanStateOut,
    StatusOut,
    SystemInfoOut,
    TimelineEventOut,
)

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
    large: int | None = None,
) -> list[ItemOut]:
    """List the items of the last scan, biggest first.
    Liste les éléments du dernier scan, du plus gros au plus petit.
    """
    query = select(Item)
    if category:
        query = query.where(Item.category == category)
    if q:
        query = query.where(Item.name.ilike(f"%{q}%"))
    if large:
        query = query.where(Item.size >= large * 1024 * 1024)
    return db.scalars(query.order_by(Item.size.desc()).limit(500)).all()


@router.get("/cards", response_model=dict[str, CardOut])
def cards(request: Request) -> dict[str, CardOut]:
    """Give every card in the language of the page, by key.
    Donne toutes les fiches dans la langue de la page, par clé.
    """
    lang = resolve_lang(request.headers.get("x-fala-lang"))
    return {
        key: CardOut(risk=card.risk, commands=card.commands, **vars(card.text(lang)))
        for key, card in CARDS.items()
    }


@router.get("/timeline", response_model=list[TimelineEventOut])
def timeline(db: DbSession) -> list[TimelineEventOut]:
    """List recent package actions from the last scan."""
    query = select(TimelineEvent).order_by(TimelineEvent.occurred_at.desc()).limit(500)
    return db.scalars(query).all()


@router.get("/report", response_model=ReportOut)
def report(db: DbSession) -> ReportOut:
    """Return the summary of the last scan."""
    result = build_report(db)
    return ReportOut(
        total_items=result.total_items,
        total_size=result.total_size,
        sources=[
            {
                "source": source.source,
                "count": source.count,
                "size": source.size,
            }
            for source in result.sources
        ],
        largest=result.largest,
        timeline_count=result.timeline_count,
    )


@router.get("/report.html", response_class=HTMLResponse)
def report_html(db: DbSession, request: Request) -> HTMLResponse:
    """Return the last report as safe local HTML."""
    return HTMLResponse(
        render_html(build_report(db), resolve_lang(request.headers.get("x-fala-lang")))
    )


@router.get("/report.csv", response_class=PlainTextResponse)
def report_csv(db: DbSession, request: Request) -> PlainTextResponse:
    """Return the last report as semicolon-separated CSV."""
    return PlainTextResponse(
        render_csv(build_report(db), resolve_lang(request.headers.get("x-fala-lang"))),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=fala-report.csv"},
    )


@router.post("/duplicates", response_model=ScanStartedOut)
def start_duplicates() -> ScanStartedOut:
    """Start a search for identical files in the background.
    Lance une recherche de fichiers identiques en tâche de fond.
    """
    return ScanStartedOut(job_id=jobs.start_duplicates())


@router.get("/duplicates/{job_id}", response_model=DuplicatesStateOut)
def duplicates_state(job_id: str, request: Request) -> DuplicatesStateOut:
    """Give the state of a search, with its result once done.
    Donne l'état d'une recherche, avec son résultat à la fin.
    """
    if job_id not in jobs.JOBS:
        lang = resolve_lang(request.headers.get("x-fala-lang"))
        raise HTTPException(404, t("error.duplicates_unknown", lang))
    return DuplicatesStateOut(**jobs.JOBS[job_id])


@router.get("/system", response_model=SystemInfoOut)
def system_info(db: DbSession) -> SystemInfoOut:
    """Return local facts for the audit header."""
    facts = collect_system_info()
    trash = list(db.scalars(select(Item).where(Item.source == "trash")).all())
    return SystemInfoOut(
        **facts,
        trash_size=sum(item.size or 0 for item in trash),
        trash_count=len(trash),
    )


def _cpu_report() -> CpuOut:
    """Build a safe, read-only CPU report.
    Construit un rapport CPU sûr et en lecture seule.
    """
    from fala.core import cooling

    hogs = cooling.top_processes(10, interval=0.2)
    visible = [hog for hog in hogs if not cooling.is_protected(hog.proc)]
    return CpuOut(
        temperature=cooling.cpu_temperature(),
        processes=[
            ProcessOut(pid=hog.pid, name=hog.name, cpu=hog.cpu) for hog in visible
        ],
        protected=len(hogs) - len(visible),
    )


@router.get("/cpu", response_model=CpuOut)
def cpu() -> CpuOut:
    """Show CPU usage without changing any process.
    Affiche l'usage CPU sans modifier de processus.
    """
    return _cpu_report()


@router.get("/cool", response_model=CpuOut)
def cool() -> CpuOut:
    """Prepare a safe cooling report; never act automatically.
    Prépare un rapport de refroidissement sûr ; n'agit jamais automatiquement.
    """
    return _cpu_report()
