# Installer Fala

Ce guide explique l'installation locale de Fala, son lancement et les tests.

## Prérequis

- Linux pour la version v1 ;
- Python 3.12 ou plus récent ;
- `uv`, le gestionnaire d'environnement et de paquets Python.

Installer `uv` si nécessaire :

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Ferme puis rouvre le terminal après l'installation.

## Installation pour le développement

Depuis le dossier du projet :

```bash
cd /chemin/vers/openFala/fala
uv sync
```

`uv sync` crée ou met à jour l'environnement virtuel `.venv` du projet. Les
dépendances sont donc installées localement, sans modifier le Python système.

## Lancer sans installation globale

Toutes les commandes peuvent être lancées avec `uv run` :

```bash
uv run fala
uv run fala scan
uv run fala serve
```

`uv run` ne réinstalle pas Fala à chaque appel. Il utilise l'environnement
`.venv` déjà préparé par `uv sync` et vérifie seulement qu'il est à jour.

## Installation comme commande du système utilisateur

Pour pouvoir taper `fala` directement, sans préfixe `uv run` :

```bash
uv tool install .
fala
```

Les raccourcis suivants sont également installés :

```bash
le-fala
waka
```

Désinstaller cette installation :

```bash
uv tool uninstall le-fala
```

## Vérifier l'installation

```bash
uv run ruff check .
uv run pytest -q
uv build
```

Le résultat attendu est `6 passed` pour les tests et deux fichiers dans `dist/`
(`.whl` et `.tar.gz`).
