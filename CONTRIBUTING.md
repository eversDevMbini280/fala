# Contribuer à Fala

Merci de ton intérêt. Fala est un outil local : il lit le disque, ne supprime
rien en v1 et n'envoie aucune donnée sur Internet.

## Installer

```bash
git clone https://github.com/eversDevMbini280/fala.git
cd fala
uv sync
```

## Vérifier avant de proposer un changement

```bash
uv run ruff check .
uv run pytest -q
```

Les deux doivent passer. Un bug corrigé mérite un test qui échoue sans le
correctif.

## Proposer un changement

1. Ouvre une issue pour discuter, sauf pour une faute de frappe.
2. Crée une branche : `git switch -c ma-modification`.
3. Fais des commits courts, en français, à l'impératif
   (« Ajoute le scanner snap »).
4. Ouvre une pull request et explique le pourquoi.

## Ajouter un scanner

Un fichier dans `src/fala/scanners/`, une classe qui hérite de `Scanner`,
`available()` qui répond selon le système, `scan()` qui renvoie des
`ScannedItem`. Ajoute-la à la liste de `src/fala/core/scan_service.py`, puis
donne une fiche à ses éléments dans `src/fala/core/cards.py`.

## Style

- Python 3.12, types partout, `pathlib` et `platformdirs`.
- Commentaire et docstring : anglais, puis la traduction française en dessous.
- Messages affichés : français et anglais, via `src/fala/i18n.py`.
