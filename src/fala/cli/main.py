"""Terminal commands: fala, fala scan, fala serve (and the waka shortcut).
Commandes du terminal : fala, fala scan, fala serve (et le raccourci waka).
"""

from __future__ import annotations

import shlex
import threading
import webbrowser
from importlib.metadata import PackageNotFoundError, version
from typing import TYPE_CHECKING

import typer
from rich.console import Console
from rich.table import Column, Table
from rich.text import Text

from fala.cli.banner import MUTED, print_banner
from fala.core.cards import CARDS, GREEN, ORANGE, RED, UNKNOWN, card_key, risk_of
from fala.i18n import MESSAGES, resolve_lang, source_name, t
from fala.scanners.base import UNIDENTIFIED

if TYPE_CHECKING:
    import psutil

    from fala.core.models import Item

# --help is read before the language is chosen, so it shows both.
# --help est lu avant le choix de la langue : il montre les deux.
app = typer.Typer(help="Fala: " + " / ".join(MESSAGES["cli.tagline"].values()))
console = Console()

_chosen = {"lang": "en"}

RISK_COLORS = {GREEN: "#34d399", ORANGE: "#fbbf24", RED: "#f87171", UNKNOWN: MUTED}

MENU = (
    ("1", "scan", "cli.menu.scan"),
    ("2", "search", "cli.menu.search"),
    ("3", "find", "cli.menu.find"),
    ("4", "top", "cli.menu.top"),
    ("5", "cool", "cli.menu.cool"),
    ("6", "serve", "cli.menu.serve"),
    ("7", "report", "cli.menu.report"),
    ("8", "duplicates", "cli.menu.duplicates"),
)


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


def app_version() -> str:
    """Version of the installed package, or the source default.
    Version du paquet installé, ou celle du code source.
    """
    try:
        return version("le-fala")
    except PackageNotFoundError:
        return "0.1.0"


def show_items(items: list[Item]) -> None:
    """Print items as a table, with their size and risk.
    Affiche les éléments en tableau, avec leur taille et leur risque.
    """
    lang = get_lang()
    table = Table(
        Column(t("cli.scan.name", lang), min_width=22, overflow="fold"),
        t("cli.scan.source", lang),
        Column(t("cli.scan.category", lang), overflow="fold"),
        t("cli.scan.size", lang),
        Column(t("cli.scan.risk", lang), no_wrap=True),
    )
    for item in items:
        unknown = item.source == UNIDENTIFIED
        # Text, not str: a file name may contain rich markup such as [red].
        # Text et non str : un nom de fichier peut contenir une balise comme [red].
        table.add_row(
            Text(source_name(item.name, lang) if unknown else item.name),
            "—" if unknown else source_name(item.source, lang),
            "—" if unknown else item.category,
            f"{(item.size or 0) // 1024:,}",
            risk_badge(risk_of(card_key(item)), lang),
        )
    console.print(table)


def risk_badge(risk: str, lang: str) -> Text:
    """Show a risk with a colored dot and a word, never color alone.
    Montre un risque avec une pastille et un mot, jamais la couleur seule.
    """
    return Text(f"● {t(f'risk.{risk}', lang)}", style=RISK_COLORS[risk])


def show_cards(items: list[Item], limit: int = 3) -> None:
    """Print the cards of these items, each card once.
    Affiche les fiches de ces éléments, chaque fiche une seule fois.
    """
    lang = get_lang()
    keys = dict.fromkeys(key for item in items if (key := card_key(item)))
    for key in list(keys)[:limit]:
        card = CARDS[key]
        text = card.text(lang)
        console.print()
        console.print(Text(f"{text.title}  ", style="bold"), end="")
        console.print(risk_badge(card.risk, lang))
        console.print(f"  {text.what}")
        console.print(f"  [bold]{t('cli.card.without', lang)}[/bold]{text.without}")
        console.print(f"  [bold]{t('cli.card.check', lang)}[/bold]{text.check}")
        if card.commands:
            console.print(f"  [bold]{t('cli.card.commands', lang)}[/bold]")
        for command in card.commands:
            console.print(Text(f"    {command}", style="cyan"))


def run_scan() -> None:
    """Scan the machine and store the result.
    Analyse la machine et enregistre le résultat.
    """
    from fala.core.scan_service import run_scan as scan_machine
    from fala.core.scan_service import run_timeline
    from fala.core.storage import save_scan

    with console.status(t("cli.scan.running", get_lang())):
        items = scan_machine()
        save_scan(items, run_timeline())
    items.sort(key=lambda item: item.size or 0, reverse=True)
    show_items(items[:15])
    console.print(t("cli.scan.done", get_lang(), count=len(items)))
    console.print(t("cli.scan.hint", get_lang()))


