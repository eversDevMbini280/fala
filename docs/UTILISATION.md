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
du travail non enregistré ; une confirmation est demandée. Avant, Fala nomme les
programmes lancés par ce processus : ils peuvent se fermer avec lui, ou continuer
seuls. Si un processus est en pause, `cool` propose d'abord de le reprendre.

## Interface web locale

```bash
uv run fala serve --no-open
```

Le serveur écoute uniquement sur `127.0.0.1`. Fala affiche une URL contenant un
jeton local ; ne partage pas cette URL. `fala serve` peut ouvrir le navigateur
automatiquement.

Tout ce que fait le terminal se fait aussi dans la page :

| Commande | Dans la page |
|---|---|
| `fala scan` | bouton « Analyser » |
| `fala search` | recherche de la section « Disque » |
| `fala find` | bouton « Filtres » : taille minimale et catégorie |
| `fala report` | choix « Par source », et les exports sous la liste |
| `fala duplicates` | section « Doublons » |
| `fala top` | section « Processeur » |
| `fala cool` | « Ralentir », « Mettre en pause », « Reprendre », « Fermer » |
| `--lang` | choix de la langue, en haut |

Fala refuse d'agir sur lui-même, sur le système, sur les processus d'un autre utilisateur et
sur le navigateur qui affiche la page. Fermer demande toujours une confirmation, et montre
ce qui peut se fermer avec le programme.

## Langue

Français et anglais sont disponibles :

```bash
uv run fala --lang fr scan
uv run fala --lang en scan
FALA_LANG=en uv run fala top
```

La page web suit la langue du navigateur ; tu peux la changer en haut de la page.

## Fiches et risque

Chaque élément reconnu a une fiche : ce que c'est, ce qui arrive si tu l'enlèves, et ce
qu'il faut vérifier. `fala search <nom>` l'affiche dans le terminal. Sur la page, clique
sur le risque d'un élément.

| Risque | Ce que cela veut dire |
|---|---|
| se recrée | revient tout seul ou avec une commande |
| à vérifier | peut encore servir |
| à garder | à ne pas supprimer à la main |
| à évaluer | Fala ne connaît pas cet élément et ne devine pas |

Fala affiche des commandes propres, mais ne les lance jamais.

La ligne « Non identifié » est la place utilisée que Fala ne reconnaît pas ou ne peut pas
lire sans `sudo`.

## Limites actuelles

- pas de suppression avant la v0.4 ;
- pas encore de recherche de fichiers anciens ;
- Linux uniquement pour la v1 ;
- aucune donnée n'est envoyée à l'extérieur.
