"""Fala banner: the word in figlet « slant relief », coloured with a gradient.
Bannière de Fala : le mot en figlet « slant relief », coloré en dégradé.
"""

import os

from rich.console import Console
from rich.text import Text

# The drawing is pre-generated: no extra library to install.
# Le dessin est déjà généré : aucune bibliothèque de plus à installer.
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
    """Split a #rrggbb colour into three numbers.
    Découpe une couleur #rrggbb en trois nombres.
    """
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def _hex(rgb: tuple[float, float, float]) -> str:
    """Build a #rrggbb colour from three numbers.
    Construit une couleur #rrggbb à partir de trois nombres.
    """
    return "#{:02x}{:02x}{:02x}".format(*(round(channel) for channel in rgb))


def color_at(stops: list[str], position: float) -> str:
    """Colour at position (0 to 1) on a multi-stop gradient.
    Couleur à la position (0 à 1) sur un dégradé à plusieurs étapes.
    """
    position = min(max(position, 0.0), 1.0) * (len(stops) - 1)
    index = min(int(position), len(stops) - 2)
    start, end = _rgb(stops[index]), _rgb(stops[index + 1])
    return _hex(
        tuple(
            start[channel] + (end[channel] - start[channel]) * (position - index)
            for channel in range(3)
        )
    )


def _tint(color: str, char: str) -> str:
    """Underscores are dimmed so the letters stand out.
    Les traits « _ » sont atténués pour que les lettres ressortent.
    """
    return (
        _hex(tuple(channel * 0.4 for channel in _rgb(color))) if char == "_" else color
    )


def build_grid(palette: str = DEFAULT_PALETTE) -> list[list[tuple[str, str | None]]]:
    """Grid of (character, colour): the gradient goes left to right, diagonally.
    Grille de (caractère, couleur) : le dégradé va de gauche à droite, en diagonale.
    """
    stops = PALETTES[palette]
    width = max(len(line) for line in LOGO)
    span = width + len(LOGO)
    return [
        [
            (
                char,
                _tint(color_at(stops, (x + y) / span), char),
            )
            if char != " "
            else (" ", None)
            for x, char in enumerate(line)
        ]
        for y, line in enumerate(LOGO)
    ]


def print_banner(console: Console, palette: str | None = None) -> None:
    """Print the logo, then the tagline in italics.
    Affiche le logo, puis le slogan en italique.
    """
    palette = palette or os.environ.get("FALA_PALETTE", DEFAULT_PALETTE)
    if palette not in PALETTES:
        palette = DEFAULT_PALETTE
    for row in build_grid(palette):
        line = Text()
        for char, color in row:
            line.append(char, style=f"bold {color}" if color else "")
        console.print(line)
