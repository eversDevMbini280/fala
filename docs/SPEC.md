# Spécification de Fala

Ce document fixe ce que Fala fait, pour qui, et à quoi on reconnaîtra qu'il est fini.
La méthode de construction est dans `docs/GUIDE_FALA.md` (22 étapes), l'architecture
dans `docs/ARCHITECTURE.md`, le visuel dans `docs/DESIGN.md`.

Le contenu des versions est fixé ici. Il remplace la liste « et après ? » qui termine
le guide.

## Objectif

**Comprends ton PC avant d'y toucher.**

Montrer ce qui occupe le disque et ce qui fait travailler le PC, expliquer à quoi chaque
élément sert et son niveau de risque, puis laisser l'utilisateur décider. Fala ne cherche
pas à nettoyer plus vite : il cherche à éviter la suppression faite au hasard.

Le disque et la santé du PC ont la même importance.

But immédiat : publier une v0.1 que d'autres peuvent installer.

## Non-objectifs

- Pas de service en ligne : Fala lit le disque local, un serveur distant ne le peut pas.
- Pas de compte, pas de synchronisation, pas de télémétrie.
- Pas de nettoyage automatique : rien ne part sans accord.
- Pas de surveillance en arrière-plan : Fala ne tourne que quand on le lance.

## Publics

- **D'abord les développeurs Linux** : leur disque se remplit de caches, de
  `node_modules`, d'environnements Python et d'images Docker.
- Les débutants profitent des mêmes fiches et des mêmes messages clairs, mais un choix
  difficile se tranche en faveur des développeurs.

## Règles valables pour toutes les versions

- Chaque fonction existe dans le terminal **et** sur la page web. Elle peut arriver d'un
  côté avant l'autre : les actions de `cool` arrivent sur la page web en v0.4.
- Seule la présentation peut n'exister que d'un côté : carte de l'espace, courbe, thème
  clair et PDF sur la page web, `--json` dans le terminal.
- Fala lit tout ce qui est accessible sans mot de passe administrateur.
- Un élément que Fala ne reconnaît pas est affiché « non identifié », jamais caché.
- Fala ne demande jamais le mot de passe administrateur. Quand une action en a besoin,
  il l'explique et affiche la commande à copier.
- Les noms des nouvelles commandes se fixent à l'étape concernée, avec accord.

## Fonctionnalités par version

### v0.1 : publier

Déjà dans le code :

- Scan en lecture seule : apt, snap, flatpak, images Docker, paquets npm et pip, outils
  de développement, dossier personnel, gros fichiers, corbeille.
- Dernier scan enregistré en SQLite, pour que `search` et `find` répondent vite.
- Chronologie apt, rapport, exports HTML et CSV.
- Commandes : `fala`, `fala scan`, `fala search`, `fala find`, `fala report`,
  `fala duplicates`, `fala top`, `fala cool`, `fala serve`, `waka`.

À faire, dans cet ordre :

1. Scan complet en moins de 30 secondes. Aujourd'hui, les `node_modules` et `venv`
   imbriqués sont mesurés plusieurs fois.
2. Lire les tailles Docker (« 1.5GB ») et Flatpak, vides aujourd'hui.
3. Trouver les caches : uv, pip, npm, Gradle, navigateurs.
4. Vrais doublons, par contenu identique (voir « Doublons »).
5. Une dizaine de fiches : rôle, risque, conséquences (voir « Fiches »).
6. `cool` : reprendre un programme mis en pause, et prévenir de ce qui va se fermer
   avant d'arrêter un programme.
7. Traduire les textes récents qui n'existent qu'en français.
8. Finir le README avec son image de démo, puis publier sur PyPI.

### v0.2 : comprendre

- Fiches complètes : qui utilise l'élément, lien vers la documentation officielle.
- Fiches personnelles : un fichier de l'utilisateur ajoute ses explications et ses règles.
- `fala info <nom>`.
- Restes du système : journaux, anciennes versions snap, anciens noyaux.
- Docker complet : conteneurs arrêtés, volumes, cache de construction. Un volume peut
  contenir une base de données : son risque est élevé.
- Modèles d'IA : Ollama, Hugging Face, LM Studio, avec la taille de chaque modèle.
- Projets de code : taille par projet, projets endormis, travail non sauvegardé dans Git
  ou en ligne, commande pour recréer ce qui manque (`npm install`, `uv sync`).
- Page web en 4 écrans, carte de l'espace, place récupérable sur l'accueil.
- Sortie `--json`.

### v0.3 : suivre

