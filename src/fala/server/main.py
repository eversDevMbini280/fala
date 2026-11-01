"""Assemble the FastAPI application.
Assemble l'application FastAPI.
"""

from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles

from fala.core import models

from .routes import router
from .security import verify_token

models.create_tables()

app = FastAPI(title="Fala", docs_url=None, redoc_url=None, openapi_url=None)
app.include_router(router, prefix="/api", dependencies=[Depends(verify_token)])

WEB = Path(__file__).parent.parent / "web"
app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
