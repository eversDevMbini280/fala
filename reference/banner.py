"""Bannière de Fala : « Fala » en italique (police figlet « slant relief »), dégradé de couleurs."""

import os

from rich.console import Console
from rich.text import Text

# Le dessin est déjà généré : aucune bibliothèque de plus à installer.
# (Police figlet « slant relief », mot « Fala » : F majuscule, le reste en minuscules.)
LOGO = r"""
__/\\\\\\\\\\\\\\\_________________/\\\\\\___________________
 _\/\\\///////////_________________\////\\\___________________
  _\/\\\_______________________________\/\\\___________________
   _\/\\\\\\\\\\\______/\\\\\\\\\_______\/\\\_____/\\\\\\\\\____
    _\/\\\///////______\////////\\\______\/\\\____\////////\\\___
     _\/\\\_______________/\\\\\\\\\\_____\/\\\______/\\\\\\\\\\__
      _\/\\\______________/\\\/////\\\_____\/\\\_____/\\\/////\\\__
       _\/\\\_____________\//\\\\\\\\/\\__/\\\\\\\\\_\//\\\\\\\\/\\_
        _\///_______________\////////\//__\/////////___\////////\//__
""".strip("\n").splitlines()

PALETTES = {
    "sunset": ["#ffbe0b", "#fb5607", "#ff006e", "#8338ec"],
    "aurore": ["#00f5d4", "#00bbf9", "#9b5de5", "#f15bb5"],
    "teal": ["#5eead4", "#22d3ee", "#0e7490"],
}
DEFAULT_PALETTE = "sunset"
MUTED = "#8d8db3"


def _rgb(color: str) -> tuple[int, int, int]:
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def _hex(rgb: tuple[float, float, float]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*(round(c) for c in rgb))


def color_at(stops: list[str], t: float) -> str:
    """Couleur à la position t (0 à 1) sur un dégradé à plusieurs étapes."""
    t = min(max(t, 0.0), 1.0) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    a, b = _rgb(stops[i]), _rgb(stops[i + 1])
    return _hex(tuple(a[k] + (b[k] - a[k]) * (t - i) for k in range(3)))


def _tint(color: str, ch: str) -> str:
    """Les traits « _ » sont atténués pour que les lettres ressortent."""
    return _hex(tuple(c * 0.4 for c in _rgb(color))) if ch == "_" else color


def build_grid(palette: str = DEFAULT_PALETTE) -> list[list[tuple[str, str | None]]]:
    """Grille de (caractère, couleur) : le dégradé va de gauche à droite, en diagonale."""
    stops = PALETTES[palette]
    width = max(len(line) for line in LOGO)
    span = width + len(LOGO)
    return [
        [
            (ch, _tint(color_at(stops, (x + y) / span), ch) if ch != " " else None)
            for x, ch in enumerate(line)
        ]
        for y, line in enumerate(LOGO)
    ]


def print_banner(console: Console, palette: str | None = None) -> None:
    """Affiche le logo, puis le slogan en italique."""
    palette = palette or os.environ.get("FALA_PALETTE", DEFAULT_PALETTE)
    if palette not in PALETTES:
        palette = DEFAULT_PALETTE
    for row in build_grid(palette):
        line = Text()
        for ch, color in row:
            line.append(ch, style=f"bold {color}" if color else "")
        console.print(line)
    console.print(Text("comprends ton PC avant d'y toucher", style=f"italic {MUTED}"))
    console.print()
