"""Render the last scan report as local HTML or CSV text."""

import csv
import html
from io import StringIO

from .report import Report


def render_html(report: Report) -> str:
    """Render a safe, self-contained report page."""
    source_rows = "".join(
        f"<tr><td>{html.escape(summary.source)}</td>"
        f"<td>{summary.count}</td><td>{summary.size}</td></tr>"
        for summary in report.sources
    )
    largest_rows = "".join(
        f"<tr><td>{html.escape(item.name)}</td>"
        f"<td>{html.escape(item.source)}</td><td>{item.size or 0}</td></tr>"
        for item in report.largest
    )
    return f"""<!doctype html>
<html lang="fr"><meta charset="utf-8"><title>Rapport Fala</title>
<style>body{{font:16px system-ui;max-width:1100px;margin:2rem auto;padding:0 1rem}}
table{{border-collapse:collapse;width:100%;margin:1rem 0}}th,td{{border:1px solid #ccc;padding:.5rem;text-align:left}}
th{{background:#12121f;color:#fff}}</style>
<h1>Rapport Fala</h1><p>{report.total_items} éléments — {report.total_size} octets</p>
<h2>Résumé par source</h2><table><tr><th>Source</th><th>Éléments</th><th>Octets</th></tr>
{source_rows}</table><h2>Éléments les plus lourds</h2>
<table><tr><th>Nom</th><th>Source</th><th>Octets</th></tr>{largest_rows}</table>
<p>Événements historiques : {report.timeline_count}</p></html>"""


def render_csv(report: Report) -> str:
    """Render report sections as UTF-8 CSV text."""
    output = StringIO(newline="")
    writer = csv.writer(output, delimiter=";")
    writer.writerow(["Section", "Nom", "Source", "Éléments", "Taille (octets)"])
    for summary in report.sources:
        writer.writerow(["sources", summary.source, "", summary.count, summary.size])
    for item in report.largest:
        writer.writerow(["plus_gros", item.name, item.source, "", item.size or 0])
    return output.getvalue()
