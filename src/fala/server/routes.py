"""API routes, mounted under /api.
Routes de l'API, montées sous /api.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated

import psutil
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from fala import app_version
from fala.core import cooling
from fala.core.cards import CARDS
from fala.core.database import get_db
from fala.core.models import Item, Scan, TimelineEvent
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
    ProcessActionIn,
    ProcessActionOut,
    ProcessChildrenOut,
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
    return StatusOut(app="fala", version=app_version())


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
    source: str | None = None,
    risk: str | None = None,
) -> list[ItemOut]:
    """List the items of the last scan, biggest first.
    Liste les éléments du dernier scan, du plus gros au plus petit.
    """
    query = select(Item)
    if category:
        query = query.where(Item.category == category)
    if source:
        query = query.where(Item.source == source)
    if risk:
        query = query.where(Item.risk == risk)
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
        risks=result.risks,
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
def start_duplicates(
    min_size: Annotated[float, Query(ge=0, allow_inf_nan=False)] = 1,
) -> ScanStartedOut:
    """Start a search for identical files in the background.
    Lance une recherche de fichiers identiques en tâche de fond.
    """
    return ScanStartedOut(job_id=jobs.start_duplicates(min_size))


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
    """Return the disk space and the date of the last scan.
    Renvoie la place sur le disque et la date du dernier scan.
    """
    return SystemInfoOut(
        **collect_system_info(), scanned_at=db.scalar(select(Scan.created_at))
    )


def _browser(request: Request) -> set[int]:
    """Find the browser that shows the page, to protect it.
    Trouve le navigateur qui affiche la page, pour le protéger.
    """
    client, server = request.scope.get("client"), request.scope.get("server")
    if not client or not server:
        return set()
    return cooling.browser_pids(tuple(client), tuple(server))


def _state(proc: psutil.Process, browser: set[int]) -> str:
    """Say what the page may offer for this process.
    Dit ce que la page peut proposer pour ce processus.
    """
    if cooling.is_protected(proc, browser):
        return "protected"
    if cooling.is_paused(proc):
        return "paused"
    return "slowed" if cooling.is_slowed(proc) else "normal"


@router.get("/cpu", response_model=CpuOut)
def cpu(request: Request, count: Annotated[int, Query(ge=1, le=50)] = 10) -> CpuOut:
    """Show the processes that use the CPU, and those left on pause.
    Montre les processus qui utilisent le CPU, et ceux laissés en pause.
    """
    browser = _browser(request)
    hogs = {hog.pid: hog for hog in cooling.top_processes(count, interval=0.5)}
    for hog in cooling.paused_processes():
        hogs.setdefault(hog.pid, hog)
    processes = []
    for hog in hogs.values():
        try:
            started = hog.proc.create_time()
        except psutil.Error:
            continue  # fermé entre-temps
        processes.append(
            ProcessOut(
                pid=hog.pid,
                name=hog.name,
                cpu=hog.cpu,
                started=started,
                state=_state(hog.proc, browser),
            )
        )
    return CpuOut(temperature=cooling.cpu_temperature(), processes=processes)


@contextmanager
def _process_errors(request: Request) -> Iterator[None]:
    """Turn a refused process into a clear answer.
    Transforme un processus refusé en réponse claire.
    """
    lang = resolve_lang(request.headers.get("x-fala-lang"))
    try:
        yield
    except psutil.NoSuchProcess as exc:
        raise HTTPException(404, t("error.process_gone", lang)) from exc
    except PermissionError as exc:
        raise HTTPException(403, t("error.process_protected", lang)) from exc
    except psutil.Error as exc:
        raise HTTPException(403, t("error.process_refused", lang)) from exc


@router.get("/processes/{pid}/children", response_model=ProcessChildrenOut)
def process_children(pid: int, started: float, request: Request) -> ProcessChildrenOut:
    """Name what may close with a process, read just before the user agrees.
    Nomme ce qui peut se fermer avec un processus, lu juste avant l'accord.
    """
    with _process_errors(request):
        return ProcessChildrenOut(
            closes_with=cooling.closes_with(cooling.find(pid, started))
        )


@router.post("/processes/{pid}", response_model=ProcessActionOut)
def act_on_process(
    pid: int, asked: ProcessActionIn, request: Request
) -> ProcessActionOut:
    """Slow down, pause, resume or close the process the user chose.
    Ralentit, met en pause, relance ou ferme le processus choisi.
    """
    with _process_errors(request):
        cooling.act(pid, asked.started, asked.action, _browser(request))
    return ProcessActionOut(pid=pid, action=asked.action)
