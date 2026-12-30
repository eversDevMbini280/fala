"""Assemble the FastAPI application.
Assemble l'application FastAPI.
"""

from pathlib import Path

from fastapi import Depends, FastAPI, Request, Response
from fastapi.staticfiles import StaticFiles

from fala.core import models

from .routes import router
from .security import verify_token

models.create_tables()

app = FastAPI(title="Fala", docs_url=None, redoc_url=None, openapi_url=None)
app.include_router(router, prefix="/api", dependencies=[Depends(verify_token)])


@app.middleware("http")
async def add_safety_headers(request: Request, call_next) -> Response:
    """Keep other sites from framing the page or adding scripts to it.
    Empêche un autre site d'encadrer la page ou d'y ajouter des scripts.

    A hidden frame could make the user click on "Close" without knowing.
    Un cadre caché pourrait faire cliquer sur « Fermer » sans le savoir.
    """
    response = await call_next(request)
    policy = "default-src 'self'; frame-ancestors 'none'"
    response.headers["Content-Security-Policy"] = policy
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


WEB = Path(__file__).parent.parent / "web"
app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
