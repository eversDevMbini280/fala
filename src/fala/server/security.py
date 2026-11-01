"""Local safety: host, origin and token checks.
Sécurité locale : contrôle de l'hôte, de l'origine et du jeton.
"""

import secrets
from typing import Annotated
from urllib.parse import urlparse

from fastapi import Header, HTTPException, Request

from fala.i18n import resolve_lang, t

TOKEN = secrets.token_urlsafe(24)  # nouveau à chaque lancement
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}


def _request_lang(request: Request) -> str:
    """Read the language the page asks for.
    Lit la langue demandée par la page.
    """
    return resolve_lang(request.headers.get("x-fala-lang"))


def verify_token(
    request: Request,
    x_fala_token: Annotated[str | None, Header()] = None,
) -> None:
    """Refuse any call that isn't local or carries a wrong token.
    Refuse tout appel qui n'est pas local ou qui porte un mauvais jeton.
    """
    lang = _request_lang(request)
    host = request.headers.get("host", "").split(":")[0]
    if host not in ALLOWED_HOSTS:
        raise HTTPException(403, t("error.host", lang))
    origin = request.headers.get("origin")
    if origin and urlparse(origin).hostname not in ALLOWED_HOSTS:
        raise HTTPException(403, t("error.origin", lang))
    valid = x_fala_token and secrets.compare_digest(
        x_fala_token.encode(), TOKEN.encode()
    )
    if not valid:
        raise HTTPException(401, t("error.token", lang))
