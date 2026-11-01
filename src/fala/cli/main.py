"""Terminal commands: fala, fala scan, fala serve (and the waka shortcut).
Commandes du terminal : fala, fala scan, fala serve (et le raccourci waka).
"""

from __future__ import annotations

import threading
import webbrowser
from typing import TYPE_CHECKING

import typer
from rich.console import Console
from rich.table import Table

from fala.i18n import resolve_lang, t

if TYPE_CHECKING:
    from fala.core.models import Item

app = typer.Typer(help="Fala : comprends ton disque avant de le nettoyer.")
console = Console()

_chosen = {"lang": "en"}


def set_lang(lang: str) -> None:
    """Remember the language chosen for this run.
    Retient la langue choisie pour cette exécution.
    """
    _chosen["lang"] = lang


def get_lang() -> str:
    """Give the language chosen for this run.
    Donne la langue choisie pour cette exécution.
    """
    return _chosen["lang"]


def show_items(items: list[Item]) -> None:
    """Print items as a table, biggest size last column.
    Affiche les éléments en tableau, la taille en dernière colonne.
    """
    lang = get_lang()
    table = Table(
        t("cli.scan.name", lang),
        t("cli.scan.source", lang),
        t("cli.scan.category", lang),
        t("cli.scan.size", lang),
    )
    for item in items:
        table.add_row(
            item.name,
            item.source,
            item.category,
            f"{(item.size or 0) // 1024:,}",
        )
    console.print(table)


@app.callback(invoke_without_command=True)
def home(
    ctx: typer.Context,
    lang: str = typer.Option(None, "--lang", help="fr ou en / fr or en"),
) -> None:
    """Show the welcome screen when `fala` is typed alone.
    Affiche l'accueil quand on tape juste `fala`.
    """
    set_lang(resolve_lang(lang))
    if ctx.invoked_subcommand is None:
        console.print(f"[bold]Fala[/bold] : {t('cli.tagline', get_lang())}")
        console.print(t("cli.hint", get_lang()))


@app.command()
def scan() -> None:
    """Full read-only scan, stored for search and find.
    Analyse complète, en lecture seule, enregistrée pour search et find.
    """
    from fala.core.scan_service import run_scan
    from fala.core.storage import save_scan

    with console.status(t("cli.scan.running", get_lang())):
        items = run_scan()
        save_scan(items)
    items.sort(key=lambda item: item.size or 0, reverse=True)
    show_items(items[:15])
    console.print(t("cli.scan.done", get_lang(), count=len(items)))


@app.command()
def search(
    text: str,
    limit: int = typer.Option(20, help="Nombre de résultats / number of results"),
) -> None:
    """Look for an item by name in the last scan.
    Cherche un élément par son nom dans le dernier scan.
    """
    from sqlalchemy import select

    from fala.core.database import SessionLocal
    from fala.core.models import Item, create_tables

    create_tables()
    query = select(Item).where(Item.name.ilike(f"%{text}%"))
    with SessionLocal() as db:
        rows = db.scalars(query.order_by(Item.size.desc()).limit(limit)).all()
    show_items(rows)
    console.print(t("cli.results", get_lang(), count=len(rows)))
    if not rows:
        console.print(t("cli.search.empty", get_lang()))


@app.command()
def find(
    large: int | None = typer.Option(
        None, help="Taille minimale en Mo / min size in MB"
    ),
    category: str | None = typer.Option(None, help="application, perso..."),
    limit: int = typer.Option(20, help="Nombre de résultats / number of results"),
) -> None:
    """List items of the last scan that match a filter.
    Liste les éléments du dernier scan qui correspondent à un filtre.
    """
    from sqlalchemy import select

    from fala.core.database import SessionLocal
    from fala.core.models import Item, create_tables

    create_tables()
    query = select(Item)
    if large:
        query = query.where(Item.size >= large * 1024 * 1024)
    if category:
        query = query.where(Item.category == category)
    with SessionLocal() as db:
        rows = db.scalars(query.order_by(Item.size.desc()).limit(limit)).all()
    show_items(rows)
    console.print(t("cli.results", get_lang(), count=len(rows)))


@app.command()
def serve(
    port: int = typer.Option(8765, help="Port local / local port"),
    open_browser: bool = typer.Option(
        True, "--open/--no-open", help="Ouvrir le navigateur / open the browser"
    ),
) -> None:
    """Start the local server and print its URL.
    Lance le serveur local et affiche l'URL.
    """
    import uvicorn

    from fala.server.security import TOKEN

    url = f"http://127.0.0.1:{port}/?token={TOKEN}"
    console.print(
        f"{t('cli.serve.interface', get_lang())}[link={url}]{url}[/link]",
        soft_wrap=True,
    )
    console.print(t("cli.serve.stop", get_lang()))
    if open_browser:
        threading.Timer(1.0, webbrowser.open, args=[url]).start()
    uvicorn.run(
        "fala.server.main:app", host="127.0.0.1", port=port, log_level="warning"
    )


@app.command()
def top(count: int = typer.Option(10, help="Nombre de processus / processes")) -> None:
    """Show the processes that use the most CPU.
    Montre les processus qui consomment le plus de processeur.
    """
    from fala.core import cooling

    lang = get_lang()
    temperature = cooling.cpu_temperature()
    value = f"{temperature:.0f} °C" if temperature else t("cli.top.unknown", lang)
    console.print(t("cli.top.temperature", lang, value=value))
    table = Table(
        t("cli.top.cpu", lang),
        t("cli.top.pid", lang),
        t("cli.top.process", lang),
    )
    for hog in cooling.top_processes(count):
        table.add_row(f"{hog.cpu:.0f}", str(hog.pid), hog.name)
    console.print(table)


@app.command()
def cool(
    threshold: int = typer.Option(20, help="Seuil CPU en % / CPU threshold"),
) -> None:
    """Offer to calm the processes that heat the PC.
    Propose de calmer les processus qui font chauffer le PC.
    """
    import psutil
    from rich.markup import escape

    from fala.core import cooling

    lang = get_lang()
    hogs = cooling.top_processes(10)
    culprits = [
        hog
        for hog in hogs
        if hog.cpu >= threshold and not cooling.is_protected(hog.proc)
    ]
    if not culprits:
        console.print(t("cli.cool.no_culprit", lang))
        console.print(t("cli.cool.hardware", lang))
        return
    for hog in culprits:
        console.print(
            t(
                "cli.cool.choice",
                lang,
                name=escape(hog.name),
                pid=hog.pid,
                cpu=f"{hog.cpu:.0f}",
            )
        )
        choice = typer.prompt("", default="i")
        try:
            if choice == "b":
                cooling.lower_priority(hog.proc)
            elif choice == "p":
                cooling.pause(hog.proc)
            elif choice == "f" and typer.confirm(t("cli.cool.confirm_close", lang)):
                cooling.close(hog.proc)
        except psutil.Error as exc:
            console.print(t("cli.cool.failed", lang, error=exc))


def waka() -> None:
    """Shortcut: same as `fala serve`.
    Raccourci : équivaut à `fala serve`.
    """
    typer.run(serve)
