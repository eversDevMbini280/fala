---
name: fala-errors-i18n
description: Utiliser pour toute erreur, tout code de statut HTTP, tout message affiché à l'utilisateur et tout choix de langue dans Fala. Impose des erreurs claires (statut, nom anglais, explication) en français et en anglais seulement.
---

# Erreurs claires et langues (français / anglais)

## Format d'une erreur
Statut, puis nom en anglais, puis explication dans la langue de l'utilisateur :

    401 Unauthorized : Jeton invalide. Relance `fala serve` pour en obtenir un nouveau.
    401 Unauthorized : Invalid token. Run `fala serve` again to get a new one.

- Le statut vient de `http.HTTPStatus` (bibliothèque standard) : `HTTPStatus.UNAUTHORIZED.phrase`
  donne toujours le nom anglais ("Unauthorized"). Il ne se traduit jamais.
- L'explication dit ce qui s'est passé ET quoi faire, en une ou deux phrases.
- Jamais de trace de pile, de chemin interne ni de secret montrés à l'utilisateur.
- Réponse JSON de l'API : `{"status": 401, "error": "Unauthorized", "message": "..."}`.
- Choisis le bon statut : 400 requête mal formée, 401 pas de jeton valide, 403 refusé,
  404 introuvable, 409 conflit, 422 données invalides, 500 erreur interne (message général, détail dans les logs).

## Langues : français et anglais seulement
- Ordre de choix : option `--lang fr|en`, puis variable `FALA_LANG`, puis langue du système,
  sinon anglais. Côté web : en-tête `X-Fala-Lang`, sinon `Accept-Language`.
- Aucune autre langue sans ma demande explicite.
- Chaque message existe dans les deux langues. Un test vérifie que les clés sont identiques.
- Les identifiants du code restent en anglais.

## Les deux fichiers (à plat, dans src/fala/)
`src/fala/errors.py`
```python
"""Erreur commune à Fala : un statut HTTP et une clé de message."""
from http import HTTPStatus


class FalaError(Exception):
    """Erreur que l'on peut montrer à l'utilisateur, dans sa langue."""

    def __init__(self, status: HTTPStatus, key: str, **details: object) -> None:
        super().__init__(key)
        self.status = status
        self.key = key
        self.details = details

    @property
    def name(self) -> str:
        """Nom anglais du statut, par exemple « Unauthorized »."""
        return self.status.phrase
```

`src/fala/i18n.py`
```python
"""Langues de Fala : français et anglais seulement."""
import locale
import os

SUPPORTED = ("fr", "en")
DEFAULT = "en"

MESSAGES: dict[str, dict[str, str]] = {
    "invalid_token": {
        "fr": "Jeton invalide. Relance `fala serve` pour en obtenir un nouveau.",
        "en": "Invalid token. Run `fala serve` again to get a new one.",
    },
    "host_refused": {
        "fr": "Hôte refusé. Fala n'accepte que 127.0.0.1 et localhost.",
        "en": "Host refused. Fala only accepts 127.0.0.1 and localhost.",
    },
}


def pick_language(asked: str | None = None) -> str:
    """Choisit la langue : demande explicite, puis FALA_LANG, puis le système."""
    for candidate in (asked, os.environ.get("FALA_LANG"), locale.getlocale()[0]):
        code = (candidate or "")[:2].lower()
        if code in SUPPORTED:
            return code
    return DEFAULT


def from_accept_language(header: str | None) -> str:
    """Lit l'en-tête HTTP Accept-Language, par exemple « fr-FR,fr;q=0.9,en;q=0.8 »."""
    for part in (header or "").split(","):
        code = part.strip()[:2].lower()
        if code in SUPPORTED:
            return code
    return DEFAULT


def t(key: str, lang: str, **details: object) -> str:
    """Renvoie le message de cette clé dans cette langue."""
    return MESSAGES[key][lang].format(**details)
```

## Dans le serveur (server/main.py)
```python
@app.exception_handler(FalaError)
async def handle_fala_error(request: Request, exc: FalaError) -> JSONResponse:
    asked = request.headers.get("x-fala-lang")
    lang = pick_language(asked) if asked else from_accept_language(
        request.headers.get("accept-language")
    )
    return JSONResponse(
        status_code=exc.status,
        content={
            "status": int(exc.status),
            "error": exc.name,
            "message": t(exc.key, lang, **exc.details),
        },
    )
```
Ajoute aussi un gestionnaire pour les erreurs de validation (422) et un pour toute erreur
imprévue (500, message général, détail seulement dans les logs).

## Dans le terminal (cli/main.py)
```python
def show_error(console: Console, err: FalaError, lang: str) -> None:
    """Affiche : 401 Unauthorized : explication."""
    console.print(f"[red]{int(err.status)} {err.name}[/red] : {t(err.key, lang, **err.details)}")
```
Les commandes attrapent `FalaError`, appellent `show_error`, puis `raise typer.Exit(code=1)`.

## Façon de travailler
Avant d'ajouter une erreur : propose la clé, le statut, et les deux messages (fr et en). Attends le "oui".
