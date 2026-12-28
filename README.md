<div align="center">

<img src="docs/logo.png" alt="Logo de Fala" width="110">

# Fala

**Comprends ton PC avant d'y toucher.**

Un outil open source pour les développeurs Linux : il montre ce qui remplit ton
disque, ce qui fait chauffer ton PC, et ce qui peut partir.

[![PyPI][pypi-badge]][pypi]
[![Tests][ci-badge]][ci]
![Python][py-badge]
![MIT][mit-badge]

</div>

![Aperçu de Fala](docs/demo.gif)

## Pourquoi Fala ?

- :mag: **Il explique** : chaque élément dit ce que c'est et s'il peut partir.
- :shield: **Il protège** : aujourd'hui, il ne supprime aucun fichier. Le nettoyage
  arrivera en v0.4 : aperçu d'abord, ton accord ensuite, et la corbeille pour tes
  fichiers personnels.
- :computer: **Il reste chez toi** : tout tourne en local, sur `127.0.0.1`,
  aucune donnée ne sort.

## Installation

```bash
uv tool install le-fala
```

Guide détaillé : [installation](docs/INSTALLATION.md) · [utilisation](docs/UTILISATION.md)

Sans installation :

```bash
uvx le-fala serve
```

## Utilisation

| Commande | Ce qu'elle fait |
|---|---|
| `fala scan` | Analyse l'ordinateur (lecture seule) |
| `fala search <texte>` | Cherche un élément dans le dernier scan |
| `fala find --large 100` | Liste les éléments de plus de 100 Mo |
| `fala find --category application` | Filtre par catégorie |
| `fala top` | Montre les processus qui chauffent le processeur |
| `fala cool` | Propose de calmer ces processus, avec ton accord |
| `fala serve` ou `waka` | Ouvre l'interface web locale |

Options utiles : `--lang en` pour l'anglais, `--port 8800` pour changer de port,
`--no-open` pour ne pas ouvrir le navigateur.

> [!WARNING]
> Fala est jeune : lis toujours ce qu'il propose avant de confirmer.

## Comment ça marche

```mermaid
flowchart LR
    T[Terminal] --> C[Coeur]
    W[Navigateur] -->|HTTP + JSON| S[Serveur FastAPI]
    S --> C
    C --> D[(SQLite)]
```

Le terminal appelle le cœur directement, la page passe par le serveur local avec
un jeton régénéré à chaque lancement.

## Feuille de route

- [x] Scan Linux (lecture seule)
- [x] Interface web locale sécurisée
- [ ] **v0.1, publier** : scan en moins de 30 secondes, caches, doublons par contenu,
  premières fiches « c'est quoi ça ? »
- [ ] **v0.2, comprendre** : fiches complètes, projets de code, Docker complet,
  modèles d'IA, carte de l'espace, sortie JSON
- [ ] **v0.3, suivre** : historique, fichiers anciens, mémoire, batterie, démarrage
- [ ] **v0.4, nettoyer** : aperçu, corbeille, annulation, journal
- [ ] Plus tard : paquet `.deb`, macOS et Windows

Le détail est dans la [spécification](docs/SPEC.md).

## Contribuer

Les idées, bugs et améliorations sont les bienvenus. Lis
[CONTRIBUTING.md](CONTRIBUTING.md) pour commencer. Un bon premier pas : ajouter
un scanner dans `src/fala/scanners/`.

## Licence

MIT : fais-en bon usage.

[pypi]: https://pypi.org/project/le-fala/
[pypi-badge]: https://img.shields.io/pypi/v/le-fala
[ci]: https://github.com/eversDevMbini280/fala/actions
[ci-badge]: https://github.com/eversDevMbini280/fala/actions/workflows/ci.yml/badge.svg
[py-badge]: https://img.shields.io/badge/python-3.12%2B-blue
[mit-badge]: https://img.shields.io/badge/licence-MIT-green
