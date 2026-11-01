"""Terminal commands: fala, fala scan, fala serve (and the waka shortcut).
Commandes du terminal : fala, fala scan, fala serve (et le raccourci waka).
"""

import threading
import webbrowser

import typer
from rich.console import Console
from rich.table import Table

from fala.i18n import resolve_lang, t

app = typer.Typer(help="Fala : comprends ton disque avant de le nettoyer.")
console = Console()


@app.callback(invoke_without_command=True)
def home(
    ctx: typer.Context,
    lang: str = typer.Option(None, "--lang", help="fr ou en / fr or en"),
) -> None:
    """Show the welcome screen when `fala` is typed alone.
    Affiche l'accueil quand on tape juste `fala`.
    """
    ctx.obj = resolve_lang(lang)
    if ctx.invoked_subcommand is None:
        console.print(f"[bold]Fala[/bold] : {t('cli.tagline', ctx.obj)}")
        console.print(t("cli.hint", ctx.obj))


@app.command()
def scan(ctx: typer.Context) -> None:
    """Full read-only scan, printed as a table.
    Analyse complète, en lecture seule, affichée en tableau.
    """
    from fala.core.scan_service import run_scan

    with console.status(t("cli.scan.running", ctx.obj)):
        items = run_scan()
    items.sort(key=lambda item: item.size or 0, reverse=True)
    table = Table(
        t("cli.scan.name", ctx.obj),
        t("cli.scan.source", ctx.obj),
        t("cli.scan.size", ctx.obj),
    )
    for item in items[:15]:
        table.add_row(item.name, item.source, f"{(item.size or 0) // 1024:,}")
    console.print(table)
    console.print(t("cli.scan.done", ctx.obj, count=len(items)))


@app.command()
def serve(
    ctx: typer.Context,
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
        f"{t('cli.serve.interface', ctx.obj)}[link={url}]{url}[/link]", soft_wrap=True
    )
    console.print(t("cli.serve.stop", ctx.obj))
    if open_browser:
        threading.Timer(1.0, webbrowser.open, args=[url]).start()
    uvicorn.run(
        "fala.server.main:app", host="127.0.0.1", port=port, log_level="warning"
    )


def waka() -> None:
    """Shortcut: same as `fala serve`.
    Raccourci : équivaut à `fala serve`.
    """
    typer.run(serve)
