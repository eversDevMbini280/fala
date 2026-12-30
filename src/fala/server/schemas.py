"""JSON returned by the API.
JSON renvoyé par l'API.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class StatusOut(BaseModel):
    """Server identity and version.
    Identité et version du serveur.
    """

    app: str
    version: str


class ItemOut(BaseModel):
    """One item, with only the fields the page needs.
    Un élément, avec seulement les champs dont la page a besoin.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    path: str
    size: int | None
    source: str
    category: str
    risk: str
    version: str | None
    origin: str | None
    installed_at: datetime | None
    details: str | None
    card: str | None


class CardOut(BaseModel):
    """One card, in the language of the page.
    Une fiche, dans la langue de la page.
    """

    risk: str
    title: str
    what: str
    without: str
    check: str
    commands: list[str]


class ScanStartedOut(BaseModel):
    """Identifier of the scan just started.
    Identifiant du scan qui vient de démarrer.
    """

    job_id: str


class ScanStateOut(BaseModel):
    """Where the scan stands: running, done or error.
    Où en est le scan : running, done ou error.
    """

    status: str
    found: int | None = None
    message: str | None = None


class TimelineEventOut(BaseModel):
    """One historical event returned by the API.
    Un événement historique renvoyé par l'API.
    """

    occurred_at: datetime
    action: str
    source: str
    package: str
    old_version: str
    new_version: str


class SourceSummaryOut(BaseModel):
    """One source in the scan summary."""

    source: str
    count: int
    size: int


class ReportOut(BaseModel):
    """Main facts of the last scan."""

    total_items: int
    total_size: int
    sources: list[SourceSummaryOut]
    largest: list[ItemOut]
    timeline_count: int
    risks: dict[str, int]


class DuplicateGroupOut(BaseModel):
    """Files that hold exactly the same bytes.
    Fichiers qui contiennent exactement les mêmes octets.
    """

    model_config = ConfigDict(from_attributes=True)

    size: int
    paths: list[str]


class DuplicatesStateOut(BaseModel):
    """Where the search stands, then its result.
    Où en est la recherche, puis son résultat.
    """

    status: str
    message: str | None = None
    found: int = 0
    wasted: int = 0
    groups: list[DuplicateGroupOut] = []


class SystemInfoOut(BaseModel):
    """Facts displayed in the audit header."""

    system: str
    generated_at: datetime
    installed_at: datetime | None
    disk_total: int
    disk_used: int
    disk_free: int
    scanned_at: datetime | None


class ProcessOut(BaseModel):
    """One process shown by the CPU tools.
    Un processus affiché par les outils CPU.
    """

    pid: int
    name: str
    cpu: float
    started: float
    state: Literal["protected", "paused", "slowed", "normal"]


class ProcessChildrenOut(BaseModel):
    """Programs that may close with a process.
    Programmes qui peuvent se fermer avec un processus.
    """

    closes_with: list[str]


class ProcessActionIn(BaseModel):
    """What the user asks for, on which process.
    Ce que l'utilisateur demande, et sur quel processus.
    """

    started: float
    action: Literal["slow", "pause", "resume", "close"]


class ProcessActionOut(BaseModel):
    """The action that was done.
    L'action qui a été faite.
    """

    pid: int
    action: str


class CpuOut(BaseModel):
    """Temperature and processes using the CPU.
    Température et processus qui utilisent le CPU.
    """

    temperature: float | None
    processes: list[ProcessOut]
