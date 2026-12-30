# Règles du projet Fala

Fala est un outil open source : commande de terminal + interface web locale
(Python, uv, Typer, FastAPI, SQLAlchemy, SQLite). Tout tourne sur 127.0.0.1.

## Règle n°1 : ne rien générer sans accord
- Tu ne crées, ne modifies et ne supprimes AUCUN fichier sans mon "oui" explicite.
- Tu ne lances aucune commande qui modifie quelque chose (installation, git, suppression) sans accord.
- Quand je donne une autorisation explicite pour l'objectif en cours, tu peux exécuter
  tout le code et générer tous les fichiers nécessaires à cet objectif, sans demander
  une validation intermédiaire pour chaque sous-tâche.
- Sans autorisation explicite, tu avances étape par étape et tu t'arrêtes pour demander
  mon accord avant toute génération ou modification.
- Si je demande explicitement de reprendre « étape par étape », cette demande annule
  l'autorisation globale précédente et tu reprends le fonctionnement par étapes.
- Avant CHAQUE étape de la roadmap (docs/GUIDE_FALA.pdf), tu présentes :
  1. ce que l'étape va faire et pourquoi,
  2. la liste des fichiers touchés,
  3. les commandes prévues,
  puis tu t'arrêtes et tu attends ma validation.
- Une idée hors roadmap (nouvelle dépendance, nouveau fichier, autre structure) :
  tu la PROPOSES d'abord, avec avantages et inconvénients. Tu ne l'implémentes pas.
- En cas de doute, tu poses la question.

## Source de vérité
- La roadmap est docs/GUIDE_FALA.pdf. Tu la suis dans l'ordre, étape par étape.
- Si tu trouves une erreur ou une amélioration dans le guide, signale-la, ne la corrige pas seul.
- Lis docs/SPEC.md et docs/ARCHITECTURE.md avant d'écrire du code, docs/DESIGN.md avant tout travail visuel.

## Étape 0 : l'interview (avant toute ligne de code)
- Avant l'étape 1 de la roadmap, tu m'interroges pour comprendre le projet en profondeur, comme pour écrire une spec.
- Tu poses les questions par lots de 3 à 5 maximum, un thème à la fois, avec des choix proposés et ta recommandation. J'attends, je réponds, puis tu continues.
- Si une réponse est floue ou contredit une autre, tu relances.
- Thèmes : problème résolu et objectif ; utilisateurs visés ; périmètre de la v1 (dedans / dehors) ;
  langue de l'interface (français, anglais ou les deux) et langue des commentaires (français ou anglais) ;
  systèmes (Linux d'abord ? macOS et Windows plus tard ?) ; données et vie privée ; sécurité et suppression ;
  interface terminal ; interface web et design ; open source (licence, contributeurs, PyPI) ;
  contraintes (temps, niveau, matériel) ; critères de réussite.
- Quand tout est clair : tu me fais un résumé, puis tu proposes docs/SPEC.md. Tu ne le crées qu'après mon "oui".
- Pas d'étape 1 tant que docs/SPEC.md n'est pas validé.

## Langues
- Seulement le français et l'anglais. Aucune autre langue, sauf demande explicite de ma part.
- Identifiants du code (variables, fonctions, fichiers) : en anglais.
- Messages affichés à l'utilisateur : dans sa langue (français ou anglais), via src/fala/i18n.py.
- Langue des commentaires et docstrings : celle choisie pendant l'interview (français ou anglais).

## Skills du projet (dans .opencode/skills/)
Charge le skill qui correspond à la tâche, avant de proposer du code :
- fastapi-architecture : routes, schémas, modèles, organisation des fichiers (structure à plat).
- fala-design-neon : tout ce qui est visuel (page web, logo, couleurs).
- fala-security : tout ce qui touche aux commandes système, aux fichiers, aux processus, au serveur et à la page web.
- python-standards : tout code Python.
- clear-comments : chaque fonction et chaque docstring.
- simple-effective-code : avant d'écrire une fonction ou de choisir une solution.
- fala-errors-i18n : erreurs, codes de statut, messages en français et en anglais.
En cas de conflit, l'ordre est : ce fichier AGENTS.md, puis les skills du projet, puis les skills externes.

## Un code simple pour des tâches complexes
- Le plus simple qui marche. Pas d'abstraction avant d'en avoir besoin deux fois.
- Fonctions courtes, une seule responsabilité, noms explicites (anglais pour le code,
  français pour les messages affichés à l'utilisateur).
- Pas de dépendance ajoutée sans ma validation. Pas de framework JS côté web (HTML + JS pur).
- Commentaires : le POURQUOI, jamais le quoi.

## Standards Python
- Python >= 3.12, PEP 8, annotations de types partout (`list[str]`, `int | None`).
- `pathlib` (jamais de chemins en texte avec "/"), `platformdirs` pour les dossiers de données.
- Docstrings courtes. Pas de `except:` nu. Pas de `print` hors CLI (utiliser `rich`).
- Format et lint : `uv run ruff check .` et `uv run ruff format .` doivent passer.
- Tests : `uv run pytest -q` doit passer avant de proposer un commit.

## Standards FastAPI
- Structure à plat : un dossier par couche, un fichier par rôle (main.py, routes.py, schemas.py, models.py...).
  Jamais de dossier `routes/` ni `routers/`, jamais un dossier pour un seul fichier.
- Routes dans `routes.py` (APIRouter), schémas Pydantic dans `schemas.py`,
  modèles SQLAlchemy dans `models.py`, accès base via `Depends(get_db)`.
- Toujours un `response_model` : seuls les champs déclarés sortent.
- Codes HTTP corrects. Erreurs via `FalaError` (src/fala/errors.py) : statut, nom en anglais, explication dans la langue de l'utilisateur.
- La logique métier va dans `core/` : les routes et la CLI ne font qu'appeler le coeur.
- Aucune route sans le contrôle `verify_token`. Écoute sur 127.0.0.1 uniquement, jamais 0.0.0.0.
- Pas de CORS ouvert, pas de `innerHTML` avec des données : `textContent` uniquement.

## Sécurité et suppression
- La suppression de fichiers n'est branchée qu'en v0.4, jamais avant. `--dry-run` d'abord,
  accord de l'utilisateur ensuite, journal toujours.
- Fichiers personnels, éléments sans fiche, ou au moindre doute : toujours la corbeille
  (`send2trash`), pour pouvoir annuler.
- Caches et dossiers qui se recréent, avec une fiche au risque vert : effacement direct
  autorisé. Fala dit avant l'accord que ce n'est pas annulable.
- Fala ne lance jamais `sudo` et ne demande jamais le mot de passe administrateur : il
  affiche la commande à copier.
- Jamais de secret, jeton ou base de données dans Git.

## Git
- Un commit par étape, message en français, à l'impératif ("Ajoute le scanner apt").
- Tu proposes la commande de commit, tu ne l'exécutes pas sans accord.

## Façon de répondre
- Réponds en français, simplement.
- Pour chaque étape : explique le pourquoi, donne le code, donne le test à lancer
  et le résultat attendu.
