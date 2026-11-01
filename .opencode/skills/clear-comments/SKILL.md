---
name: clear-comments
description: Utiliser chaque fois que tu écris ou modifies une fonction, une classe ou un commentaire. Impose des docstrings courtes et simples qui expliquent le comportement, sans long paragraphe.
---

# Commentaires clairs

Langue : celle choisie pendant l'interview (français ou anglais, une seule dans tout le projet).

## Docstring d'une fonction
1. Une ligne : ce que fait la fonction, à l'indicatif, moins de 80 caractères.
2. Si le comportement n'est pas évident : 1 à 3 lignes qui expliquent comment elle se comporte
   (ce qu'elle renvoie, ce qui se passe en cas de problème).
3. Pas de rubrique "Args" si les noms et les types suffisent.

Bon exemple :
```python
def is_protected(proc: psutil.Process) -> bool:
    """Dit si on ne doit pas toucher à ce processus.

    Renvoie True pour le système, les processus des autres utilisateurs et notre
    propre terminal. En cas de doute (accès refusé), renvoie aussi True.
    """
```

Mauvais exemples :
- `"""Fonction qui vérifie si le processus est protégé."""` (répète le nom).
- Un paragraphe de 10 lignes qui raconte l'histoire du projet.

## Commentaires dans le code
- Ils expliquent le POURQUOI, jamais le quoi.
- Un commentaire par idée non évidente, pas un par ligne.
- Pas de code mis en commentaire : on le supprime, Git le garde.
- Un `# noqa` ou `# type: ignore` est toujours suivi de la raison.

## Modules
Une docstring d'une ligne en haut de chaque fichier : son rôle.
