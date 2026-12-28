# Construire Fala

**Le guide pas à pas pour créer un outil qui se lance dans le terminal et s'ouvre dans le navigateur, en local, sur ton PC.**

*Analyste · Architecte · Expérimentateur*

Python · uv · Typer · FastAPI · SQLAlchemy · SQLite

Guide v1 · 26 octobre 2026

---

## Comment lire ce guide

Ce guide est écrit pour trois façons d'apprendre. Chaque étape suit le même moule, avec des étiquettes : tu peux lire en diagonale et t'arrêter sur ce qui t'intéresse.

| Profil | Ce qu'il cherche | Étiquette dans le guide |
|---|---|---|
| **L'Analyste** | veut comprendre le pourquoi | **POURQUOI** : la raison d'être et l'origine de chaque choix. Rien n'est posé sans explication. |
| **L'Architecte** | veut voir l'ensemble | **VUE GLOBALE** : des schémas et la place de chaque pièce, avant d'entrer dans le détail. |
| **L'Expérimentateur** | veut essayer | **À TOI DE JOUER** : une commande à taper, le résultat attendu (**TU DOIS VOIR**) et quoi faire si ça bloque (**SI ÇA BLOQUE**). |

> [!NOTE]
> **À RETENIR** : la bande **EN BREF**, en haut de chaque étape, résume l'essentiel en une phrase. Si tu es pressé, lis seulement celles-là, puis reviens au détail quand tu en as besoin.

Tout le code de ce guide a été exécuté et testé : tests automatiques, serveur réel et page ouverte dans un navigateur.

## Le plan en 9 parties

| # | Partie | Contenu | Étapes |
|---|---|---|---|
| 1 | Comprendre avant de coder | Terminal, « en local », pourquoi rien à héberger, schémas | lecture |
| 2 | Préparer le projet | uv, dépendances, Git | étapes 1 à 3 |
| 3 | Le terminal | La commande `fala` et les scanners | étapes 4 à 5 |
| 4 | Le serveur (back-end) | Base de données, API, sécurité, scans | étapes 6 à 10 |
| 5 | Le navigateur | La page qui parle au serveur | étape 11 |
| 6 | Tester et attaquer | Tests automatiques et 6 expériences | étapes 12 à 13 |
| 7 | Publier | GitHub, tests sur 3 systèmes, PyPI | étapes 14 à 16 |
| 8 | Le README | Structure, Markdown, images, modèle | étapes 17 à 19 |
| 9 | Les commandes de Fala | `search`, `find`, `top` et `cool` | étapes 20 à 22 |

---

# Partie 1 : Comprendre avant de coder

*Ce qu'est un outil de terminal, ce que veut dire « en local » et pourquoi il n'y a rien à héberger.*

**Objectifs :**

- Expliquer localhost et un port avec tes mots
- Dire pourquoi Fala n'a pas besoin de Render
- Suivre un clic de la page jusqu'au disque

## 1.1 Un outil de terminal, c'est quoi ?

Un outil de terminal est un programme que tu lances en tapant son nom. Le terminal cherche ce nom dans une liste de dossiers appelée **PATH**, puis exécute le fichier trouvé.

Pour que `fala` devienne une commande, on le déclare dans `pyproject.toml`, rubrique `[project.scripts]` : « crée une commande `fala` qui appelle cette fonction Python ». À l'installation, `uv` fabrique un petit fichier lanceur (dans `.venv/bin`, ou dans `~/.local/bin` si l'outil est installé globalement).

```mermaid
flowchart LR
    A["1. Tu tapes<br/>fala scan"] --> B["2. Le terminal cherche<br/>« fala » dans le PATH"]
    B --> C["3. Le lanceur appelle<br/>fala.cli.main:app"]
    C --> D["4. Typer lit « scan »<br/>et appelle la fonction scan()"]
```

*La commande n'est qu'un petit fichier qui relie un nom à une fonction Python.*

> [!NOTE]
> **À RETENIR** : origine : sous Unix, chaque outil fait une seule chose (`ls`, `grep`) et on les combine. `fala` suit la même idée, avec des sous-commandes : `fala scan`, `fala serve`…

## 1.2 « En local », ça veut dire quoi ?

Un site normal a deux rôles : le **client** (ton navigateur, qui demande) et le **serveur** (un programme, qui répond). D'habitude ils sont sur deux machines. « En local », ils sont sur le même PC.

| Terme | Ce que ça veut dire | Chez Fala |
|---|---|---|
| `127.0.0.1` | L'adresse qui signifie « cet ordinateur-ci ». | Les données ne quittent jamais la machine. |
| `localhost` | Un nom qui pointe vers `127.0.0.1`. | Même chose, en lisible. |
| Port | Le numéro de la « porte » d'un programme (de 0 à 65535). Un PC en a des milliers. | `8765` |
| HTTP + JSON | La langue commune : HTTP pour demander, JSON pour répondre avec des données. | Entre la page et le serveur. |

> [!TIP]
> **ASTUCE** : ton PC est un immeuble. `127.0.0.1` est ton propre appartement, le port est le numéro de la porte intérieure, et Uvicorn est le gardien derrière la porte 8765 : il n'ouvre qu'à ceux qui sont déjà chez toi.