- Historique des scans, comparaison et courbe : « +8 Go dans les caches ».
- Fichiers anciens (un an sans modification par défaut), installateurs déjà utilisés,
  téléchargements jamais terminés, captures d'écran regroupées par mois.
- Santé du PC : mémoire RAM, températures détaillées et ventilateur, niveau et usure de
  la batterie, programmes lancés au démarrage.
- Processus regroupés par programme : Chrome compte pour un.
- Rapport anonyme, sans nom ni chemin personnel.
- PDF, par l'impression du navigateur, sans dépendance ajoutée.
- Thème clair, en plus du thème néon.
- Icône dans le menu Ubuntu, qui ouvre la page web.

### v0.4 : nettoyer

- `fala clean` avec `--dry-run`, puis `fala undo` (voir « Nettoyage »).
- Liste à ne jamais toucher, choisie par l'utilisateur.
- Refus de toucher à un projet dont le travail n'est pas sauvegardé.
- Nouvelle vérification juste avant d'effacer un doublon. L'original reste toujours.
- Journal lisible : quoi, quand, combien de place libérée.
- Actions de `cool` depuis la page web, avec confirmation.
- Activer ou désactiver un programme au démarrage.

### Après, sans date

- Photos presque pareilles.
- Paquet `.deb`. Pas de snap : son accès au disque est limité.
- macOS (`/Applications`, Homebrew) et Windows.

## Fiches

- Écrites à la main dans le projet, lisibles hors ligne, ouvertes aux contributions.
- Les mêmes fiches servent au disque et aux programmes en cours : « gnome-shell : le
  bureau d'Ubuntu, ne pas fermer ».
- Contenu : rôle, risque vert, orange ou rouge avec sa raison, et ce qui se passe après
  un retrait.
- Sans fiche, le risque reste « inconnu ». Fala ne devine pas.

## Doublons

- Un doublon est un fichier au **contenu identique**, même si le nom change. Deux
  dossiers `node_modules` ne sont pas des doublons.
- La recherche est une commande à part : comparer le contenu de tous les fichiers ne
  tient pas dans les 30 secondes du scan.

## Nettoyage (v0.4, jamais avant)

1. Un aperçu montre ce qui partirait et la place gagnée.
2. L'utilisateur donne son accord.
3. Fala agit selon le type d'élément :

| Élément | Action | Annulation |
|---|---|---|
| Fichier personnel | Corbeille, toujours | Oui |
| Cache ou dossier qui se recrée, au risque vert | Effacement direct | Non, Fala le dit avant |
| Élément sans fiche ou au moindre doute | Corbeille | Oui |
| Élément qui demande les droits administrateur | Commande affichée, jamais lancée | Selon la commande |

4. Tout est noté dans le journal.

## Langues

- Interface : français et anglais. Ordre de choix : option `--lang`, variable
  `FALA_LANG`, langue du système, sinon anglais. Côté web : en-tête `X-Fala-Lang`.
- Messages sortis de `src/fala/i18n.py`, jamais écrits en dur dans une route.
- Code : identifiers, noms de fichiers et de fonctions en anglais.
- Commentaires et docstrings : version anglaise, puis la traduction française juste en
  dessous, dans le même bloc.

```python
def run_scan() -> list[ScannedItem]:
    """Run every scanner available on this machine.
    Lance tous les scanners disponibles sur cette machine.
    """
    # Skip sources this system doesn't have.
    # On ignore les sources absentes de ce système.
```

## Systèmes

- Linux d'abord (Ubuntu et dérivés en priorité).
- macOS et Windows : sans date, traités en annexe du guide. Un scanner par système, `available()`
  décide, le reste du code ne change pas.
- La CI tourne malgré tout sur Linux, macOS et Windows dès l'étape 15 du guide.

## Données et vie privée

- SQLite dans `~/.local/share/fala` (platformdirs), hors du projet.
- Jusqu'à la v0.2, un seul scan conservé : le nouveau remplace l'ancien. La v0.3 garde
  un historique pour comparer.
- `FALA_DATA_DIR` redirige la base, pour les tests.
- Aucune donnée ne quitte la machine. Aucun appel réseau sortant.
- Une base, un jeton ou un secret ne vont jamais dans Git.

## Sécurité

- Server sur `127.0.0.1` uniquement, jamais `0.0.0.0`.
- Jeton neuf à chaque `fala serve` (`secrets.token_urlsafe`), comparé avec
  `compare_digest`.
- Trois contrôles dans cet ordre : `Host`, puis `Origin`, puis jeton.
- `docs_url`, `redoc_url` et `openapi_url` désactivés.
- Côté page : `textContent` seulement, jamais `innerHTML` avec des données.
- Erreurs au format unique : statut + nom anglais stable + message traduit.
- Une action depuis la page web (v0.4) passe les trois contrôles et demande une
  confirmation. Elle n'utilise jamais une route `GET`.

