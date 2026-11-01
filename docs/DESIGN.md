# Design de Fala : néon / cyber

## Palette : dégradé « Aurore »
| Rôle | Valeur |
|---|---|
| Fond | #0a0a14 |
| Surface (cartes) | #12121f |
| Bordure | #2a2a45 |
| Texte | #e6e6f5 |
| Texte atténué | #8d8db3 |
| Turquoise | #00f5d4 |
| Cyan | #00bbf9 |
| Violet | #9b5de5 |
| Rose | #f15bb5 |
| Risque vert / orange / rouge | #34d399 / #fbbf24 / #f87171 |

Dégradé : linear-gradient(90deg, #00f5d4, #00bbf9, #9b5de5, #f15bb5)
La bannière du terminal utilise la palette « sunset » (voir section 7).

## Variables CSS (web/style.css)
:root {
  --bg: #0a0a14;
  --surface: #12121f;
  --border: #2a2a45;
  --text: #e6e6f5;
  --muted: #8d8db3;
  --turquoise: #00f5d4;
  --cyan: #00bbf9;
  --violet: #9b5de5;
  --rose: #f15bb5;
  --aurore: linear-gradient(90deg, #00f5d4, #00bbf9, #9b5de5, #f15bb5);
  --glow: 0 0 18px rgba(0, 187, 249, .35);
  --radius: 12px;
  --mono: ui-monospace, "JetBrains Mono", "Fira Code", monospace;
}

## Composants
- Titre : dégradé Aurore (background-clip: text).
- Bouton principal : fond dégradé Aurore, glow au survol, bord turquoise au focus.
- Carte / ligne de liste : surface, bordure fine, bordure cyan au survol.
- Badge de risque : pastille colorée avec texte (jamais la couleur seule).
- Barre de recherche : fond surface, bordure cyan au focus.

## Terminal
- Bannière « Fala » en italique, dégradé Aurore avec ombre (voir section 7).
- Slogan en italique, couleur atténuée #8d8db3.
