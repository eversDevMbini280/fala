"""Check safe HTML and CSV report rendering.
Vérifie le rendu sûr des rapports HTML et CSV.
"""

from fala.core.models import Item
from fala.core.report import Report, SourceSummary
from fala.core.report_export import render_csv, render_html


def test_report_html_escapes_item_names() -> None:
    """HTML output escapes values coming from the filesystem."""
    report = Report(1, 10, [SourceSummary("<apt>", 1, 10)], [], 0)

    output = render_html(report, "fr")

    assert "&lt;apt&gt;" in output
    assert "<apt>" not in output


def test_report_csv_contains_source_and_size() -> None:
    """CSV output contains the report summary columns."""
    report = Report(1, 10, [SourceSummary("apt", 1, 10)], [], 0)

    output = render_csv(report, "fr")

    assert "Section;Nom;Source;Éléments;Octets" in output
    assert "Résumé par source;;apt;1;10" in output


def test_exports_follow_the_language() -> None:
    """An English export keeps no French word, and names the unknown space.
    Un export anglais ne garde aucun mot français, et nomme la place inconnue.
    """
    item = Item(name="unidentified", source="unidentified", size=5)
    report = Report(1, 5, [SourceSummary("unidentified", 1, 5)], [item], 0)

    for output in (render_html(report, "en"), render_csv(report, "en")):
        assert "Summary by source" in output
        assert "Unidentified" in output
        assert output.isascii() or "·" in output
        assert not set("éèàùÉ") & set(output)
