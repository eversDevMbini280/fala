"""Check that every displayed text exists in French and in English.
Vérifie que chaque texte affiché existe en français et en anglais.
"""

import re
from pathlib import Path

from rich.console import Console
from typer.testing import CliRunner

import fala
from fala.cli import main
from fala.i18n import MESSAGES, t

WEB = Path(fala.__file__).parent / "web"
TEXTS = (WEB / "texts.js").read_text(encoding="utf-8")
SCRIPTS = "".join(
    path.read_text(encoding="utf-8")
    for path in sorted(WEB.glob("*.js"))
    if path.name != "texts.js"
)
PAGE = (WEB / "index.html").read_text(encoding="utf-8")


def _page_texts(lang: str) -> str:
    """Cut the texts of one language out of the script.
    Extrait du script les textes d'une langue.
    """
    return re.search(
        rf"^  {lang}: {{\n(.*?)^  }},$", TEXTS, re.DOTALL | re.MULTILINE
    ).group(1)


def _keys(texts: str) -> list[str]:
    """List the names of the texts, nested ones included.
    Liste les noms des textes, y compris les textes imbriqués.
    """
    return sorted(re.findall(r'(?:^\s+|[{,] )"?([\w-]+)"?: ', texts, re.MULTILINE))


def test_messages_have_both_languages_and_the_same_values() -> None:
    """A value such as {count} must appear in both languages.
    Une valeur comme {count} doit apparaître dans les deux langues.
    """
    for key, texts in MESSAGES.items():
        assert set(texts) == {"fr", "en"}, key
        fields = [set(re.findall(r"{(\w+)}", texts[lang])) for lang in ("fr", "en")]
        assert fields[0] == fields[1], key


def test_page_has_the_same_texts_in_both_languages() -> None:
    """The two blocks of the script define the same names.
    Les deux blocs du script définissent les mêmes noms.
    """
    assert len(_keys(_page_texts("fr"))) > 80
    assert _keys(_page_texts("fr")) == _keys(_page_texts("en"))


def test_page_elements_point_to_existing_texts() -> None:
    """A mistyped name in the page would show "undefined".
    Un nom mal écrit dans la page afficherait « undefined ».
    """
    used = set(re.findall(r'data-(?:text|label|placeholder)="(\w+)"', PAGE))

    assert used
    assert used <= set(_keys(_page_texts("en")))


def test_script_only_uses_existing_texts() -> None:
    """A removed text still used by the page would show "undefined".
    Un texte retiré mais encore utilisé afficherait « undefined ».
    """
    used = set(re.findall(r"\btext\.(\w+)", SCRIPTS))

    assert used
    assert used <= set(_keys(_page_texts("fr")))


def test_script_writes_no_french_outside_the_texts() -> None:
    """Accents are only allowed in the texts and the comments.
    Les accents ne sont permis que dans les textes et les commentaires.
    """
    code = re.sub(r"/\*.*?\*/|^\s*//.*?$", "", SCRIPTS, flags=re.DOTALL | re.MULTILINE)

    assert re.findall(r"[éèêàçùôîÉÀ]", code) == []


def test_cool_shows_the_letters_to_type() -> None:
    """rich must not take [b] for bold and hide the letter.
    rich ne doit pas prendre [b] pour du gras et cacher la lettre.
    """
    console = Console(width=200)
    for lang in ("fr", "en"):
        with console.capture() as capture:
            console.print(t("cli.cool.choice", lang, name="app", pid=1, cpu="80"))
        for letter in "bpfi":
            assert f"[{letter}] " in capture.get()


def test_waka_speaks_the_language_of_the_user(monkeypatch) -> None:
    """The shortcut has no --lang option, so it reads FALA_LANG.
    Le raccourci n'a pas d'option --lang : il lit FALA_LANG.
    """
    monkeypatch.setenv("FALA_LANG", "fr")
    monkeypatch.setattr(main.typer, "run", lambda command: None)
    main.set_lang("en")

    main.waka()

    assert main.get_lang() == "fr"


def test_report_command_follows_the_language() -> None:
    """The summary table changes with --lang.
    Le tableau du résumé change avec --lang.
    """
    french = CliRunner().invoke(main.app, ["--lang", "fr", "report"]).output
    english = CliRunner().invoke(main.app, ["--lang", "en", "report"]).output

    assert "Octets" in french
    assert "Bytes" in english
    assert "éléments" not in english