## Terminal

- Typer pour les commandes, rich pour les tableaux et les couleurs.
- Bannière néon au lancement (`reference/banner.py`, palette Aurore).
- Tableaux : nom, source, catégorie, taille ; tri du plus gros au plus petit.
- Une commande qui ne trouve rien le dit et propose l'étape suivante
  (« As-tu lancé `fala scan` ? »).

## Web

- HTML + JavaScript purs, aucun framework.
- Dès la v0.2, 4 écrans : Accueil, Disque, Santé, Nettoyage. Les onglets actuels
  deviennent des filtres de l'écran Disque. Avant la v0.4, l'écran Nettoyage montre
  seulement la place récupérable, sans bouton pour supprimer.
- Palette et composants de `docs/DESIGN.md` (fond `#0a0a14`, dégradé Aurore).
- La page ne contient aucune donnée : elle lit le jeton dans l'URL, le range dans
  `sessionStorage`, puis le retire de la barre d'adresse.
- Parle au serveur uniquement par `/api`, avec l'en-tête `X-Fala-Token`.

## Distribution

- Code public sur GitHub, licence MIT.
- Paquet PyPI `le-fala` (le nom `fala` est pris), module `fala`.
- Trois commandes déclarées : `fala`, `waka`, `le-fala`.

## Contraintes

- Python >= 3.12, uv pour l'environnement et le build.
- Pas de dépendance ajoutée sans accord.
- `uv run ruff check .`, `uv run ruff format .` et `uv run pytest -q` passent avant
  chaque proposition de commit.
- Un commit par étape, message en français à l'impératif.

## Critères de réussite

La v0.1 est prête quand tout est coché :

- [ ] Le scan complet prend moins de 30 secondes sur un PC d'environ 1 million de fichiers.
- [ ] Aucun faux doublon : chaque groupe a un contenu identique.
- [ ] Les éléments les plus courants chez un développeur ont leur fiche et leur risque.
- [ ] Chaque texte affiché existe en français et en anglais.
- [ ] Les 22 étapes du guide sont faites.
- [ ] Les tests passent sur Linux, macOS et Windows.
- [ ] Le README a son GIF, son tableau de commandes et son schéma Mermaid.
- [x] `LICENSE` (MIT) et `CONTRIBUTING.md` sont dans le dépôt.
- [ ] Le paquet est publié sur PyPI.
- [ ] `uvx le-fala` fonctionne sur un PC vierge.

## Questions ouvertes

- Combien de scans garder dans l'historique (v0.3) ?
- Quelle dépendance accepter pour les photos presque pareilles ?

## Décisions prises sur les incohérences du guide

1. **La CLI n'importe rien du serveur.** Le guide fait appeler `fala.server.jobs` par
   `scan`, `search` et `find`, ce qui contredit la règle `cli → core → scanners`.
   Décision : la persistance du scan va dans `core/`, et le serveur comme la CLI
   l'appellent. `database.py` et `models.py` descendent donc dans `core/` ; `server/`
   les importe, ce que la règle de sens unique autorise. `ARCHITECTURE.md` sera mis à
   jour à l'étape concernée.
2. **Version de `uv_build`.** On garde la version écrite par `uv init` sur la machine
   (`>=0.12.23,<0.13.0`), pas celle du guide (`>=0.11.7,<0.12.0`). Un build qui
   contredit l'outil installé casse au pire moment, celui de la publication.
3. **Pas de faux risque.** `risk` ne vaut plus `"orange"` pour tout le monde. La colonne
   vaut `"inconnu"` tant qu'un élément n'a pas de fiche, et l'interface affiche « à
   évaluer » en couleur atténuée. Les premières fiches arrivent dès la v0.1.

## Décisions du 28 décembre 2026

1. **Les doublons passent de la v0.3 à la v0.1**, par contenu. La comparaison par nom
   donnait de fausses alertes.
2. **Les premières fiches passent de la v0.2 à la v0.1.** Publier avec un risque
   « inconnu » partout affaiblirait la promesse de Fala.
3. **La corbeille n'est plus obligatoire pour les caches.** Mettre un fichier à la
   corbeille ne libère pas de place tant qu'elle n'est pas vidée.
4. **Fala garde un historique** à partir de la v0.3, au lieu d'un seul scan.
5. **La santé du PC compte autant que le disque.** Le slogan « Comprends ton disque avant
   de le nettoyer » devient « Comprends ton PC avant d'y toucher ».
