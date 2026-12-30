<div align="center">

![Fala : comprends ton PC avant d'y toucher](https://raw.githubusercontent.com/eversDevMbini280/fala/main/docs/banner.png)

**Comprends ton PC avant d'y toucher.**

Un outil open source pour les développeurs Linux : il montre ce qui remplit ton disque et
ce qui chauffe ton processeur, puis t'explique chaque élément. La suppression au hasard, c'est fini.

[![Tests][ci-badge]][ci]
![Python][py-badge]
![MIT][mit-badge]

</div>

![Fala dans le terminal, puis sur sa page web](https://raw.githubusercontent.com/eversDevMbini280/fala/main/docs/demo.gif)

<div align="center"><sub>Démonstration avec des données d'exemple.</sub></div>

## Pourquoi Fala ?

Tu ouvres un outil de nettoyage. Il affiche `node_modules`, `~/.cache`, des images Docker
et un gros bouton « Supprimer ». Mais que se passe-t-il si tu cliques ?

- **Il explique.** Chaque élément reconnu a une fiche : ce que c'est, ce qui arrive si tu
  l'enlèves, et ce qu'il faut vérifier avant.
- **Il compte tout.** Ce que Fala ne reconnaît pas apparaît dans une ligne
  « Non identifié ». Il ne devine jamais un risque.
- **Il ne supprime rien.** Il affiche les commandes propres, mais ne les lance pas. Le
  nettoyage arrivera en v0.4 : aperçu d'abord, ton accord ensuite, et la corbeille pour tes
  fichiers personnels.
- **Il reste chez toi.** Tout tourne sur `127.0.0.1` : pas de compte, pas de télémétrie.

## Installation

Il faut Linux et [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
uv tool install le-fala
```

Puis lance ta première analyse :

```bash
fala scan
```

## Commandes

| Commande | Ce qu'elle fait |
|---|---|
| `fala` | Ouvre le menu |
| `fala scan` | Analyse le disque, en lecture seule |
| `fala search <nom>` | Cherche un élément et affiche sa fiche |
| `fala find --large 100` | Liste les éléments de plus de 100 Mo |
| `fala report` | Résume la place prise par chaque source |
| `fala duplicates` | Trouve les fichiers personnels au contenu identique |
| `fala top` | Montre les processus qui utilisent le plus le processeur |
| `fala cool` | Propose de calmer un processus, avec ton accord |
| `fala serve` ou `waka` | Ouvre la page web locale, qui fait tout ce qui précède |

Fala parle français et anglais : `fala --lang en scan`. Toutes les options sont dans le
[guide d'utilisation](https://github.com/eversDevMbini280/fala/blob/main/docs/UTILISATION.md).

## Les niveaux de risque

| Niveau | Ce que cela veut dire | Exemple |
|---|---|---|
| 🟢 se recrée | revient tout seul ou avec une commande | `node_modules` |
| 🟠 à vérifier | peut encore servir | image Docker |
| 🔴 à garder | à ne pas supprimer à la main | paquet apt, `~/.local` |
| ⚪ à évaluer | Fala ne connaît pas et ne devine pas | « Non identifié » |

## Ce que Fala sait lire

- **Paquets :** apt, Snap, Flatpak, pip, npm.
- **Développement :** Docker, `node_modules`, `venv`, nvm, Rust, Go, Gradle, modèles d'IA…
- **Dossier personnel :** dossiers, caches, gros fichiers, corbeille.
- **Système :** `/opt`, `/usr/local`, journaux et données de `/var`.

Fala ne demande jamais `sudo`. Ce que ton compte ne peut pas lire est compté dans
« Non identifié ».

## Comment ça marche

```mermaid
flowchart LR
    T[Terminal] --> C[Cœur]
    W[Page web] -->|jeton local| S[Serveur sur 127.0.0.1]
    S --> C
    C --> A[Scanners en lecture seule]
    C --> D[(SQLite, sur ton PC)]
```

Le jeton change à chaque lancement : un autre site ne peut pas interroger Fala.
Les détails sont dans [l'architecture](https://github.com/eversDevMbini280/fala/blob/main/docs/ARCHITECTURE.md).

## Feuille de route

- [ ] **v0.1, publier** : scan en moins de 30 secondes, caches, doublons par contenu,
  premières fiches « c'est quoi ça ? »
- [ ] **v0.2, comprendre** : fiches complètes, projets de code, Docker complet,
  modèles d'IA, carte de l'espace, sortie JSON
- [ ] **v0.3, suivre** : historique, fichiers anciens, mémoire, batterie, démarrage
- [ ] **v0.4, nettoyer** : aperçu, corbeille, annulation, journal
- [ ] Plus tard : paquet `.deb`, macOS et Windows

Le détail est dans la [spécification](https://github.com/eversDevMbini280/fala/blob/main/docs/SPEC.md).

## Contribuer

Une fiche fausse ou un élément mal reconnu ? Ouvre une
[issue](https://github.com/eversDevMbini280/fala/issues). Pour proposer du code, lis
[CONTRIBUTING.md](https://github.com/eversDevMbini280/fala/blob/main/CONTRIBUTING.md).

## Licence

[MIT](https://github.com/eversDevMbini280/fala/blob/main/LICENSE)

[ci]: https://github.com/eversDevMbini280/fala/actions
[ci-badge]: https://github.com/eversDevMbini280/fala/actions/workflows/ci.yml/badge.svg
[py-badge]: https://img.shields.io/badge/python-3.12%2B-blue
[mit-badge]: https://img.shields.io/badge/licence-MIT-green
