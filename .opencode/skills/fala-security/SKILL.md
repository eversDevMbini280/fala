---
name: fala-security
description: Utiliser pour tout code qui lance des commandes système, lit ou supprime des fichiers, gère des processus, ou touche au serveur local et à la page web de Fala. Impose les règles de sécurité du terminal, du serveur et du navigateur.
---

# Sécurité de Fala

Fala lit le disque de l'utilisateur et peut agir sur ses fichiers et ses processus.
Dans le doute, on refuse et on demande.

## Terminal et système
- Jamais `shell=True`. Toujours une liste : `subprocess.run(["dpkg-query", "-W"], timeout=30)`.
- Toujours un `timeout` sur une commande externe.
- Jamais `eval`, `exec`, `pickle` ni `os.system`.
- Aucun texte venant de l'utilisateur ou d'un nom de fichier n'est collé dans une commande.
- Lecture seule par défaut. Aucune écriture hors du dossier de données de Fala.
- Chemins : `Path.resolve()`, puis vérifier que le résultat reste dans un dossier autorisé.
  Les liens symboliques ne sortent pas du dossier autorisé.
- Fala ne demande jamais sudo et ne s'exécute pas en administrateur.

## Actions risquées (suppression, processus)
- Suppression : rien avant la v0.4. D'abord `--dry-run`, puis confirmation, journal toujours.
- Fichier personnel, élément sans fiche, ou au moindre doute : corbeille (`send2trash`),
  pour pouvoir annuler.
- Cache ou dossier qui se recrée, avec une fiche au risque vert : effacement direct
  autorisé. Fala dit avant l'accord que ce n'est pas annulable.
- Processus : pas ceux des autres utilisateurs, pas la liste PROTECTED, pas la chaîne
  qui a lancé Fala. Fermer demande une confirmation. En cas de doute, protégé.

## Serveur local
- Écoute 127.0.0.1 uniquement, jamais 0.0.0.0.
- Toutes les routes /api passent par verify_token (Host, Origin, jeton).
- Jeton neuf à chaque lancement, comparé avec `secrets.compare_digest`.
- Pas de CORS ouvert. Documentation automatique désactivée.
- Chaque route a un `response_model` et une limite sur le nombre de lignes renvoyées.
- En-têtes de sécurité sur la page : Content-Security-Policy "default-src 'self'",
  X-Content-Type-Options "nosniff".
- Aucune trace de pile ni chemin interne dans les réponses d'erreur.

## Page web
- `textContent` seulement, jamais `innerHTML` avec des données.
- Pas de script inline, pas de ressource externe (CDN, police distante).
- Le jeton est retiré de la barre d'adresse après lecture.

## Données et secrets
- Aucun secret, jeton, ni base de données dans Git (.gitignore).
- On ne journalise jamais le jeton.
- Dépendances : ajoutées seulement avec mon accord, versions figées par uv.lock.

## Outils de contrôle
Dans pyproject.toml, active les règles de sécurité de ruff :
```toml
[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "S", "SIM"]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101"]
```
`uv run ruff check .` doit passer. Chaque règle de sécurité a un test (sans jeton → 401,
mauvais hôte → 403, chemin hors zone → refusé).

## Façon de travailler
Avant de coder une action risquée, décris le risque et la protection prévue, attends le "oui".
