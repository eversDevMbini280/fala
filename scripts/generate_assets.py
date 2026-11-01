"""Generate the static Fala logo assets used by the README.
Génère les images statiques du logo Fala utilisées par le README.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs"
BACKGROUND = (10, 10, 20)
STOPS = ((0, 245, 212), (0, 187, 249), (155, 93, 229), (241, 91, 181))


def interpolate(position: float) -> tuple[int, int, int]:
    """Return a color along the Aurora gradient.
    Renvoie une couleur sur le dégradé Aurore.
    """
    scaled = max(0.0, min(1.0, position)) * (len(STOPS) - 1)
    index = min(int(scaled), len(STOPS) - 2)
    fraction = scaled - index
    start, end = STOPS[index], STOPS[index + 1]
    return tuple(round(a + (b - a) * fraction) for a, b in zip(start, end))


def font(size: int) -> ImageFont.FreeTypeFont:
    """Load a broadly available bold font.
    Charge une police grasse généralement disponible.
    """
    candidates = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    )
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_word(image: Image.Image, size: int) -> None:
    """Draw Fala with a subtle neon-like gradient.
    Dessine Fala avec un dégradé néon discret.
    """
    draw = ImageDraw.Draw(image)
    typeface = font(size)
    box = draw.textbbox((0, 0), "Fala", font=typeface)
    x = (image.width - (box[2] - box[0])) // 2
    y = (image.height - (box[3] - box[1])) // 2 - box[1]
    mask = Image.new("L", image.size)
    ImageDraw.Draw(mask).text((x, y), "Fala", font=typeface, fill=255)
    gradient = Image.new("RGB", image.size)
    pixels = gradient.load()
    for column in range(image.width):
        color = interpolate(column / max(1, image.width - 1))
        for row in range(image.height):
            pixels[column, row] = color
    image.paste(gradient, mask=mask)


def make_logo() -> None:
    """Create the square logo.
    Crée le logo carré.
    """
    image = Image.new("RGB", (512, 512), BACKGROUND)
    draw_word(image, 190)
    image.save(OUTPUT / "logo.png", optimize=True)


def make_banner() -> None:
    """Create the wide README banner.
    Crée la bannière large du README.
    """
    image = Image.new("RGB", (1400, 420), BACKGROUND)
    draw_word(image, 230)
    draw = ImageDraw.Draw(image)
    subtitle = "Comprends ton disque avant de le nettoyer."
    typeface = font(28)
    box = draw.textbbox((0, 0), subtitle, font=typeface)
    x = (image.width - (box[2] - box[0])) // 2
    draw.text((x, 315), subtitle, font=typeface, fill=(141, 141, 179))
    image.save(OUTPUT / "banner.png", optimize=True)


if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True)
    make_logo()
    make_banner()
