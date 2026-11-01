---
name: python-standards
description: Utiliser pour tout code Python de Fala (nouveau fichier, modification, revue). Impose les normes officielles de Python et la configuration ruff.
---

# Normes Python de Fala

Python 3.12 ou plus. Le code doit passer `uv run ruff check .` et `uv run ruff format --check .`.

## Normes suivies
- PEP 8 : style (4 espaces, lignes de 88 caractères, noms en snake_case, classes en PascalCase,
  constantes en MAJUSCULES).
- PEP 257 : docstrings (voir le skill clear-comments).
- PEP 484 et 604 : types partout, `int | None` et `list[str]`.
- PEP 20 : « simple vaut mieux que complexe ».

## Règles pratiques
- Imports en haut, dans l'ordre : bibliothèque standard, bibliothèques externes, code du projet
  (ruff les trie avec la règle I).
- `pathlib.Path` pour les chemins. `platformdirs` pour les dossiers de données.
- f-strings pour formater. `with` pour les fichiers et les sessions.
- `dataclass` ou Pydantic pour les données, `Enum` pour les valeurs fixes.
- Pas d'argument mutable par défaut (`def f(x=[])`). Pas de `except:` nu.
  On attrape l'erreur précise, et on la traite ou on la relance.
- `logging` pour les traces, `rich` pour l'affichage terminal. Pas de `print` perdu.
- Un fichier = un sujet. Une fonction = une tâche.
- Tests avec pytest : un fichier tests/test_<sujet>.py, des noms qui disent le comportement.

## Configuration ruff (à proposer, pas à créer sans accord)
```toml
[tool.ruff]
line-length = 88
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "S", "SIM"]
```

## Façon de travailler
Après chaque fichier : donne la commande `uv run ruff check .` et `uv run pytest -q`.
