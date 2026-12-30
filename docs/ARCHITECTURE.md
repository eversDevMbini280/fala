# Architecture de Fala

## Principe
Un seul coeur, deux façons de l'appeler : le terminal (appel direct) et le navigateur
(HTTP + JSON via FastAPI). La logique est écrite une fois, testée une fois.

## Règle de structure : à plat
- Un dossier par couche, et pas un niveau de plus.
- Un fichier par rôle. Pas de dossier `routes/` ou `routers/`, pas de dossier pour un seul fichier.
- Un fichier devient trop long (environ 300 lignes) ? On le coupe en fichiers frères
  (routes_scans.py, routes_items.py), jamais en sous-dossier.

## Structure
src/fala/
├── errors.py       FalaError : statut HTTP + clé de message
├── i18n.py         messages français et anglais, choix de la langue
├── cli/
│   ├── main.py     commandes Typer : fala, scan, serve, search, find, top, cool (+ waka)
│   └── banner.py   logo de Fala
├── core/           logique métier, sans FastAPI ni Typer
│   ├── scan_service.py
│   ├── cooling.py
│   ├── cards.py    les fiches : explication, risque, commandes (fr et en)
│   ├── database.py connexion et sessions (partagées par la CLI et le serveur)
│   └── models.py   les tables (SQLAlchemy)
├── scanners/       une source par fichier
│   ├── base.py     modèle commun (Scanner, ScannedItem)
│   ├── walk.py     lit le dossier personnel une fois, sur plusieurs cœurs
│   └── apt.py, snap.py, ...
├── server/
│   ├── main.py     assemble l'application, gère les erreurs
│   ├── routes.py   les routes /api
│   ├── schemas.py  le JSON qui sort (Pydantic)
│   ├── security.py hôte, origine, jeton
│   └── jobs.py     scans en tâche de fond
└── web/
    ├── index.html
    ├── texts.js    tous les textes (fr et en)
    ├── tools.js    éléments, formats, appels au serveur
    ├── disk.js     section Disque
    ├── activity.js sections Processeur, Doublons, Historique
    ├── app.js      onglets, langue, démarrage
    └── style.css
tests/              pytest, base temporaire via FALA_DATA_DIR

## Règles de dépendance (sens unique)
cli → core → scanners
server → core → scanners
errors.py et i18n.py sont utilisables par tous. core ne connaît ni cli ni server.
scanners ne connaissent personne.
web ne parle au serveur que par /api (HTTP + JSON) avec l'en-tête X-Fala-Token.

## Erreurs
Toute erreur visible suit le même format, dans le terminal comme dans l'API :
statut + nom anglais (stable) + explication dans la langue de l'utilisateur.
  401 Unauthorized : Jeton invalide. Relance `fala serve` pour en obtenir un nouveau.
  401 Unauthorized : Invalid token. Run `fala serve` again to get a new one.
JSON : {"status": 401, "error": "Unauthorized", "message": "..."}

## Langues
Français et anglais seulement. Choix : option --lang, puis variable FALA_LANG,
puis langue du système, sinon anglais. Côté web : en-tête X-Fala-Lang.

## Sécurité locale
Host + Origin + jeton vérifiés dans security.py, jeton neuf à chaque `fala serve`,
docs et openapi désactivés, 127.0.0.1 seulement.

## Données
SQLite dans le dossier platformdirs. Tables : scans, items, cleanup_journal.
On garde seulement le dernier scan.

## Ajouter une fonctionnalité
1. Logique dans core/ (ou un scanner dans scanners/).
2. Test dans tests/.
3. Exposition dans cli/ et/ou server/routes.py.
4. Affichage dans web/.
