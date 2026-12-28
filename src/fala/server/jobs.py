"""Run long tasks in the background so the page never waits.
Lance les tâches longues en arrière-plan pour que la page n'attende jamais.
"""

import threading
import uuid
from collections.abc import Callable
from pathlib import Path

from fala.core.duplicates import MEGABYTE, find_duplicates
from fala.core.scan_service import run_scan, run_timeline
from fala.core.storage import save_scan

JOBS: dict[str, dict] = {}
MAX_GROUPS = 100


def start_scan() -> str:
    """Start a scan in a thread and return its identifier.
    Lance un scan dans un thread et renvoie son identifiant.
    """
    return _start(_scan)


def start_duplicates(min_size: float) -> str:
    """Start a search for identical files and return its identifier.
    Lance une recherche de fichiers identiques et renvoie son identifiant.
    """
    return _start(lambda: _duplicates(min_size))


def _start(task: Callable[[], dict]) -> str:
    """Run one task in a thread and return its identifier.
    Lance une tâche dans un thread et renvoie son identifiant.
    """
    job_id = uuid.uuid4().hex[:8]
    JOBS[job_id] = {"status": "running"}
    threading.Thread(target=_work, args=(job_id, task), daemon=True).start()
    return job_id


def _work(job_id: str, task: Callable[[], dict]) -> None:
    """Run the task and keep its state in JOBS.
    Lance la tâche et garde son état dans JOBS.
    """
    try:
        JOBS[job_id] = {"status": "done", **task()}
    except Exception as exc:  # noqa: BLE001 — un thread ne meurt pas en silence
        JOBS[job_id] = {"status": "error", "message": str(exc)}


def _scan() -> dict:
    """Scan the machine and store the result.
    Analyse la machine et enregistre le résultat.
    """
    found = run_scan()
    save_scan(found, run_timeline())
    return {"found": len(found)}


def _duplicates(min_size: float) -> dict:
    """Search the home folder and keep the groups that waste the most.
    Cherche dans le dossier personnel et garde les groupes les plus lourds.
    """
    groups = find_duplicates(Path.home(), int(min_size * MEGABYTE))
    return {
        "found": len(groups),
        "wasted": sum(group.wasted for group in groups),
        "groups": groups[:MAX_GROUPS],
    }