Des outils connus fonctionnent ainsi : Jupyter (port 8888 par défaut, avec un jeton dans l'URL), Ollama (`127.0.0.1:11434`) ou l'interface de Syncthing (`127.0.0.1:8384`).

## 1.3 Faut-il héberger le back-end (Render…) ?

**Non**, et c'est même impossible pour cet outil. Fala doit lire ton disque, tes applications, ta corbeille. Un serveur chez un hébergeur ne voit que ses propres disques.

| App en ligne (ex. Wedding241) | Fala : tout en local |
|---|---|
| Des tas de navigateurs partout dans le monde → Internet → Serveur chez l'hébergeur (ex. Render) + sa base. Il ne voit que **ses** disques. Il ne peut pas lire le tien. | Ton navigateur sur ton PC → `127.0.0.1` (ne sort pas) → Serveur Fala + **tes** fichiers, **tes** paquets. Il voit **ton** disque. Rien ne quitte le PC. |

- **Vie privée** : analyser ton PC et envoyer la liste de tes fichiers ailleurs serait une mauvaise idée. En local, rien ne sort.
- **Coût et entretien** : aucun serveur à payer, surveiller ou protéger contre Internet.
- **Ce qui se publie** : le code (sur GitHub) et le paquet (sur PyPI). Chaque utilisateur installe sa copie et lance son propre serveur, sur son PC.

> [!NOTE]
> **À RETENIR** : distribuer n'est pas héberger. Wedding241 doit être en ligne parce que des gens très différents s'y connectent. Fala est comme Firefox ou LibreOffice : on l'installe, il tourne chez soi.

> [!WARNING]
> **ATTENTION** : si un jour tu veux une version en ligne, ce sera un autre produit : comptes, données partagées, sécurité Internet. Pas pour la version 1.

## 1.4 Le grand schéma

```mermaid
flowchart TB
    subgraph PC["TON ORDINATEUR : tout reste dans cette boîte"]
        T["Terminal<br/>fala, fala scan, waka"]
        N["Navigateur<br/>la page web (HTML + JS)"]
        S["Back-end (serveur local)<br/>FastAPI + Uvicorn<br/>127.0.0.1 + jeton"]
        C["Cœur partagé (services)<br/>scan, risque, doublons, nettoyage"]
        SC["Scanners<br/>apt, snap, fichiers…"]
        DB[("Base SQLite<br/>résultats + journal")]
        K["Connaissances<br/>fiches YAML + règles"]
        T -->|appel direct| C
        N -->|HTTP + JSON| S
        S --> C
        C --> SC
        C --> DB
        C --> K
    end
```

Le terminal appelle le cœur directement : c'est le même programme Python. La page web vit dans le navigateur, un autre programme : elle ne peut pas appeler tes fonctions Python, elle doit passer par le réseau local (HTTP + JSON). C'est le rôle du back-end.

Le cœur ne sait pas qui l'appelle (terminal ou serveur). Résultat : **une seule logique, écrite une fois, testée une fois.**

## 1.5 Le trajet d'un clic

| # | Acteur | Ce qui se passe | Où |
|---|---|---|---|
| 1 | **Le navigateur** | `app.js` appelle `fetch("/api/items")` avec l'en-tête `X-Fala-Token` | navigateur |
| 2 | **Uvicorn** | reçoit la requête sur `127.0.0.1:8765` et la passe à FastAPI | serveur Python |
| 3 | **security.py** | contrôle `Host`, `Origin` et jeton : sinon réponse 401 ou 403 | serveur Python |
| 4 | **routes.py** | la fonction `lister()` de la route `GET /api/items` s'exécute | serveur Python |
| 5 | **SQLAlchemy** | `database.py` ouvre une session et lit la table `items` (SQLite) | serveur Python |
| 6 | **schemas.py** | `ItemOut` transforme les lignes en JSON propre | serveur Python |
| 7 | **Le navigateur** | reçoit le JSON et écrit la liste avec `textContent` | navigateur |

Ces sept étapes durent quelques millisecondes. Tu les verras toi-même à l'étape 11, dans l'onglet Réseau du navigateur (touche F12).

## 1.6 Protéger la communication locale

« Local » ne veut pas dire « sans danger » : une page web ouverte dans ton navigateur peut essayer d'envoyer des requêtes vers `127.0.0.1`. Quatre menaces, quatre protections.

| Menace | Protection | Où dans le code |
|---|---|---|
| Un site malveillant appelle ton serveur | Jeton secret exigé dans l'en-tête `X-Fala-Token`, et aucun accès CORS accordé : le navigateur bloque les sites étrangers. | `security.py` |
| Un faux nom de domaine redirigé vers `127.0.0.1` (« DNS rebinding ») | Vérifier que l'en-tête `Host` vaut `127.0.0.1` ou `localhost`. | `security.py` |
| Un autre appareil du Wi-Fi | Écouter uniquement `127.0.0.1`, jamais `0.0.0.0`. | `fala serve` |
| Un nom de fichier piégé (du HTML dans le nom) | Écrire avec `textContent`, jamais `innerHTML`. | `app.js` |

> [!TIP]
> **ASTUCE** : le jeton est nouveau à chaque lancement : s'il fuite un jour, il est mort au prochain `fala serve`.

---

# Partie 2 : Préparer le projet

*Un projet Python propre avec uv, ses dépendances et Git.*

**Objectifs :**

- Créer le paquet avec uv
- Installer les dépendances
- Faire le premier commit

## Étape 1 : Créer le projet avec uv

**EN BREF** : `uv init --package` crée un projet Python installable : la base pour que `fala` devienne une commande.

**POURQUOI** : un paquet est un projet qu'on peut installer, comme `rich` ou `fastapi`. Sans ça, pas de commande `fala`.

Le dossier `src/` évite un piège classique : Python n'importe plus par accident le code du dossier courant, donc tes tests utilisent bien la version installée. C'est la structure conseillée par le guide officiel de l'empaquetage Python.

**À TOI DE JOUER** : dans le dossier où tu ranges tes projets :

```bash
uv --version
uv init --package fala
cd fala
uv run fala
```

**TU DOIS VOIR** : un dossier avec `pyproject.toml` et `src/fala/__init__.py`. La dernière commande affiche `Hello from fala!` : ta première commande existe déjà.

**SI ÇA BLOQUE** : `uv: command not found` : installe uv (docs.astral.sh/uv), puis ouvre un nouveau terminal.

> [!WARNING]
> **ATTENTION** : le nom `fala` est déjà pris sur PyPI. On garde `fala` pour le dossier et la commande, mais le paquet publié s'appellera **`le-fala`** (étape 16).

## Étape 2 : Ajouter les dépendances

**EN BREF** : `uv add` installe une bibliothèque et la note dans `pyproject.toml`.

**POURQUOI** :

- `typer` : fabrique les commandes du terminal
- `rich` : tableaux et couleurs dans le terminal
- `fastapi` + `uvicorn` : l'API et le serveur qui l'héberge
- `sqlalchemy` : parler à la base de données en Python
- `platformdirs` : trouver le bon dossier de données selon le système
- `pyyaml`, `send2trash` : fiches « c'est quoi ça ? » et corbeille (plus tard)

Les outils `--dev` (`pytest`, `httpx`, `ruff`) servent aux développeurs : ils ne sont pas installés chez les utilisateurs.

**À TOI DE JOUER** : dans le dossier `fala` :

```bash
uv add typer rich fastapi uvicorn sqlalchemy platformdirs pyyaml send2trash
uv add --dev pytest httpx ruff
```

**TU DOIS VOIR** : dans `pyproject.toml`, la liste `dependencies`. Un fichier `uv.lock` apparaît : il fige les versions exactes, pour que tout le monde ait le même environnement.

## Étape 3 : Git et premier commit

**EN BREF** : Git garde l'historique du projet : un commit est une photo du projet à un instant donné.

**POURQUOI** : pour un projet open source, l'historique est public : chacun voit qui a changé quoi, et pourquoi. `uv init` a déjà créé le dépôt Git et un `.gitignore`.

**À TOI DE JOUER** : on protège les bases de données, puis on fait la première photo :

```bash
echo "*.db" >> .gitignore
git add .
git commit -m "Squelette du projet"
git log --oneline
```

**TU DOIS VOIR** : une ligne de log avec ton message.

> [!CAUTION]
> **DANGER** : ne publie jamais une base de données : elle contiendra la liste de tes fichiers. Ta base vit hors du projet (`~/.local/share/fala`), mais on protège quand même le dépôt.

---

# Partie 3 : Le terminal

*Les commandes `fala` et `waka`, et les scanners qui lisent ton PC.*

**Objectifs :**

- Créer la commande `fala`
- Comprendre le lanceur (entry point)
- Écrire ton premier scanner

## Étape 4 : Ta première commande

**EN BREF** : Typer transforme une fonction Python en commande de terminal.

**POURQUOI** : Typer lit les types de ta fonction et fabrique tout seul l'aide (`--help`) et la lecture des options. Il est écrit par l'auteur de FastAPI : même style, même logique. `rich` ajoute les couleurs.

**VUE GLOBALE** : `pyproject.toml` relie le nom de la commande (`fala`) à l'endroit du code (`fala.cli.main:app`). C'est ça, un *entry point*.

**À TOI DE JOUER** : crée le dossier `src/fala/cli/` avec un fichier vide `__init__.py`, puis ce fichier :

`src/fala/cli/main.py`

```python
"""Commandes du terminal : fala, fala scan, fala serve (et le raccourci waka)."""
import typer
from rich.console import Console

app = typer.Typer(help="Fala : comprends ton PC avant d'y toucher.")
console = Console()


@app.callback(invoke_without_command=True)
def accueil(ctx: typer.Context):
    """Affiche l'accueil quand on tape juste `fala`."""
    if ctx.invoked_subcommand is None:
        console.print("[bold]Fala[/bold] : comprends ton PC avant d'y toucher")
        console.print("Tape [cyan]fala --help[/cyan] pour voir les commandes.")
```

**À TOI DE JOUER** : dans `pyproject.toml`, change la ligne de `[project.scripts]`, puis essaie :

`pyproject.toml`

```toml
[project.scripts]
fala = "fala.cli.main:app"
```

```bash
uv run fala
uv run fala --help
```

**TU DOIS VOIR** : le message d'accueil, puis l'aide générée automatiquement.

**SI ÇA BLOQUE** : `ModuleNotFoundError: fala.cli` : il manque `__init__.py` dans `cli/`. `Failed to spawn: fala` : relance `uv sync`.

> [!TIP]
> **ASTUCE** : expérience : change le texte d'accueil et relance `uv run fala`. Le changement est immédiat, car uv installe ton projet en mode éditable.

## Étape 5 : Ton premier scanner

**EN BREF** : un scanner est une petite classe qui sait lire UNE source (apt, snap, fichiers…).

**POURQUOI** : tous les scanners suivent le même modèle (`Scanner`). Pour gérer macOS ou Windows, un contributeur ajoute un fichier, sans toucher au reste. `available()` permet au même programme de tourner sur n'importe quel système : un scanner absent est simplement ignoré.

**VUE GLOBALE** : le terminal appelle `core/scan_service.py`, qui appelle les scanners. Il n'a jamais besoin de savoir comment on lit apt.

**À TOI DE JOUER** : crée `scanners/` et `core/` (chacun avec un `__init__.py` vide), puis ces trois fichiers :

`src/fala/scanners/base.py`

```python
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ScannedItem:
    name: str
    path: str
    size: int | None
    date: datetime | None
    source: str      # "apt", "snap", "files"...
    category: str    # "application", "systeme", "perso"...


class Scanner:
    """Modèle commun : chaque source (apt, snap, fichiers...) en hérite."""

    name = "base"

    def available(self) -> bool:
        return True

    def scan(self) -> list[ScannedItem]:
        raise NotImplementedError
```

`src/fala/scanners/apt.py`

```python
import shutil
import subprocess

from .base import ScannedItem, Scanner


class AptScanner(Scanner):
    name = "apt"

    def available(self) -> bool:
        return shutil.which("dpkg-query") is not None

    def scan(self) -> list[ScannedItem]:
        fmt = "${Package}\\t${Version}\\t${Installed-Size}\\n"
        out = subprocess.run(
            ["dpkg-query", "-W", f"-f={fmt}"],
            capture_output=True, text=True, check=False,
        ).stdout
        items = []
        for line in out.splitlines():
            name, _version, size_kb = line.split("\t")
            items.append(
                ScannedItem(
                    name=name, path="", size=int(size_kb or 0) * 1024,
                    date=None, source="apt", category="application",
                )
            )
        return items
```

`src/fala/core/scan_service.py`

```python
from fala.scanners.apt import AptScanner
from fala.scanners.base import ScannedItem


def run_scan() -> list[ScannedItem]:
    """Lance tous les scanners disponibles sur cette machine."""
    items: list[ScannedItem] = []
    for scanner in (AptScanner(),):
        if scanner.available():
            items += scanner.scan()
    return items
```

**À TOI DE JOUER** : ajoute `from rich.table import Table` en haut de `cli/main.py`, et cette commande à la fin :

`src/fala/cli/main.py` (ajout)

```python
@app.command()
def scan():
    """Analyse complète (lecture seule)."""
    from fala.core.scan_service import run_scan

    with console.status("Analyse en cours..."):
        items = run_scan()
    items.sort(key=lambda i: i.size or 0, reverse=True)
    table = Table("Nom", "Source", "Taille (Ko)")
    for item in items[:15]:
        table.add_row(item.name, item.source, f"{(item.size or 0) // 1024:,}")
    console.print(table)
    console.print(f"{len(items)} éléments trouvés.")
```

```bash
uv run fala scan
```

**TU DOIS VOIR** : un tableau des 15 plus gros paquets, puis « N éléments trouvés » (le nombre dépend de ton PC).

> [!TIP]
> **ASTUCE** : ton script `audit_ubuntu.py` contient déjà la logique pour Snap, Flatpak, pip et les outils de dev. Porte-la scanner par scanner : une fonction, une classe, un fichier.

---

# Partie 4 : Le serveur (back-end)

*La base de données, l'API, la sécurité locale et les scans en tâche de fond.*

**Objectifs :**

- Créer la base avec SQLAlchemy
- Écrire l'API et la protéger par un jeton
- Lancer les scans sans bloquer la page

## Étape 6 : La base de données

**EN BREF** : SQLAlchemy décrit les tables comme des classes Python ; SQLite range tout dans un seul fichier.

**POURQUOI** : un scan prend du temps. On enregistre le résultat pour que la page s'affiche instantanément, et on garde un journal de ce qui est supprimé pour pouvoir annuler.

Un **ORM** (Object-Relational Mapper) traduit tes objets Python en lignes de tables : tu n'écris aucun SQL à la main.

- **Engine** : la connexion à la base
- **Session** : une conversation avec la base (on ouvre, on lit ou écrit, on ferme)
- **Base** : le parent de toutes les tables
- **Modèle** : une classe = une table

**VUE GLOBALE** : `platformdirs` trouve le bon dossier selon le système : `~/.local/share/fala` sous Linux, `Library/Application Support` sous macOS, `AppData` sous Windows. La variable `FALA_DATA_DIR` sert aux tests.

**À TOI DE JOUER** : crée le dossier `src/fala/server/` (avec un `__init__.py` vide), puis :

`src/fala/server/database.py`

```python
import os
from pathlib import Path

from platformdirs import user_data_dir
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATA_DIR = Path(os.environ.get("FALA_DATA_DIR") or user_data_dir("fala"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

engine = create_engine(f"sqlite:///{DATA_DIR / 'fala.db'}")
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    with SessionLocal() as db:
        yield db
```

`src/fala/server/models.py`

```python
from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base, engine


def create_tables() -> None:
    """Crée les tables si elles n'existent pas encore."""
    Base.metadata.create_all(engine)


class Scan(Base):
    __tablename__ = "scans"
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)
    system: Mapped[str]
    items: Mapped[list["Item"]] = relationship(back_populates="scan")


class Item(Base):
    __tablename__ = "items"
    id: Mapped[int] = mapped_column(primary_key=True)
    scan_id: Mapped[int] = mapped_column(ForeignKey("scans.id"))
    name: Mapped[str]
    path: Mapped[str]
    size: Mapped[int | None]
    source: Mapped[str]
    category: Mapped[str]
    risk: Mapped[str]  # "rouge", "orange" ou "vert"
    scan: Mapped[Scan] = relationship(back_populates="items")


class CleanupJournal(Base):
    __tablename__ = "cleanup_journal"
    id: Mapped[int] = mapped_column(primary_key=True)
    done_at: Mapped[datetime] = mapped_column(default=datetime.now)
    original_path: Mapped[str]
    trash_path: Mapped[str | None]
    restored: Mapped[bool] = mapped_column(default=False)
```

**TU DOIS VOIR** : rien encore : les tables se créent au démarrage du serveur (`create_tables()`, étape 7). Trois tables : `Scan` (un scan), `Item` (un élément trouvé) et `CleanupJournal` (pour annuler).

## Étape 7 : Le serveur minimal

**EN BREF** : FastAPI associe une adresse (`GET /api/items`) à une fonction ; `routes.py` regroupe les routes, `main.py` assemble le tout.

**POURQUOI** : une route = une méthode HTTP + un chemin, reliés à une fonction. `schemas.py` décrit le JSON renvoyé : seuls les champs listés sortent, donc rien ne fuit par erreur. `Depends(get_db)` donne une session à la fonction et la ferme à la fin.

`docs_url=None` et `openapi_url=None` coupent la documentation automatique : moins de choses visibles de l'extérieur.

**À TOI DE JOUER** : crée `src/fala/web/index.html` avec une seule ligne, puis les trois fichiers du serveur :

`src/fala/web/index.html`

```html
<h1>Fala fonctionne</h1>
```

`src/fala/server/schemas.py`

```python
from pydantic import BaseModel, ConfigDict


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    path: str
    size: int | None
    source: str
    category: str
    risk: str
```

`src/fala/server/routes.py` (version 1)

```python
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .models import Item
from .schemas import ItemOut

router = APIRouter()
DbSession = Annotated[Session, Depends(get_db)]


@router.get("/status")
def status():
    return {"app": "fala", "version": "0.1.0"}


@router.get("/items", response_model=list[ItemOut])
def lister(db: DbSession, category: str | None = None, q: str | None = None):
    requete = select(Item)
    if category:
        requete = requete.where(Item.category == category)
    if q:
        requete = requete.where(Item.name.ilike(f"%{q}%"))
    return db.scalars(requete.order_by(Item.size.desc()).limit(500)).all()
```

`src/fala/server/main.py` (version 1)

```python
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from . import models
from .routes import router

models.create_tables()

app = FastAPI(title="Fala", docs_url=None, redoc_url=None, openapi_url=None)
app.include_router(router, prefix="/api")

WEB = Path(__file__).parent.parent / "web"
app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
```

**À TOI DE JOUER** : lance le serveur, puis dans un second terminal :

```bash
uv run uvicorn fala.server.main:app --port 8765
curl http://127.0.0.1:8765/api/status
ls ~/.local/share/fala
```

**TU DOIS VOIR** : `{"app":"fala","version":"0.1.0"}` et un fichier `fala.db` dans le dossier de données.

**SI ÇA BLOQUE** : `Address already in use` : le port est pris, ajoute `--port 8800`. `Directory ... does not exist` : le dossier `web/` n'existe pas encore.

## Étape 8 : La sécurité locale

**EN BREF** : le serveur refuse tout appel qui n'a pas le jeton secret généré au lancement.

**POURQUOI** : voir la section 1.6. `secrets.token_urlsafe` fabrique un jeton imprévisible ; `compare_digest` compare sans laisser d'indices. On vérifie trois choses, dans cet ordre : `Host`, `Origin`, jeton.

`dependencies=[Depends(verify_token)]` applique le contrôle à toutes les routes `/api`, sans le répéter dans chaque fonction. La page web elle-même reste publique : elle ne contient aucune donnée.

**À TOI DE JOUER** : crée `security.py`, puis remplace `main.py` (les nouveautés : l'import `verify_token` et `dependencies=[...]`) :

`src/fala/server/security.py`

```python
import secrets
from typing import Annotated
from urllib.parse import urlparse

from fastapi import Header, HTTPException, Request

TOKEN = secrets.token_urlsafe(24)  # nouveau à chaque lancement
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}


def verify_token(
    request: Request,
    x_fala_token: Annotated[str | None, Header()] = None,
):
    host = request.headers.get("host", "").split(":")[0]
    if host not in ALLOWED_HOSTS:
        raise HTTPException(403, "Hôte refusé")
    origin = request.headers.get("origin")
    if origin and urlparse(origin).hostname not in ALLOWED_HOSTS:
        raise HTTPException(403, "Origine refusée")
    valid = x_fala_token and secrets.compare_digest(
        x_fala_token.encode(), TOKEN.encode()
    )
    if not valid:
        raise HTTPException(401, "Jeton invalide")
```

`src/fala/server/main.py` (version finale)

```python
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles

from . import models
from .routes import router
from .security import verify_token  # nouveau

models.create_tables()

app = FastAPI(title="Fala", docs_url=None, redoc_url=None, openapi_url=None)
app.include_router(router, prefix="/api", dependencies=[Depends(verify_token)])

WEB = Path(__file__).parent.parent / "web"
app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
```

**À TOI DE JOUER** : relance le serveur et refais l'appel sans jeton :

```bash
curl -i http://127.0.0.1:8765/api/status
```

**TU DOIS VOIR** : `HTTP/1.1 401 Unauthorized` : le garde fonctionne. Tu ne peux pas encore entrer : le jeton s'obtient avec `fala serve` (étape 9).

## Étape 9 : La commande `fala serve`

**EN BREF** : `fala serve` crée le jeton, lance Uvicorn sur 127.0.0.1, affiche l'URL et ouvre le navigateur.

**POURQUOI** : FastAPI est le framework (les règles de l'API), Uvicorn est le moteur qui écoute le réseau. `host="127.0.0.1"` est LA ligne qui garde l'outil local : avec `0.0.0.0`, tout le Wi-Fi pourrait entrer.

`waka` est une seconde commande qui appelle la même fonction. `soft_wrap=True` empêche Rich de couper l'URL en deux.

**À TOI DE JOUER** : voici `cli/main.py` complet à ce stade :

`src/fala/cli/main.py` (version finale)

```python
"""Commandes du terminal : fala, fala scan, fala serve (et le raccourci waka)."""
import threading
import webbrowser

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(help="Fala : comprends ton PC avant d'y toucher.")
console = Console()


@app.callback(invoke_without_command=True)
def accueil(ctx: typer.Context):
    """Affiche l'accueil quand on tape juste `fala`."""
    if ctx.invoked_subcommand is None:
        console.print("[bold]Fala[/bold] : comprends ton PC avant d'y toucher")
        console.print("Tape [cyan]fala --help[/cyan] pour voir les commandes.")


@app.command()
def scan():
    """Analyse complète (lecture seule)."""
    from fala.core.scan_service import run_scan

    with console.status("Analyse en cours..."):
        items = run_scan()
    items.sort(key=lambda i: i.size or 0, reverse=True)
    table = Table("Nom", "Source", "Taille (Ko)")
    for item in items[:15]:
        table.add_row(item.name, item.source, f"{(item.size or 0) // 1024:,}")
    console.print(table)
    console.print(f"{len(items)} éléments trouvés.")


@app.command()
def serve(
    port: int = typer.Option(8765, help="Port local"),
    ouvrir: bool = typer.Option(True, help="Ouvrir le navigateur"),
):
    """Lance le serveur local et affiche l'URL."""
    import uvicorn

    from fala.server.security import TOKEN

    url = f"http://127.0.0.1:{port}/?token={TOKEN}"
    console.print(f"Interface : [link={url}]{url}[/link]", soft_wrap=True)
    console.print("Ctrl+C pour arrêter.")
    if ouvrir:
        threading.Timer(1.0, webbrowser.open, args=[url]).start()
    uvicorn.run(
        "fala.server.main:app", host="127.0.0.1", port=port, log_level="warning"
    )


def waka():
    """Raccourci : équivaut à `fala serve`."""
    typer.run(serve)
```

**À TOI DE JOUER** : dans `pyproject.toml`, déclare le raccourci, puis lance :

`pyproject.toml`

```toml
[project.scripts]
fala = "fala.cli.main:app"
waka = "fala.cli.main:waka"
```

```bash
uv run fala serve
uv run waka
```

**TU DOIS VOIR** : une URL du type `http://127.0.0.1:8765/?token=…` et le navigateur qui s'ouvre sur « Fala fonctionne ».

**SI ÇA BLOQUE** : le navigateur ne s'ouvre pas : copie l'URL à la main. `--no-ouvrir` désactive l'ouverture, `--port 8800` change le port.

## Étape 10 : Les scans en tâche de fond

**EN BREF** : le scan est long : on le lance dans un thread, et la page demande régulièrement « c'est fini ? ».

**POURQUOI** : une requête qui dure deux minutes bloque la page. Le schéma classique : `POST /api/scans` démarre le travail et renvoie un identifiant ; `GET /api/scans/{id}` donne l'état. C'est du **polling** : simple d'abord, on passera aux événements en direct (SSE) plus tard.

`JOBS` vit en mémoire : perdu au redémarrage, mais ce n'est pas grave, les résultats sont dans la base.

`save_scan` remplace l'ancien scan par le nouveau : on ne garde que le dernier, donc la liste n'a jamais de doublons. L'historique des scans arrive en v0.3.

**À TOI DE JOUER** : crée `jobs.py`, puis remplace `routes.py` par la version complète :

`src/fala/server/jobs.py`

```python
import platform
import threading
import uuid

from sqlalchemy import delete

from fala.core.scan_service import run_scan
from fala.scanners.base import ScannedItem

from .database import SessionLocal
from .models import Item, Scan, create_tables

JOBS: dict[str, dict] = {}


def save_scan(found: list[ScannedItem]) -> None:
    """Remplace l'ancien scan par le nouveau : on ne garde que le dernier."""
    create_tables()
    with SessionLocal() as db:
        db.execute(delete(Item))
        db.execute(delete(Scan))
        scan = Scan(system=platform.system().lower())
        scan.items = [
            Item(name=i.name, path=i.path, size=i.size, source=i.source,
                 category=i.category, risk="orange")
            for i in found
        ]
        db.add(scan)
        db.commit()


def start_scan() -> str:
    job_id = uuid.uuid4().hex[:8]
    JOBS[job_id] = {"status": "running"}
    threading.Thread(target=_work, args=(job_id,), daemon=True).start()
    return job_id


def _work(job_id: str) -> None:
    try:
        found = run_scan()
        save_scan(found)
        JOBS[job_id] = {"status": "done", "found": len(found)}
    except Exception as exc:  # noqa: BLE001
        JOBS[job_id] = {"status": "error", "message": str(exc)}
```

`src/fala/server/routes.py` (version finale)

```python
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import jobs
from .database import get_db
from .models import Item
from .schemas import ItemOut

router = APIRouter()
DbSession = Annotated[Session, Depends(get_db)]


@router.get("/status")
def status():
    return {"app": "fala", "version": "0.1.0"}


@router.post("/scans")
def lancer_scan():
    return {"job_id": jobs.start_scan()}


@router.get("/scans/{job_id}")
def etat_scan(job_id: str):
    if job_id not in jobs.JOBS:
        raise HTTPException(404, "Scan inconnu")
    return jobs.JOBS[job_id]


@router.get("/items", response_model=list[ItemOut])
def lister(db: DbSession, category: str | None = None, q: str | None = None):
    requete = select(Item)
    if category:
        requete = requete.where(Item.category == category)
    if q:
        requete = requete.where(Item.name.ilike(f"%{q}%"))
    return db.scalars(requete.order_by(Item.size.desc()).limit(500)).all()
```

```bash
uv run python - <<'EOF'
import time
from fala.server import jobs
j = jobs.start_scan(); time.sleep(3); print(jobs.JOBS[j])
EOF
```

**TU DOIS VOIR** : `{'status': 'done', 'found': 866}` (le nombre dépend de ton PC).

---

# Partie 5 : Le navigateur

*Une page simple qui parle à ton serveur avec le jeton.*

**Objectifs :**

- Lire le jeton dans l'URL
- Appeler l'API avec `fetch`
- Afficher la liste en toute sécurité

## Étape 11 : La page web

**EN BREF** : une page HTML + JavaScript lit le jeton dans l'URL, appelle l'API avec `fetch` et affiche la liste.

**POURQUOI** : pas de framework : moins de dépendances, et n'importe quel contributeur lit le code. Trois détails comptent :

- `sessionStorage` garde le jeton le temps de l'onglet
- `history.replaceState` le retire de la barre d'adresse : il ne reste pas dans l'historique
- `textContent` écrit du texte pur : un nom de fichier piégé ne peut pas exécuter de code

**À TOI DE JOUER** : remplace `index.html`, crée `app.js` dans le même dossier `web/`, puis lance `uv run fala serve` :

`src/fala/web/index.html`

```html
<!doctype html>
<html lang="fr">
<head><meta charset="utf-8"><title>Fala</title></head>
<body>
  <h1>Fala</h1>
  <button id="scan">Lancer un scan</button>
  <input id="q" placeholder="Rechercher...">
  <p id="etat"></p>
  <ul id="liste"></ul>
  <script src="app.js"></script>
</body>
</html>
```

`src/fala/web/app.js`

```javascript
const params = new URLSearchParams(location.search);
if (params.get("token")) {
  sessionStorage.setItem("fala-token", params.get("token"));
  history.replaceState({}, "", "/"); // retire le jeton de la barre d'adresse
}
const token = sessionStorage.getItem("fala-token");

async function api(chemin, options = {}) {
  const r = await fetch("/api" + chemin, {
    ...options,
    headers: { "X-Fala-Token": token, ...(options.headers || {}) },
  });
  if (!r.ok) throw new Error("Erreur " + r.status);
  return r.json();
}

const etat = document.getElementById("etat");
const liste = document.getElementById("liste");

async function afficher() {
  const q = encodeURIComponent(document.getElementById("q").value);
  const items = await api("/items?q=" + q);
  liste.innerHTML = "";
  for (const it of items.slice(0, 50)) {
    const li = document.createElement("li");
    const ko = Math.round((it.size || 0) / 1024);
    li.textContent = `${it.name} (${it.source}) : ${ko} Ko`;
    liste.appendChild(li);
  }
}

document.getElementById("scan").addEventListener("click", async () => {
  etat.textContent = "Scan en cours...";
  const { job_id } = await api("/scans", { method: "POST" });
  const timer = setInterval(async () => {
    const s = await api("/scans/" + job_id);
    if (s.status !== "running") {
      clearInterval(timer);
      etat.textContent = s.status === "done"
        ? `Terminé : ${s.found} éléments`
        : "Erreur : " + s.message;
      afficher();
    }
  }, 1000);
});

document.getElementById("q").addEventListener("input", afficher);
afficher();
```

**À TOI DE JOUER** : dans la page : clique sur *Lancer un scan*, puis tape dans la recherche.

**TU DOIS VOIR** : « Terminé : N éléments » puis la liste. Dans F12, onglet Réseau, chaque appel `/api/...` porte l'en-tête `X-Fala-Token`.

**SI ÇA BLOQUE** : page vide avec une erreur 401 dans la console : tu as ouvert `http://127.0.0.1:8765` sans le jeton. Relance `fala serve` et ouvre l'URL complète.

---

# Partie 6 : Tester et attaquer

*Des tests automatiques et six expériences pour casser ton propre serveur.*

**Objectifs :**

- Écrire des tests qui gardent la sécurité
- Utiliser ruff pour garder un code propre
- Essayer d'entrer sans permission

## Étape 12 : Les tests automatiques

**EN BREF** : des tests vérifient seuls que le garde dit 401 ou 403 aux bons moments.

**POURQUOI** : quand des inconnus contribueront, les tests t'avertissent si quelqu'un casse la sécurité sans le vouloir. `conftest.py` dirige la base vers un dossier temporaire : tes vraies données ne sont jamais touchées. `ruff` vérifie le style du code.

**À TOI DE JOUER** : crée le dossier `tests/` à la racine du projet :

`tests/conftest.py`

```python
import os
import tempfile

# Une base temporaire pour les tests : on ne touche jamais à ta vraie base.
os.environ["FALA_DATA_DIR"] = tempfile.mkdtemp()
```

`tests/test_api.py`

```python
from fastapi.testclient import TestClient

from fala.server.main import app
from fala.server.security import TOKEN

client = TestClient(app, base_url="http://127.0.0.1")


def test_sans_jeton_refuse():
    assert client.get("/api/status").status_code == 401


def test_mauvais_jeton_refuse():
    r = client.get("/api/status", headers={"X-Fala-Token": "faux"})
    assert r.status_code == 401


def test_avec_jeton_ok():
    r = client.get("/api/status", headers={"X-Fala-Token": TOKEN})
    assert r.status_code == 200 and r.json()["app"] == "fala"


def test_hote_etranger_refuse():
    r = TestClient(app, base_url="http://evil.example").get(
        "/api/status", headers={"X-Fala-Token": TOKEN}
    )
    assert r.status_code == 403
```

```bash
uv run pytest -q
uv run ruff check .
```

**TU DOIS VOIR** : `4 passed` et `All checks passed!`

> [!TIP]
> **ASTUCE** : chaque fois que tu corriges un bug, écris d'abord un test qui échoue à cause de lui. C'est la meilleure assurance contre son retour.

## Étape 13 : Attaque ton propre serveur

**EN BREF** : teste les protections à la main avec `curl` : tu dois être refusé six fois sur six.

**POURQUOI** : on ne croit une sécurité que si on a essayé de la casser. Lance `fala serve`, copie le jeton depuis l'URL affichée, et remplace `LE_VRAI` par ce jeton. Dans le tableau, `ADRESSE` = `http://127.0.0.1:8765/api/status`.

| # | Essai | Résultat | Ce que ça prouve |
|---|---|---|---|
| 1 | `curl -i ADRESSE` | 401 | Pas de jeton, pas d'entrée |
| 2 | `curl -i -H "X-Fala-Token: faux" ADRESSE` | 401 | Un faux jeton ne passe pas |
| 3 | `curl -i -H "Host: evil.example" -H "X-Fala-Token: LE_VRAI" ADRESSE` | 403 | Protection contre le DNS rebinding |
| 4 | `curl -i -H "Origin: http://evil.example" -H "X-Fala-Token: LE_VRAI" ADRESSE` | 403 | Une origine étrangère est refusée |
| 5 | `curl -i http://127.0.0.1:8765/openapi.json` | 404 | Pas de documentation publique |
| 6 | Depuis un téléphone du même Wi-Fi : `http://IP-DU-PC:8765` | Connexion refusée | Le serveur écoute en local seulement |

> [!NOTE]
> **À RETENIR** : les essais 1 à 5 ont été joués pour de vrai sur le code de ce guide. Le 6 dépend de ton réseau : c'est le plus instructif à faire toi-même.

---

# Partie 7 : Publier

*GitHub, tests sur trois systèmes et PyPI : tout le monde pourra faire `uvx le-fala`.*

**Objectifs :**

- Mettre le code en ligne avec une licence
- Tester sur Linux, macOS et Windows
- Publier le paquet sur PyPI

## Étape 14 : Le dépôt GitHub et la licence

**EN BREF** : un dépôt public GitHub plus une licence : le projet devient officiellement open source.

**POURQUOI** : sans licence, personne n'a légalement le droit de réutiliser ton code, même public. **MIT** : très permissive (tout le monde peut utiliser et modifier, en gardant ton nom). **GPL-3** : les versions modifiées doivent rester ouvertes elles aussi. Pour attirer des contributeurs, MIT est le choix le plus simple.

**À TOI DE JOUER** : sur github.com : *New repository*, nom `fala`, Public, sans README ni licence. Puis, dans ton dossier :

```bash
git branch -M main
git remote add origin git@github.com:TON-COMPTE/fala.git
git push -u origin main
```

**À TOI DE JOUER** : ajoute ensuite les fichiers qui rassurent les contributeurs :

- `LICENSE` : sur GitHub, *Add file*, *Create new file*, tape `LICENSE`, puis « Choose a license template » et MIT
- `CONTRIBUTING.md` : comment installer (`uv sync`), tester (`uv run pytest`) et proposer un changement
- Des issues étiquetées `good first issue` : ajouter une fiche, écrire un scanner macOS…

**SI ÇA BLOQUE** : `Permission denied (publickey)` : GitHub ne connaît pas ta clé SSH. Utilise l'adresse HTTPS (`https://github.com/TON-COMPTE/fala.git`).

## Étape 15 : Les tests sur trois systèmes

**EN BREF** : à chaque push, GitHub lance tes tests sur Linux, macOS et Windows, gratuitement.

**POURQUOI** : tu n'as ni Mac ni Windows sous la main ? Pas grave : GitHub les prête pour les dépôts publics. La matrice relance les mêmes commandes sur trois systèmes, et le badge « passing » rassure les visiteurs.

**À TOI DE JOUER** : crée ce fichier, puis commit et push :

`.github/workflows/ci.yml`

```yaml
name: CI
on: [push, pull_request]
jobs:
  test:
    strategy:
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v6
      - run: uv sync
      - run: uv run ruff check .
      - run: uv run pytest -q
```

**TU DOIS VOIR** : dans l'onglet *Actions* de ton dépôt : trois pastilles qui passent au vert.

**SI ÇA BLOQUE** : rouge sur Windows seulement : souvent un chemin écrit avec `/` ou une commande Linux. Utilise `pathlib` et `platformdirs`.

> [!WARNING]
> **ATTENTION** : les numéros de version des actions (`@v4`, `@v6`) évoluent. Regarde le dernier numéro sur la page GitHub de chaque action avant de copier.

## Étape 16 : Publier sur PyPI

**EN BREF** : `uv build` fabrique les fichiers à distribuer, `uv publish` les envoie sur PyPI : ensuite, n'importe qui lance `uvx le-fala`.

**POURQUOI** : PyPI est l'annuaire public des paquets Python : c'est là que `pip` et `uv` vont chercher. Le nom `fala` est pris, donc le paquet s'appelle `le-fala`. `module-name` dit à uv que le dossier de code reste `fala`, et trois commandes sont déclarées pour que `fala`, `waka` et `le-fala` marchent toutes.

**À TOI DE JOUER** : dans `pyproject.toml`, le haut du fichier devient :

`pyproject.toml`

```toml
[project]
name = "le-fala"
version = "0.1.0"
description = "Comprends ton PC avant d'y toucher."
readme = "README.md"
license = "MIT"
requires-python = ">=3.12"
dependencies = [
    "fastapi", "platformdirs", "psutil", "pyyaml", "rich",
    "send2trash", "sqlalchemy", "typer", "uvicorn",
]

[project.scripts]
fala = "fala.cli.main:app"
waka = "fala.cli.main:waka"
le-fala = "fala.cli.main:app"

[build-system]
requires = ["uv_build>=0.11.7,<0.12.0"]
build-backend = "uv_build"

[tool.uv.build-backend]
module-name = "fala"
```

**À TOI DE JOUER** : crée un compte sur pypi.org (et testpypi.org pour t'entraîner), puis un jeton : *Account settings*, *API tokens*. Donne-le à uv avec `UV_PUBLISH_TOKEN` ou `--token`.

```bash
uv build
uv publish --publish-url https://test.pypi.org/legacy/   # essai
uv publish                                               # pour de vrai
```

**TU DOIS VOIR** : une page `pypi.org/project/le-fala`. Puis, sur n'importe quel PC :

```bash
uv tool install le-fala
fala
uvx le-fala
```

> [!WARNING]
> **ATTENTION** : une version publiée ne peut plus être modifiée ni réutilisée. Si tu te trompes, tu publies `0.1.1`. Entraîne-toi d'abord sur TestPyPI.
>
> Le nom `le-fala` était libre le 24 octobre 2026 : vérifie qu'il l'est toujours le jour J. Le paquet construit a été installé dans un environnement vierge : les trois commandes marchent.

---

# Partie 8 : Le README

*La vitrine de ton projet : structure, Markdown, images et un modèle prêt à copier.*

**Objectifs :**

- Connaître les 8 blocs d'un bon README
- Écrire tableaux, schémas et alertes en Markdown
- Ajouter captures et GIF

## Étape 17 : L'anatomie d'un bon README

**EN BREF** : un visiteur décide en 10 secondes d'essayer ou de partir : le README doit répondre à « c'est quoi, ça sert à quoi, comment l'installer ? » avant qu'il fasse défiler.

**POURQUOI** :

- Le haut de la page (titre, phrase, badges, image) décide de tout : mets-y le meilleur
- L'installation tient en une seule commande
- Les détails vont plus bas, ou dans des blocs repliables

| # | Bloc | Rôle |
|---|---|---|
| 1 | **Titre + slogan** | Une phrase qui dit ce que fait l'outil. |
| 2 | **Badges** | Version, tests, licence : la confiance d'un coup d'œil. |
| 3 | **Capture ou GIF** | Montre l'outil en action, avant tout texte. |
| 4 | **Pourquoi (3 puces)** | Ce qui te distingue des autres outils. |
| 5 | **Installation** | Une seule commande à copier. |
| 6 | **Commandes (tableau)** | Commande et rôle, en lignes courtes. |
| 7 | **Schéma Mermaid** | Comment ça marche, dessiné par GitHub. |
| 8 | **Contribuer + licence** | Comment aider, et ce qu'on a le droit de faire. |

## Étape 18 : La syntaxe Markdown utile

**EN BREF** : un README est un fichier Markdown : du texte avec quelques symboles que GitHub transforme en mise en page.

**POURQUOI** : Markdown est né pour écrire des pages web sans balises. GitHub y ajoute des extras (tableaux, alertes, schémas Mermaid). Voici tout ce dont tu as besoin :

| Je veux… | J'écris | Résultat |
|---|---|---|
| Un titre | `## Mon titre` | Un titre de section |
| Gras et italique | `**gras**` et `*italique*` | **gras** et *italique* |
| Du code dans une phrase | `` `fala scan` `` | Un petit bloc de code |
| Un bloc de code | ```` ```bash ```` puis `uv tool install le-fala` puis ```` ``` ```` | Un bloc coloré, copiable |
| Un tableau | `\| Commande \| Rôle \|` puis `\|---\|---\|` puis `\| fala \| Résumé \|` | Un tableau propre |
| Une image | `![texte alternatif](docs/demo.gif)` | L'image s'affiche |
| Un lien | `[texte](https://exemple.com)` | Un lien cliquable |
| Des cases à cocher | `- [x] fait` et `- [ ] à faire` | Une feuille de route |
| Un encadré | `> [!WARNING]` puis `> Texte de l'alerte` | Un encadré coloré (NOTE, TIP, WARNING…) |
| Un bloc repliable | `<details><summary>Titre</summary>` … `</details>` | S'ouvre au clic |
| Un schéma | ```` ```mermaid ```` puis `flowchart LR` puis `A --> B` puis ```` ``` ```` | Dessiné par GitHub |
| Un emoji | `:rocket:` | 🚀 Une fusée |
| Un badge | `![PyPI](https://img.shields.io/pypi/v/le-fala)` | Une pastille de version |

## Étape 19 : Images, GIF et schémas

**EN BREF** : une capture ou un GIF vaut mille mots : range-les dans `docs/` et relie-les avec `![texte](docs/demo.gif)`.

**POURQUOI** :

- **Capture** : touche *Impr écran* sous Ubuntu ; recadre pour ne montrer que l'outil
- **GIF** : enregistre l'écran avec `Ctrl+Maj+Alt+R` (Ubuntu), puis convertis la vidéo
- **Schéma** : Mermaid transforme du texte en dessin, sans fichier image à maintenir (éditeur en ligne : mermaid.live)
- **Données fictives** : ne montre jamais tes vrais noms de fichiers
- **Poids** : un GIF de 10 secondes, sous 5 Mo, sinon la page charge lentement

**À TOI DE JOUER** : convertir la vidéo d'écran en GIF :

```bash
sudo apt install ffmpeg
ffmpeg -i demo.webm -vf "fps=12,scale=900:-1:flags=lanczos" docs/demo.gif
```

**VUE GLOBALE** : pour un GIF du terminal, l'outil **VHS** (de Charm) rejoue un petit script et fabrique le GIF tout seul : le résultat est propre et reproductible.

> [!TIP]
> **ASTUCE** : mets toujours un texte alternatif entre les crochets : il aide les lecteurs d'écran et s'affiche si l'image ne charge pas.

### Le modèle de README à copier

Remplace `TON-COMPTE` par ton nom GitHub. Le même texte est dans le fichier `README_modele.md`, plus facile à copier.

`README.md`

`````markdown
<div align="center">
<img src="docs/logo.png" alt="Logo de Fala" width="110">

# Fala

**Comprends ton PC avant d'y toucher.**

Un outil open source pour les développeurs Linux : il montre ce qui remplit ton
disque, ce qui fait chauffer ton PC, et ce qui peut partir.

[![PyPI][pypi-badge]][pypi]
[![Tests][ci-badge]][ci]
![Python][py-badge] ![MIT][mit-badge]

</div>

![Aperçu de Fala](docs/demo.gif)

## Pourquoi Fala ?

- :mag: **Il explique** : un clic dit ce que c'est et si on peut le supprimer.
- :shield: **Il protège** : aujourd'hui, il ne supprime aucun fichier. Le nettoyage
  arrivera en v0.4 : aperçu d'abord, ton accord ensuite, et la corbeille pour tes
  fichiers personnels.
- :computer: **Il reste chez toi** : tout tourne en local, aucune donnée ne sort.

## Installation

```bash
uv tool install le-fala
```

## Utilisation

| Commande | Ce qu'elle fait |
|---|---|
| `fala scan` | Analyse l'ordinateur (lecture seule) |
| `fala search <texte>` | Cherche un élément dans le dernier scan |
| `fala find --large 100` | Liste les éléments de plus de 100 Mo |
| `fala top` | Montre les processus qui chauffent le processeur |
| `fala cool` | Propose de calmer ces processus, avec ton accord |
| `fala serve` ou `waka` | Ouvre l'interface web locale |

> [!WARNING]
> Fala est jeune : lis toujours ce qu'il propose avant de confirmer.

## Comment ça marche

```mermaid
flowchart LR
    T[Terminal] --> C[Coeur]
    W[Navigateur] -->|HTTP + JSON| S[Serveur FastAPI]
    S --> C
    C --> D[(SQLite)]
```

## Feuille de route

- [x] Scan Linux (lecture seule)
- [x] Interface web locale sécurisée
- [ ] **v0.1, publier** : scan en moins de 30 secondes, caches, doublons par contenu,
  premières fiches « c'est quoi ça ? »
- [ ] **v0.2, comprendre** : fiches complètes, projets de code, Docker complet,
  modèles d'IA, carte de l'espace, sortie JSON
- [ ] **v0.3, suivre** : historique, fichiers anciens, mémoire, batterie, démarrage
- [ ] **v0.4, nettoyer** : aperçu, corbeille, annulation, journal
- [ ] Plus tard : paquet `.deb`, macOS et Windows

## Contribuer

Les idées, bugs et améliorations sont les bienvenus.
Lis [CONTRIBUTING.md](CONTRIBUTING.md) pour commencer.
Un bon premier pas : ajouter une fiche dans `knowledge/`.

## Licence

MIT : fais-en bon usage.

[pypi]: https://pypi.org/project/le-fala/
[pypi-badge]: https://img.shields.io/pypi/v/le-fala
[ci]: https://github.com/TON-COMPTE/fala/actions
[ci-badge]: https://github.com/TON-COMPTE/fala/actions/workflows/ci.yml/badge.svg
[py-badge]: https://img.shields.io/badge/python-3.12%2B-blue
[mit-badge]: https://img.shields.io/badge/licence-MIT-green
`````

### Mon README est-il prêt ?

- [ ] Une phrase d'accroche claire en haut
- [ ] Une capture ou un GIF visible sans défiler
- [ ] Installation en une seule commande
- [ ] Un tableau des commandes
- [ ] Un schéma Mermaid de l'architecture
- [ ] Les badges de version, tests et licence
- [ ] Une section Contribuer et une licence
- [ ] Aucune donnée personnelle dans les images

---

# Partie 9 : Les commandes de Fala

*Des commandes classiques en anglais, et une commande pour calmer un PC qui chauffe.*

**Objectifs :**

- Nommer les commandes comme les développeurs s'y attendent
- Chercher et filtrer les résultats d'un scan
- Calmer les processus qui font chauffer le PC

## Étape 20 : Des commandes comme les développeurs les connaissent

**EN BREF** : des verbes courts en anglais (`search`, `find`, `info`, `clean`, `undo`) : on les devine sans lire l'aide.

**POURQUOI** : les outils de tous les jours (`git`, `docker`, `apt`) suivent le même schéma : *outil verbe options*. Quand ta commande ressemble aux autres, on la retient du premier coup. Les options longues commencent par `--` (`--help`, `--dry-run`) et se lisent pareil partout. Le nom de l'outil et du dépôt reste Fala.

| Commande | Ce qu'elle fait | Quand |
|---|---|---|
| `fala status` (ou `fala`) | Résumé : espace, doublons, température | À venir |
| `fala scan` | Analyse complète, enregistrée dans la base | Étape 5, puis 21 |
| `fala search <texte>` | Cherche un élément par son nom | Étape 21 |
| `fala find` | Liste selon un critère : `--large`, `--category`, et `--old` en v0.3 | Étape 21 |
| `fala duplicates` | Fichiers au contenu identique, même si le nom change | Version 0.1 |
| `fala info <nom>` | C'est quoi, et niveau de risque | Version 0.2 |
| `fala clean` | Nettoyage guidé, `--dry-run` pour simuler : corbeille pour tes fichiers, effacement direct des caches au risque vert | Version 0.4 |
| `fala undo` | Restaure ce que le dernier nettoyage a mis à la corbeille | Version 0.4 |
| `fala top` | Les processus qui consomment le plus de processeur | Étape 22 |
| `fala cool` | Calmer ces processus, avec ton accord | Étape 22 |
| `fala serve` ou `waka` | Lance le serveur local | Étape 9 |

> [!NOTE]
> **À RETENIR** : `search` quand tu connais un mot, `find` quand tu filtres par critère : deux verbes, deux usages, aucune confusion.

## Étape 21 : `search` et `find`

**EN BREF** : on enregistre le dernier scan dans la base ; `search` et `find` l'interrogent au lieu de tout rescanner.

**POURQUOI** : un scan est long, une question à la base est instantanée. C'est le rôle de `save_scan` (étape 10) : la commande `scan` l'appelle maintenant aussi. Les commandes `search` et `find` n'écrivent rien : elles lisent seulement.

Chaque option de `find` est un filtre qui s'ajoute à la requête SQLAlchemy : `--large 100` garde ce qui pèse plus de 100 Mo, `--category` garde une catégorie.

**À TOI DE JOUER** : dans `cli/main.py`, remplace la commande `scan` par ceci, puis ajoute `search` et `find` à la fin du fichier :

`src/fala/cli/main.py` (remplace `scan`)

```python
def show_items(items):
    table = Table("Nom", "Source", "Catégorie", "Taille (Ko)")
    for i in items:
        table.add_row(i.name, i.source, i.category, f"{(i.size or 0) // 1024:,}")
    console.print(table)


@app.command()
def scan():
    """Analyse complète (lecture seule), enregistrée pour search et find."""
    from fala.core.scan_service import run_scan
    from fala.server.jobs import save_scan

    with console.status("Analyse en cours..."):
        items = run_scan()
    save_scan(items)
    show_items(sorted(items, key=lambda i: i.size or 0, reverse=True)[:15])
    console.print(f"{len(items)} éléments trouvés.")
```

`src/fala/cli/main.py` (ajout à la fin)

```python
@app.command()
def search(text: str, limit: int = typer.Option(20, help="Nombre de résultats")):
    """Cherche un élément par son nom dans le dernier scan."""
    from sqlalchemy import select

    from fala.server.database import SessionLocal
    from fala.server.models import Item, create_tables

    create_tables()
    query = select(Item).where(Item.name.ilike(f"%{text}%"))
    with SessionLocal() as db:
        rows = db.scalars(query.order_by(Item.size.desc()).limit(limit)).all()
        show_items(rows)
    console.print(f"{len(rows)} résultat(s).")
    if not rows:
        console.print("Rien trouvé. As-tu lancé [cyan]fala scan[/cyan] ?")


@app.command()
def find(
    large: int | None = typer.Option(None, help="Taille minimale, en Mo"),
    category: str | None = typer.Option(None, help="application, perso..."),
    limit: int = typer.Option(20, help="Nombre de résultats"),
):
    """Liste les éléments du dernier scan selon un critère."""
    from sqlalchemy import select

    from fala.server.database import SessionLocal
    from fala.server.models import Item, create_tables

    create_tables()
    query = select(Item)
    if large:
        query = query.where(Item.size >= large * 1024 * 1024)
    if category:
        query = query.where(Item.category == category)
    with SessionLocal() as db:
        rows = db.scalars(query.order_by(Item.size.desc()).limit(limit)).all()
        show_items(rows)
    console.print(f"{len(rows)} résultat(s).")
```

```bash
uv run fala scan
uv run fala search python
uv run fala find --large 50
uv run fala find --category application --limit 5
```

**TU DOIS VOIR** : des tableaux triés du plus gros au plus petit, et « N résultat(s) ». Avant le premier scan, `search` répond « Rien trouvé. As-tu lancé `fala scan` ? ».

## Étape 22 : `top` et `cool` : calmer un PC qui chauffe

**EN BREF** : `fala top` montre les gourmands ; `fala cool` te propose de les calmer un par un, avec ton accord.

**POURQUOI** : un processeur chauffe quand on lui demande du travail. On ne peut pas « l'arrêter », mais on peut réduire le travail demandé. Trois leviers, du plus doux au plus brutal :

- **baisser la priorité** : le processus continue, mais cède la place aux autres
- **mettre en pause** : il gèle, puis reprend plus tard
- **fermer** : le travail non enregistré est perdu, donc confirmation obligatoire

`psutil` donne ces informations de la même façon sur Linux, macOS et Windows.

**VUE GLOBALE** : garde-fous : on ne touche jamais aux processus des autres utilisateurs, ni à la liste `PROTECTED`, ni à la chaîne qui a lancé Fala (ton terminal). En cas de doute, `is_protected()` répond oui.

**À TOI DE JOUER** : ajoute la bibliothèque, crée le fichier du cœur, puis les deux commandes :

```bash
uv add psutil
```

`src/fala/core/cooling.py`

```python
"""Trouver les processus qui font chauffer le PC, et les calmer sans rien casser."""
import time
from dataclasses import dataclass

import psutil

# Processus du système et du bureau : on n'y touche jamais.
PROTECTED = {
    "systemd", "init", "Xorg", "Xwayland", "gnome-shell", "gdm", "sshd",
    "dbus-daemon", "NetworkManager", "pipewire", "wireplumber",
    "explorer.exe", "winlogon.exe", "launchd", "WindowServer", "Finder",
}


@dataclass
class Hog:
    pid: int
    name: str
    cpu: float  # en % d'un coeur (peut dépasser 100)
    proc: psutil.Process


def cpu_temperature() -> float | None:
    """Température du processeur en °C (Linux seulement), sinon None."""
    if not hasattr(psutil, "sensors_temperatures"):
        return None
    sensors = psutil.sensors_temperatures()
    for key in ("coretemp", "k10temp", "cpu_thermal", "acpitz"):
        if sensors.get(key):
            return max(t.current for t in sensors[key])
    return None


def _own_pids() -> set[int]:
    """Fala lui-même et la chaîne qui l'a lancé (ton terminal)."""
    me = psutil.Process()
    return {me.pid, *(p.pid for p in me.parents())}


def is_protected(proc: psutil.Process) -> bool:
    """Vrai si on ne doit pas toucher à ce processus."""
    try:
        return (
            proc.pid in (0, 1)
            or proc.pid in _own_pids()
            or proc.name() in PROTECTED
            or proc.username() != psutil.Process().username()
        )
    except psutil.Error:
        return True  # en cas de doute, on protège


def top_processes(count: int = 10, interval: float = 1.0) -> list[Hog]:
    """Les processus qui consomment le plus de processeur."""
    procs = list(psutil.process_iter())
    for p in procs:
        try:
            p.cpu_percent(None)  # démarre la mesure
        except psutil.Error:
            pass
    time.sleep(interval)
    hogs = []
    for p in procs:
        try:
            hogs.append(Hog(p.pid, p.name(), p.cpu_percent(None), p))
        except psutil.Error:
            continue
    return sorted(hogs, key=lambda h: h.cpu, reverse=True)[:count]


def lower_priority(proc: psutil.Process) -> None:
    """Le processus continue, mais cède la place aux autres."""
    if psutil.WINDOWS:
        proc.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    else:
        proc.nice(10)


def pause(proc: psutil.Process) -> None:
    """Gèle le processus. Reprise : proc.resume()."""
    proc.suspend()


def close(proc: psutil.Process) -> None:
    """Demande au processus de se fermer (travail non enregistré perdu)."""
    proc.terminate()
```

`src/fala/cli/main.py` (ajout à la fin)

```python
@app.command()
def top(count: int = typer.Option(10, help="Nombre de processus")):
    """Montre les processus qui consomment le plus de processeur."""
    from fala.core import cooling

    temp = cooling.cpu_temperature()
    label = f"{temp:.0f} °C" if temp else "indisponible ici"
    console.print(f"Température : {label}")
    table = Table("CPU %", "PID", "Processus")
    for h in cooling.top_processes(count):
        table.add_row(f"{h.cpu:.0f}", str(h.pid), h.name)
    console.print(table)


@app.command()
def cool(threshold: int = typer.Option(20, help="Seuil de processeur, en %")):
    """Propose de calmer les processus qui font chauffer le PC."""
    import psutil
    from rich.markup import escape

    from fala.core import cooling

    hogs = cooling.top_processes(10)
    culprits = [
        h for h in hogs
        if h.cpu >= threshold and not cooling.is_protected(h.proc)
    ]
    if not culprits:
        console.print("Aucun processus coupable. Si le PC chauffe quand même,")
        console.print("regarde le matériel : ventilateur, poussière, pâte thermique.")
        return
    for h in culprits:
        name = escape(h.name)
        console.print(f"[bold]{name}[/bold] (PID {h.pid})  {h.cpu:.0f} % CPU")
        question = "[b] baisser la priorité, [p] pause, [f] fermer, [i] ignorer"
        choice = typer.prompt(question, default="i")
        try:
            if choice == "b":
                cooling.lower_priority(h.proc)
            elif choice == "p":
                cooling.pause(h.proc)
            elif choice == "f":
                warning = "Le travail non enregistré sera perdu. Fermer ?"
                if typer.confirm(warning):
                    cooling.close(h.proc)
        except psutil.Error as exc:
            console.print(f"[red]Impossible : {exc}[/red]")
```

`tests/test_cooling.py`

```python
import os

import psutil

from fala.core.cooling import is_protected, top_processes


def test_son_propre_processus_est_protege():
    assert is_protected(psutil.Process(os.getpid()))


def test_top_processes_renvoie_au_plus_n_lignes():
    assert len(top_processes(3, interval=0.1)) <= 3
```

```bash
uv run fala top
uv run fala cool
uv run pytest -q
```

**TU DOIS VOIR** : `top` : la température (ou « indisponible ici ») et un tableau de processus. `cool` : soit « Aucun processus coupable… », soit une proposition d'action par processus.

> [!TIP]
> **ASTUCE** : expérience : dans un autre terminal, lance `python3 -c "while True: pass"`. Puis `fala cool`, réponds `b`, et vérifie avec la commande `top` du système que sa priorité (colonne NI) est passée à 10. Arrête l'expérience avec `Ctrl+C`.

> [!WARNING]
> **ATTENTION** : la température n'est lisible que sous Linux : `psutil` ne la donne pas sur macOS ni Windows, `fala top` affichera « indisponible ici ».
>
> Si le PC chauffe sans processus coupable, la cause est matérielle : ventilateur encrassé, pâte thermique sèche. Le logiciel ne répare pas ça, mais `fala cool` te le dit au lieu de te faire chercher au mauvais endroit.

---

# Partie 10 : Annexes

*Windows et macOS, glossaire et check-list finale.*

**Objectifs :**

- Savoir ce qui change selon le système
- Retrouver un mot du jargon
- Lancer le projet sans rien oublier

## Windows et macOS : ce qui change

**La règle** : une seule base de code. Chaque système a ses scanners (`scanners/macos/`, `scanners/windows/`), et `available()` dit si un scanner s'applique à la machine.

| Sujet | Linux | macOS | Windows |
|---|---|---|---|
| Dossier de données | `~/.local/share/fala` | `~/Library/Application Support/fala` | `AppData\Local\fala` |
| Applications installées | dpkg, snap, flatpak | `/Applications`, Homebrew | Registre Windows, winget |
| Corbeille | send2trash | send2trash | send2trash |
| Droits | Rarement admin | Parfois | Souvent admin pour le système |
| Tests CI | GitHub (étape 15) | CI GitHub | CI GitHub |

## Glossaire

| Terme | Définition |
|---|---|
| **API** | Ensemble de routes qu'un programme offre aux autres. |
| **Back-end** | La partie qui tourne côté serveur : API, base, logique. |
| **CI** | Tests lancés automatiquement à chaque push. |
| **CLI** | Interface en ligne de commande : un outil qu'on lance en tapant son nom. |
| **Client / serveur** | Celui qui demande / celui qui répond. |
| **CORS** | Règle des navigateurs qui limite les appels entre sites. |
| **Dépendance** | Bibliothèque dont ton code a besoin. |
| **Entry point** | Ligne de `pyproject.toml` qui relie un nom de commande à une fonction. |
| **Environnement virtuel** | Dossier isolé (`.venv`) avec les bibliothèques d'un projet. |
| **HTTP** | Le protocole des échanges entre navigateur et serveur. |
| **Jeton (token)** | Mot de passe secret généré à chaque lancement. |
| **JSON** | Format texte pour échanger des données. |
| **localhost** | Nom de l'adresse `127.0.0.1` : cet ordinateur. |
| **ORM** | Traduit des objets Python en lignes de tables. |
| **Paquet** | Projet Python installable. |
| **PATH** | Liste des dossiers où le terminal cherche les commandes. |
| **Polling** | Demander régulièrement « c'est fini ? ». |
| **Port** | Numéro de la porte d'un programme sur une machine. |
| **Priorité (nice)** | Plus le nombre est haut, plus le processus cède la place. |
| **Processus** | Un programme en cours d'exécution. |
| **PyPI** | L'annuaire public des paquets Python. |
| **Route** | Une méthode HTTP + un chemin, reliés à une fonction. |
| **Session** | Une conversation ouverte avec la base de données. |
| **Thread** | Un fil d'exécution qui travaille en parallèle. |

## Check-list de lancement

- [ ] Les tests passent au vert sur Linux, macOS et Windows
- [ ] Le README a son GIF, son tableau et son schéma
- [ ] `LICENSE` et `CONTRIBUTING.md` sont dans le dépôt
- [ ] Trois issues `good first issue` sont ouvertes
- [ ] Les topics GitHub sont ajoutés (`disk-usage`, `cleaner`, `duplicate-finder`)
- [ ] Le paquet est publié sur PyPI et `uvx le-fala` marche sur un PC vierge
- [ ] L'annonce est prête (Reddit, Hacker News, ta page Facebook)
- [ ] Tu t'engages à répondre aux premières issues sous 48 heures

> [!NOTE]
> **À RETENIR** : et après ? **v0.2, comprendre** : fiches complètes et `fala info`. **v0.3, suivre** : historique des scans et `fala find --old`. **v0.4, nettoyer** : `fala clean` (avec `--dry-run`) et `fala undo`, en deux temps : un plan, puis l'application. Le contenu exact de chaque version est dans `docs/SPEC.md`.
>
> **Règle d'or** : on ne branche jamais la suppression avant que tout le reste soit testé.
