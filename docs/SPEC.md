# Spécification de Fala (v0.1)

Ce document fixe ce que Fala fait, pour qui, et à quoi on reconnaîtra qu'il est fini.
La roadmap détaillée est `docs/GUIDE_FALA.md` (22 étapes). L'architecture est dans
`docs/ARCHITECTURE.md`, le visuel dans `docs/DESIGN.md`.

## Objectif

Montrer ce qui occupe le disque et le processeur, expliquer à quoi chaque élément sert et
son niveau de risque, puis laisser l'utilisateur décider. Fala ne cherche pas à nettoyer
plus vite : il cherche à éviter la suppression faite au hasard.

La première version publique est la v0.1, sur PyPI. Elle explique, sans rien supprimer.
`top` et `cool` y comptent autant que l'analyse du disque.

Slogan : « Comprends ton PC avant d'y toucher ». Il remplace « Comprends ton disque avant
de le nettoyer » partout où l'ancien apparaît, bannière comprise.

## Non-objectifs

- Pas de service en ligne : Fala lit le disque local, un serveur distant ne le peut pas.
- Pas de compte, pas de synchronisation, pas de télémétrie.
- Pas de suppression de fichiers avant la v0.4.

## Publics

La v0.1 vise d'abord les **développeurs Linux** : `node_modules`, environnements Python,
images Docker et caches sont les premiers éléments expliqués. L'outil reste lisible par
les autres :

- **Débutants** : messages clairs, risque visible, rien d'irréversible par défaut.
- **Experts** : options longues (`--large`, `--category`, `--limit`), filtres, sorties
  lisibles dans un terminal de 80 colonnes.

Un seul outil sert les deux : la différence se joue dans les options, pas dans deux
interfaces séparées.

## Périmètre de la v0.1

**Dedans**

- Scan Linux en lecture seule : paquets apt, snap, flatpak, pip et npm, images Docker,
  outils de développement, dossier personnel, caches, gros fichiers et corbeille.
- Tout le disque est compté : logiciels de `/opt` et `/usr/local`, journaux, caches et
  données de `/var`, volumes Docker. Ce que Fala ne reconnaît pas, ou ne peut pas lire sans
  `sudo`, apparaît dans une ligne « Non identifié ». Le total suit donc le disque réel.
- Enregistrement du dernier scan en SQLite, pour que `search` et `find` répondent vite.
- Une dizaine de fiches « c'est quoi ça ? » écrites à la main : `node_modules`, venv,
  Docker, caches, etc. Chaque fiche donne le niveau de risque de l'élément, affiché en
  badge dans le terminal et sur la page.
- Sans fiche précise, un élément reçoit la fiche de sa famille, par exemple « logiciel
  installé à la main ». Fala affiche des commandes propres, mais ne les lance jamais.
- Doublons : fichiers au contenu identique, avec la commande à part `fala duplicates`.
- Rapport du dernier scan, avec export HTML et CSV.
- Interface web locale : elle fait tout ce que font les commandes, y compris calmer un
  processus. Quatre sections : Disque, Processeur, Doublons, Historique.
- Commandes : `fala`, `fala scan`, `fala search`, `fala find`, `fala top`, `fala cool`,
  `fala report`, `fala duplicates`, `fala serve`, `waka`.
