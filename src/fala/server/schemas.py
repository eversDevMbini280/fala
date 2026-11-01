"""JSON returned by the API.
JSON renvoyé par l'API.
"""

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
