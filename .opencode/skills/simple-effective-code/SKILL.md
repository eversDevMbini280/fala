---
name: simple-effective-code
description: Utiliser avant d'écrire une fonction, de choisir une solution ou de modifier du code existant. Impose un code simple que tout le monde lit, et efficace pour résoudre des problèmes complexes.
---

# Un code simple qui résout des problèmes complexes

Ces règles sont inspirées de bonnes pratiques d'ingénierie très répandues (penser avant
de coder, simplicité d'abord, changements ciblés, objectif vérifiable). Elles sont écrites
avec nos mots, pour Fala.

## 1. Réfléchir avant de coder
- Dis ce que tu as compris et ce que tu supposes. Si c'est flou, pose la question.
- Si plusieurs solutions existent, présente-les avec leurs avantages et inconvénients.
- Rien n'est écrit avant mon "oui".

## 2. La simplicité d'abord
- La solution la plus simple qui marche. Pas de fonction "au cas où".
- Pas d'abstraction avant le troisième besoin identique.
- Un débutant doit pouvoir lire la fonction de haut en bas sans deviner.

## 3. Des changements ciblés
- Tu ne modifies que ce que l'étape demande. Pas de nettoyage "au passage".
- Une amélioration repérée ailleurs : tu me la signales, tu ne l'appliques pas.

## 4. Un objectif vérifiable
- Avant le code : écris comment on saura que ça marche (un test, une commande, un résultat attendu).
- Après le code : lance la vérification et dis ce qui s'est passé.

## Comment résoudre un problème complexe avec du code simple
- Découpe : un grand problème = une suite de petites fonctions qui font chacune une chose.
- Les fonctions pures (données en entrée, résultat en sortie) vont dans core/.
  Les effets (lire le disque, afficher, répondre en HTTP) restent aux bords (cli/, server/).
- Retours anticipés (`if not x: return`) plutôt que des blocs imbriqués.
- Des noms qui disent l'intention : `find_large_items`, pas `process_data`.
- Des données claires (dataclass) plutôt que des dictionnaires mystérieux.
- Le plus souvent, une fonction fait moins de 20 lignes et a moins de 3 niveaux d'indentation.
- Aucun truc "astucieux" : si une ligne demande un commentaire pour être comprise, réécris-la.
- Efficacité : mesure avant d'optimiser. Un scan lent se règle avec un thread et un
  enregistrement en base, pas avec du code compliqué.
