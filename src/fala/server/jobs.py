"""Run scans in the background so the page never waits.
Lance les scans en tâche de fond pour que la page n'attende jamais.
"""

import threading
import uuid

from fala.core.scan_service import run_scan, run_timeline
from fala.core.storage import save_scan

JOBS: dict[str, dict] = {}


def start_scan() -> str:
    """Start a scan in a thread and return its identifier.
    Lance un scan dans un thread et renvoie son identifiant.
    """
    job_id = uuid.uuid4().hex[:8]
    JOBS[job_id] = {"status": "running"}
    threading.Thread(target=_work, args=(job_id,), daemon=True).start()
    return job_id


def _work(job_id: str) -> None:
    """Run the scan and keep its state in JOBS.
    Lance le scan et garde son état dans JOBS.
    """
    try:
        found = run_scan()
        save_scan(found, run_timeline())
        JOBS[job_id] = {"status": "done", "found": len(found)}
    except Exception as exc:  # noqa: BLE001 — un thread ne meurt pas en silence
        JOBS[job_id] = {"status": "error", "message": str(exc)}
