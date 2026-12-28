"""Render the last scan report as local HTML or CSV text.
Met le rapport du dernier scan en HTML ou en CSV, en local.
"""

import csv
import html
from io import StringIO

from fala.i18n import source_name, t

from .report import Report


def _largest(report: Report, lang: str) -> list[tuple[str, str, int]]:
    """List the largest items as name, source and size.
    Liste les plus gros éléments : nom, source et taille.
    """
    return [
        (
            source_name(item.name, lang) if item.name == item.source else item.name,
            source_name(item.source, lang),
            item.size or 0,
        )
        for item in report.largest
    ]


def render_html(report: Report, lang: str) -> str:
    """Render a safe, self-contained report page.
    Produit une page de rapport sûre et autonome.
    """
    source_rows = "".join(
        f"<tr><td>{html.escape(source_name(summary.source, lang))}</td>"
        f"<td>{summary.count}</td><td>{summary.size}</td></tr>"
        for summary in report.sources
    )
    largest_rows = "".join(
        f"<tr><td>{html.escape(name)}</td><td>{html.escape(source)}</td>"
        f"<td>{size}</td></tr>"
        for name, source, size in _largest(report, lang)
    )
    title = t("report.title", lang)
    total = t("report.total", lang, count=report.total_items, size=report.total_size)
    source, size = t("cli.scan.source", lang), t("report.bytes", lang)
    return f"""<!doctype html>
<html lang="{lang}"><meta charset="utf-8"><title>{title}</title>
<style>body{{font:16px system-ui;max-width:1100px;margin:2rem auto;padding:0 1rem}}
table{{border-collapse:collapse;width:100%;margin:1rem 0}}
th,td{{border:1px solid #ccc;padding:.5rem;text-align:left}}
th{{background:#12121f;color:#fff}}</style>
<h1>{title}</h1><p>{total}</p>
<h2>{t("report.by_source", lang)}</h2>
<table><tr><th>{source}</th><th>{t("report.items", lang)}</th><th>{size}</th></tr>
{source_rows}</table>
<h2>{t("report.largest", lang)}</h2>
<table><tr><th>{t("cli.scan.name", lang)}</th><th>{source}</th><th>{size}</th></tr>
{largest_rows}</table>
<p>{t("report.events", lang, count=report.timeline_count)}</p></html>"""


def render_csv(report: Report, lang: str) -> str:
    """Render report sections as UTF-8 CSV text.
    Produit les sections du rapport en texte CSV UTF-8.
    """
    output = StringIO(newline="")
    writer = csv.writer(output, delimiter=";")
    keys = ("report.section", "cli.scan.name", "cli.scan.source", "report.items")
    writer.writerow([*(t(key, lang) for key in (*keys, "report.bytes"))])
    by_source, largest = t("report.by_source", lang), t("report.largest", lang)
    for summary in report.sources:
        name = source_name(summary.source, lang)
        writer.writerow([by_source, "", name, summary.count, summary.size])
    for name, source, size in _largest(report, lang):
        writer.writerow([largest, name, source, "", size])
    return output.getvalue()
