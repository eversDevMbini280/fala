---
name: fala-design-neon
description: Utiliser pour tout travail visuel de Fala : page web (HTML/CSS/JS), bannière du terminal, couleurs, composants. Impose un design propre, soigné et cohérent, style sombre néon cyber avec dégradé.
---

# Design de Fala : propre, soigné, magnifique

Lis docs/DESIGN.md pour les couleurs et composants. Charge aussi le skill frontend-design s'il est installé.

## Principes
- Sobre d'abord : beaucoup d'espace, peu d'éléments, une seule idée forte par écran.
- Fond très sombre, accents du dégradé, lueur (glow) discrète, jamais criarde.
- Cohérence : mêmes espacements, mêmes arrondis, mêmes couleurs partout.

## Règles précises
- Espacements en multiples de 4 px : 4, 8, 12, 16, 24, 32, 48.
- Arrondis : 12 px pour les cartes, 8 px pour les boutons et champs.
- Tailles de texte : 14, 16, 20, 28, 40. Police monospace pour noms de fichiers, tailles et commandes.
- Couleurs en variables CSS uniquement. Aucune couleur écrite en dur dans un composant.
- Rouge, orange, vert réservés au niveau de risque, toujours avec un texte (jamais la couleur seule).

## Chaque composant a tous ses états
normal, survol, focus visible au clavier, actif, désactivé, chargement, vide, erreur.
Un écran vide dit quoi faire ("Lance un scan pour commencer"), il n'est jamais blanc.

## Mouvement et accessibilité
- Animations de 150 à 250 ms, et désactivées avec prefers-reduced-motion.
- Contraste de texte suffisant (niveau AA), cibles cliquables d'au moins 40 px.
- Page lisible sur téléphone (le tableau défile dans son conteneur).

## Technique
HTML + CSS + JS pur, aucun framework. Texte inséré avec textContent. Pas de script inline.
Le terminal utilise les mêmes couleurs via Rich (voir src/fala/cli/banner.py).

## Avant de dire "c'est fini"
Vérifie la liste : espacements, états, contraste, mobile, aucune couleur en dur.
Décris le rendu prévu avant de coder, attends le "oui".