- Tests automatiques (sécurité de l'API, refroidissement) et CI sur trois systèmes.

**Dehors, avec la version prévue**

| Fonction | Version |
|---|---|
| Catégories par extension, fiches supplémentaires (`knowledge/`) | v0.2 |
| `fala info <nom>` | v0.2 |
| `fala find --old` | v0.3 |
| `fala clean` avec `--dry-run`, puis `fala undo` | v0.4 |
| Scanners macOS (`/Applications`, Homebrew) et Windows | annexe, après la v0.1 |

La suppression ne branche jamais avant la v0.4 : plan d'abord, application ensuite,
toujours via la corbeille, toujours avec journal.

## Vitesse

- `fala scan` complet : moins de 30 secondes pour 500 000 fichiers sur un SSD.
- `fala duplicates` n'entre pas dans cette limite. Il compare d'abord les tailles, puis le
  contenu des seuls fichiers de même taille.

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

- v0.1 : Linux (Ubuntu et dérivés en priorité).
- macOS et Windows : hors v0.1, traités en annexe. Un scanner par système, `available()`
  décide, le reste du code ne change pas.
- La CI tourne malgré tout sur Linux, macOS et Windows dès l'étape 15 du guide.

## Données et vie privée

- SQLite dans `~/.local/share/fala` (platformdirs), hors du projet.
- Un seul scan conservé : le nouveau remplace l'ancien.
- `FALA_DATA_DIR` redirige la base, pour les tests.
- Aucune donnée ne quitte la machine. Aucun appel réseau sortant.
- Une base, un jeton ou un secret ne vont jamais dans Git.

## Sécurité

- Server sur `127.0.0.1` uniquement, jamais `0.0.0.0`.
- Jeton neuf à chaque `fala serve` (`secrets.token_urlsafe`), comparé avec
  `compare_digest`.
- Trois contrôles dans cet ordre : `Host`, puis `Origin`, puis jeton.
- Agir sur un processus depuis la page : le serveur vérifie qu'il s'agit du même processus,
  refuse les processus protégés et le navigateur de la page. Fermer demande confirmation.
- En-têtes `Content-Security-Policy` et `X-Content-Type-Options` : aucun autre site ne peut
  encadrer la page.
- `docs_url`, `redoc_url` et `openapi_url` désactivés.
- Côté page : `textContent` seulement, jamais `innerHTML` avec des données.
- Erreurs au format unique : statut + nom anglais stable + message traduit.

## Terminal

- Typer pour les commandes, rich pour les tableaux et les couleurs.
- Bannière néon au lancement (`reference/banner.py`, palette Aurore).
- Tableaux : nom, source, catégorie, taille ; tri du plus gros au plus petit.
- Une commande qui ne trouve rien le dit et propose l'étape suivante
  (« As-tu lancé `fala scan` ? »).

## Web

- HTML + JavaScript purs, aucun framework.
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

La check-list finale du guide, en entier, et les objectifs de la v0.1 :

- [ ] Les 22 étapes du guide sont faites, dans l'ordre.
- [x] Les tests passent sur Linux, macOS et Windows.
- [x] Le README a son GIF, son tableau de commandes et son schéma Mermaid.
- [x] `LICENSE` (MIT) et `CONTRIBUTING.md` sont dans le dépôt.
- [ ] Le paquet est publié sur PyPI.
- [ ] `uvx le-fala` fonctionne sur un PC vierge.
- [ ] `fala scan` respecte la limite de vitesse.
- [x] Une dizaine de fiches sont écrites, avec leur niveau de risque.
- [x] `fala duplicates` ne signale que des fichiers au contenu identique.
- [x] Tous les textes affichés existent en français et en anglais.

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
3. **Pas de faux risque.** `risk` ne vaut plus `"orange"` pour tout le monde. Seul un
   élément qui a une fiche reçoit un niveau de risque. Les autres restent à `"inconnu"`,
   et l'interface affiche « à évaluer » en couleur atténuée.

## Chemin vers la v0.1

1. [x] Corriger le test qui échoue sur GitHub.
2. [x] Corriger les tailles Docker et Flatpak.
3. [x] Accélérer le scan : dossier personnel et outils de développement.
4. [x] Trouver les vrais doublons.
5. [x] Écrire les premières fiches et afficher le risque.
6. [x] Traduire les textes restés seulement en français.
7. [x] Changer le slogan et finir le README avec son image de démo.
8. [ ] Publier sur PyPI. Avant : mettre des adresses complètes pour les images du README
   (PyPI ne lit pas les chemins du dépôt), y remettre `uv tool install le-fala`, et essayer
   Fala sur un vrai PC.
