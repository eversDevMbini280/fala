"""Check safe HTML and CSV report rendering.
Vérifie le rendu sûr des rapports HTML et CSV.
"""

from fala.core.report import Report, SourceSummary
from fala.core.report_export import render_csv, render_html


def test_report_html_escapes_item_names() -> None:
    """HTML output escapes values coming from the filesystem."""
    report = Report(1, 10, [SourceSummary("<apt>", 1, 10)], [], 0)

    output = render_html(report)

    assert "&lt;apt&gt;" in output
    assert "<apt>" not in output


def test_report_csv_contains_source_and_size() -> None:
    """CSV output contains the report summary columns."""
    report = Report(1, 10, [SourceSummary("apt", 1, 10)], [], 0)

    output = render_csv(report)

    assert "Section;Nom;Source;Éléments;Taille (octets)" in output
    assert "sources;apt;;1;10" in output
