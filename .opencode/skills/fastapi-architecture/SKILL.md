---
name: fastapi-architecture
description: Utiliser pour toute création ou modification de routes, schémas, modèles SQLAlchemy, sécurité ou organisation des fichiers du serveur FastAPI de Fala. Impose une structure à plat et les bonnes pratiques FastAPI.
---

# Architecture FastAPI de Fala

Avant d'écrire du code, lis docs/ARCHITECTURE.md.

## Structure à plat (règle absolue)
- Un dossier par couche (cli, core, scanners, server, web), pas un niveau de plus.
- Un fichier par rôle dans server/ : main.py, routes.py, schemas.py, models.py,
  database.py, security.py, jobs.py.
- Interdit : un dossier routes/ ou routers/, un dossier pour un seul fichier,
  un __init__.py rempli de logique, un fichier utils.py ou helpers.py fourre-tout.
- routes.py dépasse environ 300 lignes ? On crée des fichiers frères au même niveau
  (routes_scans.py, routes_items.py). Jamais de sous-dossier.
- Un doute sur l'emplacement d'un code ? Propose-moi 2 options, ne devine pas.

## Le rôle de chaque fichier
- main.py : crée l'application, branche le routeur, les gestionnaires d'erreurs, la page web.
- routes.py : associe une adresse à une fonction. Elle appelle core/ et renvoie le résultat.
- schemas.py : décrit le JSON qui sort et celui qui entre (Pydantic).
- models.py : décrit les tables (SQLAlchemy).
- database.py : connexion, session, get_db.
- security.py : Host, Origin, jeton.

## Checklist pour une nouvelle route
1. La logique est-elle dans core/ ? La route ne fait qu'appeler et renvoyer.
2. Un schéma de sortie existe-t-il (`response_model`) ?
3. La session vient-elle de `Depends(get_db)` ?
4. La route est-elle sous le routeur protégé par `verify_token` ?
5. Les erreurs passent-elles par `FalaError` ?
6. Un test existe-t-il (succès + refus sans jeton) ?

## Interdits
- Logique métier dans routes.py. SQL écrit à la main. Écoute sur 0.0.0.0.
- CORS ouvert. Données utilisateur injectées avec innerHTML.
- Nouvelle dépendance sans accord.

## Façon de travailler
Propose avant de générer : décris le plan et les fichiers touchés, attends le "oui".