def run_search(text: str, limit: int = 20) -> None:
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
    show_cards(rows)
    if not rows:
        console.print(t("cli.search.empty", get_lang()))


def run_find(
    large: int | None = None, category: str | None = None, limit: int = 20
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


def run_top(count: int = 10) -> None:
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


def _confirm_close(proc: psutil.Process, lang: str) -> bool:
    """Say what may close with this process, then ask.
    Dit ce qui peut se fermer avec ce processus, puis demande.
    """
    from rich.markup import escape

    from fala.core.cooling import closes_with

    if names := closes_with(proc):
        text = t("cli.cool.closes_with", lang, names=escape(", ".join(names)))
        console.print(text)
    return typer.confirm(t("cli.cool.confirm_close", lang))


def run_cool(threshold: int = 20) -> None:
    """Offer to calm the processes that heat the PC.
    Propose de calmer les processus qui font chauffer le PC.
    """
    import psutil
    from rich.markup import escape

    from fala.core import cooling

    lang = get_lang()
    for hog in cooling.paused_processes():
        console.print(t("cli.cool.paused", lang, name=escape(hog.name), pid=hog.pid))
        if typer.prompt("", default="i") == "r":
            try:
                cooling.resume(hog.proc)
            except psutil.Error as exc:
                console.print(t("cli.cool.failed", lang, error=exc))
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
            elif choice == "f" and _confirm_close(hog.proc, lang):
                cooling.close(hog.proc)
        except psutil.Error as exc:
            console.print(t("cli.cool.failed", lang, error=exc))


def run_report() -> None:
    """Print the summary of the last scan.
    Affiche le résumé du dernier scan.
    """
    from fala.core.database import SessionLocal
    from fala.core.models import create_tables
    from fala.core.report import build_report

    lang = get_lang()
    create_tables()
    with SessionLocal() as db:
        report = build_report(db)
    size = f"{report.total_size:,}"
    console.print(t("report.total", lang, count=report.total_items, size=size))
    table = Table(
        t("cli.scan.source", lang), t("report.items", lang), t("report.bytes", lang)
    )
    for source in report.sources:
        name = source_name(source.source, lang)
        table.add_row(name, str(source.count), f"{source.size:,}")
    console.print(table)


def run_duplicates(min_size: float = 1, limit: int = 20) -> None:
    """Show files with identical content; nothing is deleted.
    Montre les fichiers au contenu identique ; rien n'est supprimé.
    """
    from pathlib import Path

    from fala.core.duplicates import MEGABYTE, find_duplicates

    lang = get_lang()
    with console.status(t("cli.duplicates.running", lang)):
        groups = find_duplicates(Path.home(), int(min_size * MEGABYTE))
    if not groups:
        console.print(t("cli.duplicates.empty", lang, size=f"{min_size:g}"))
        return
    for group in groups[:limit]:
        size = f"{group.size / MEGABYTE:,.1f}"
        console.print(
            t("cli.duplicates.group", lang, count=len(group.paths), size=size),
            style="bold cyan",
        )
        for path in group.paths:
            # One uncut line per path, so it can be copied; Text ignores [markup].
            # Une ligne entière par chemin, pour le copier ; Text ignore les [balises].
            console.print(Text(f"  {path}"), soft_wrap=True)
        console.print()
    wasted = sum(group.wasted for group in groups) / MEGABYTE
    console.print(
        t("cli.duplicates.done", lang, count=len(groups), size=f"{wasted:,.1f}")
    )


def run_serve(port: int = 8765, open_browser: bool = True) -> None:
    """Start the local server and print its URL.
    Lance le serveur local et affiche l'URL.
    """
    import uvicorn

    from fala.server.security import TOKEN

    lang = get_lang()
    url = f"http://127.0.0.1:{port}/?token={TOKEN}"
    console.print(
        f"{t('cli.serve.interface', lang)}[link={url}]{url}[/link]", soft_wrap=True
    )
    console.print(t("cli.serve.browser", lang))
    console.print(t("cli.serve.stop", lang))
    if open_browser:
        threading.Timer(1.0, webbrowser.open, args=[url]).start()
    uvicorn.run(
        "fala.server.main:app", host="127.0.0.1", port=port, log_level="warning"
    )


def print_menu() -> None:
    """Print the numbered menu, one line per command.
    Affiche le menu numéroté, une ligne par commande.
    """
    lang = get_lang()
    for number, name, key in MENU:
        line = Text("  ")
        line.append(f"[{number}]", style="bold cyan")
        line.append(f"  {name:<6}", style="bold white")
        line.append("  =>  ", style="bold cyan")
        line.append(t(key, lang), style=MUTED)
        console.print(line)


def print_home() -> None:
    """Print the banner, the badge and the menu.
    Affiche la bannière, le bandeau et le menu.
    """
    lang = get_lang()
    print_banner(console)
    console.print(Text(t("cli.tagline", lang), style=f"italic {MUTED}"))
    label = f"Fala v{app_version()} · 100 % Local"
    side = "═" * max(1, (46 - len(label)) // 2)
    console.print(Text(f"« {side} {label} {side} »", style="bold cyan"))
    console.print()
    print_menu()
    console.print()


def menu_loop() -> None:
    """Ask for a number and run the matching command, until empty input.
    Demande un numéro et lance la commande correspondante, jusqu'à une saisie vide.
    """
    lang = get_lang()
    while True:
        answer = console.input("[bold cyan]\\[>][/bold cyan] ").strip()
        if not answer or answer in {"q", "quit"}:
            return
        try:
            parts = shlex.split(answer)
        except ValueError:
            parts = []
        command = parts[0].lower() if parts else ""
        if command in {"1", "scan"}:
            run_scan()
        elif command in {"2", "search"}:
            text = (
                " ".join(parts[1:])
                or console.input(f"{t('cli.menu.ask_search', lang)} ").strip()
            )
            if text:
                run_search(text)
        elif command in {"3", "find"}:
            large = None
            category = None
            for index, part in enumerate(parts[1:]):
                if part == "--large" and index + 2 <= len(parts):
                    raw = parts[index + 2]
                    large = int(raw) if raw.isdigit() else None
                if part == "--category" and index + 2 <= len(parts):
                    category = parts[index + 2]
            if len(parts) == 1:
                raw = console.input(f"{t('cli.menu.ask_large', lang)} ").strip()
                large = int(raw) if raw.isdigit() else None
            run_find(large=large, category=category)
        elif command in {"4", "top"}:
            run_top()
        elif command in {"5", "cool"}:
            run_cool()
        elif command in {"6", "serve"}:
            run_serve()
        elif command in {"7", "report"}:
            run_report()
        elif command in {"8", "duplicates"}:
            run_duplicates()
        else:
            console.print(t("cli.menu.unknown", lang))
        console.print()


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
        print_home()
        menu_loop()


@app.command()
def scan() -> None:
    """Full read-only scan, stored for search and find.
    Analyse complète, en lecture seule, enregistrée pour search et find.
    """
    run_scan()


@app.command()
def search(
    text: str,
    limit: int = typer.Option(20, help="Nombre de résultats / number of results"),
) -> None:
    """Look for an item by name in the last scan.
    Cherche un élément par son nom dans le dernier scan.
    """
    run_search(text, limit)


@app.command()
def find(
    large: int | None = typer.Option(
        None, help="Taille minimale en Mo / min size in MB"
    ),
    category: str | None = typer.Option(
        None, help="application, personal, toolchain, manual..."
    ),
    limit: int = typer.Option(20, help="Nombre de résultats / number of results"),
) -> None:
    """List items of the last scan that match a filter.
    Liste les éléments du dernier scan qui correspondent à un filtre.
    """
    run_find(large, category, limit)


@app.command()
def top(count: int = typer.Option(10, help="Nombre de processus / processes")) -> None:
    """Show the processes that use the most CPU.
    Montre les processus qui consomment le plus de processeur.
    """
    run_top(count)


@app.command()
def cool(
    threshold: int = typer.Option(20, help="Seuil CPU en % / CPU threshold"),
) -> None:
    """Offer to calm the processes that heat the PC.
    Propose de calmer les processus qui font chauffer le PC.
    """
    run_cool(threshold)


@app.command()
def report() -> None:
    """Show the summary of the last scan.
    Montre le résumé du dernier scan.
    """
    run_report()


@app.command()
def duplicates(
    min_size: float = typer.Option(
        1, min=0, help="Taille minimale en Mo / min size in MB"
    ),
    limit: int = typer.Option(20, help="Nombre de groupes / number of groups"),
) -> None:
    """Show files with identical content; nothing is deleted.
    Montre les fichiers au contenu identique ; rien n'est supprimé.
    """
    run_duplicates(min_size, limit)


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
    run_serve(port, open_browser)


def waka() -> None:
    """Shortcut: same as `fala serve`.
    Raccourci : équivaut à `fala serve`.
    """
    set_lang(resolve_lang())
    typer.run(serve)
