# Utiliser Fala

Fala comprend le disque avant toute opération de nettoyage. En v1, il ne
supprime aucun fichier : le scan est en lecture seule et les résultats restent
sur la machine.

## Écran d'accueil

```bash
uv run fala
```

Le menu propose :

1. `scan` : analyser le disque ;
2. `search` : chercher un élément du dernier scan ;
3. `find` : filtrer les éléments ;
4. `top` : voir les processus qui utilisent le CPU ;
5. `cool` : proposer de calmer un processus gourmand ;
6. `serve` : ouvrir l'interface web locale.

Une ligne vide quitte le menu.

## Scanner le disque

```bash
uv run fala scan
```

Le résultat est enregistré dans SQLite, dans le dossier de données local de
l'utilisateur. Pour les tests, `FALA_DATA_DIR` permet d'utiliser un autre
dossier :

```bash
FALA_DATA_DIR=/tmp/fala-test uv run fala scan
```

## Rechercher et filtrer

```bash
uv run fala search chrome
uv run fala search chrome --limit 5
uv run fala find --large 100
uv run fala find --category application --limit 10
```

La taille de `--large` est exprimée en mégaoctets. Ces commandes utilisent le
dernier scan enregistré ; lance `fala scan` si aucun résultat n'est disponible.

## Trouver les fichiers en double

```bash
uv run fala duplicates
uv run fala duplicates --min-size 0.1 --limit 50
```

Fala compare le contenu des fichiers du dossier personnel, à partir de 1 Mo par
défaut. Il ignore la corbeille, `node_modules`, `venv` et `.venv`. Rien n'est
supprimé : deux copies identiques peuvent être utiles toutes les deux.

## Observer et calmer le CPU

```bash
uv run fala top
uv run fala top --count 5
uv run fala cool --threshold 95
```

`top` affiche la température quand elle est disponible et les processus les
plus actifs. `cool` protège Fala, son terminal, les processus système et les
processus appartenant à un autre utilisateur. Fermer un processus peut perdre
du travail non enregistré ; une confirmation est demandée.

## Interface web locale

```bash
uv run fala serve --no-open
```

Le serveur écoute uniquement sur `127.0.0.1`. Fala affiche une URL contenant un
jeton local ; ne partage pas cette URL. `fala serve` peut ouvrir le navigateur
automatiquement.

## Langue

Français et anglais sont disponibles :

```bash
uv run fala --lang fr scan
uv run fala --lang en scan
FALA_LANG=en uv run fala top
```

## Catégories et risque en v1

La catégorisation est volontairement prudente. Le scanner apt classe ses
paquets comme `application`. Les catégories `systeme` et `perso` sont prévues
pour les futurs scanners de fichiers.

Le risque reste `inconnu` en v1 : Fala ne prétend pas savoir automatiquement
qu'un élément peut être supprimé. Les catégories enrichies et les explications
arriveront dans une version ultérieure.

## Limites actuelles

- pas de suppression avant la v0.4 ;
- pas encore de recherche de fichiers anciens ;
- Linux uniquement pour la v1 ;
- aucune donnée n'est envoyée à l'extérieur.
