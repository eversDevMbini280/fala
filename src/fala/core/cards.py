"""Hand-written cards: what an item is, and what happens without it.
Fiches écrites à la main : ce qu'est un élément, et ce qui arrive sans lui.

Fala only shows the commands; it never runs them.
Fala affiche seulement les commandes ; il ne les lance jamais.
"""

from dataclasses import dataclass
from pathlib import Path

from fala.scanners.base import ScannedItem

GREEN = "vert"  # comes back by itself or with one command
ORANGE = "orange"  # may still be useful, check first
RED = "rouge"  # never delete by hand
UNKNOWN = "inconnu"  # no card: Fala does not guess


@dataclass(frozen=True)
class CardText:
    """One card in one language.
    Une fiche dans une langue.
    """

    title: str
    what: str
    without: str
    check: str


@dataclass(frozen=True)
class Card:
    """A risk level, safe commands and the text in both languages.
    Un niveau de risque, des commandes propres et le texte dans les deux langues.
    """

    risk: str
    fr: CardText
    en: CardText
    commands: tuple[str, ...] = ()

    def text(self, lang: str) -> CardText:
        """Give the text in the chosen language.
        Donne le texte dans la langue choisie.
        """
        return self.fr if lang == "fr" else self.en


CARDS: dict[str, Card] = {
    "node-modules": Card(
        GREEN,
        CardText(
            "node_modules",
            "Les bibliothèques JavaScript d'un projet.",
            "Le projet ne démarre plus tant que tu ne lances pas npm install.",
            "Le projet contient bien un package.json.",
        ),
        CardText(
            "node_modules",
            "The JavaScript libraries of one project.",
            "The project no longer starts until you run npm install.",
            "The project does have a package.json.",
        ),
    ),
    "venv": Card(
        ORANGE,
        CardText(
            "Environnement Python",
            "L'environnement Python d'un projet, avec ses paquets.",
            "Il faut le recréer et réinstaller les paquets.",
            "Un requirements.txt ou un pyproject.toml existe. "
            "Sinon, la liste des paquets est perdue.",
        ),
        CardText(
            "Python environment",
            "The Python environment of one project, with its packages.",
            "You have to create it again and reinstall the packages.",
            "There is a requirements.txt or a pyproject.toml. "
            "Otherwise the list of packages is lost.",
        ),
    ),
    "cache": Card(
        GREEN,
        CardText(
            "Cache des applications",
            "Des fichiers gardés par tes applications pour aller plus vite.",
            "Elles les recréent, avec un premier démarrage plus lent.",
            "Ferme les applications. De gros modèles d'IA peuvent s'y trouver, "
            "longs à retélécharger.",
        ),
        CardText(
            "Application cache",
            "Files your applications keep to work faster.",
            "They create them again, and the first start is slower.",
            "Close the applications. Large AI models may be in there, "
            "slow to download again.",
        ),
    ),
    "npm-cache": Card(
        GREEN,
        CardText(
            "Cache de npm",
            "Les paquets déjà téléchargés par npm.",
            "npm les retélécharge au besoin.",
            "Tu as une bonne connexion pour la prochaine installation.",
        ),
        CardText(
            "npm cache",
            "Packages npm has already downloaded.",
            "npm downloads them again when needed.",
            "You have a good connection for the next install.",
        ),
        ("npm cache clean --force",),
    ),
    "download-cache": Card(
        GREEN,
        CardText(
            "Cache de téléchargement",
            "Des paquets ou des outils gardés pour ne pas les retélécharger.",
            "L'outil les retélécharge au besoin.",
            "Aucun projet n'est en cours de construction.",
        ),
        CardText(
            "Download cache",
            "Packages or tools kept to avoid downloading them again.",
            "The tool downloads them again when needed.",
            "No project is being built right now.",
        ),
    ),
    "trash": Card(
        ORANGE,
        CardText(
            "Corbeille",
            "Un fichier que tu as jeté, mais qui occupe encore le disque.",
            "Une fois la corbeille vidée, il est perdu pour de bon.",
            "Parcours la corbeille une dernière fois.",
        ),
        CardText(
            "Trash",
            "A file you threw away that still uses disk space.",
            "Once the trash is emptied, it is gone for good.",
            "Look through the trash one last time.",
        ),
    ),
    "docker-image": Card(
        ORANGE,
        CardText(
            "Image Docker",
            "Le modèle qui sert à créer des conteneurs.",
            "Il faut la retélécharger ou la reconstruire.",
            "Une image faite chez toi n'existe peut-être nulle part ailleurs.",
        ),
        CardText(
            "Docker image",
            "The template used to create containers.",
            "You have to download it or build it again.",
            "An image you built yourself may exist nowhere else.",
        ),
        ("docker image prune",),
    ),
    "docker-containers": Card(
        ORANGE,
        CardText(
            "Conteneurs Docker",
            "Ce que tes conteneurs ont écrit en plus de leur image.",
            "Les données écrites dans un conteneur, hors volume, sont perdues.",
            "Regarde la liste des conteneurs arrêtés avant de les retirer.",
        ),
        CardText(
            "Docker containers",
            "What your containers wrote on top of their image.",
            "Data written inside a container, outside a volume, is lost.",
            "Read the list of stopped containers before removing them.",
        ),
        ("docker ps --all --size", "docker container prune"),
    ),
    "docker-volumes": Card(
        RED,
        CardText(
            "Volumes Docker",
            "Les données durables de tes conteneurs, souvent des bases de données.",
            "Ces données sont perdues pour de bon.",
            "Fais une sauvegarde, puis retire un seul volume à la fois.",
        ),
        CardText(
            "Docker volumes",
            "The lasting data of your containers, often databases.",
            "This data is gone for good.",
            "Make a backup, then remove one volume at a time.",
        ),
        ("docker volume ls", "docker volume inspect NAME"),
    ),
    "docker-build-cache": Card(
        GREEN,
        CardText(
            "Cache de construction Docker",
            "Les étapes gardées pour reconstruire tes images plus vite.",
            "La prochaine construction est plus lente.",
            "Aucune image n'est en cours de construction.",
        ),
        CardText(
            "Docker build cache",
            "Steps kept to rebuild your images faster.",
            "The next build is slower.",
            "No image is being built right now.",
        ),
        ("docker builder prune",),
    ),
    "nvm": Card(
        ORANGE,
        CardText(
            "Versions de Node (nvm)",
            "Les versions de Node.js installées avec nvm, et leurs outils globaux.",
            "Les projets qui utilisent la version retirée ne démarrent plus.",
            "Retire une version à la fois, jamais celle que tu utilises.",
        ),
        CardText(
            "Node versions (nvm)",
            "Node.js versions installed with nvm, and their global tools.",
            "Projects that use the removed version no longer start.",
            "Remove one version at a time, never the one you use.",
        ),
        ("nvm ls", "nvm uninstall VERSION"),
    ),
    "ollama": Card(
        ORANGE,
        CardText(
            "Modèles Ollama",
            "Des modèles d'IA qui tournent sur ton PC, souvent de plusieurs Go.",
            "Il faut les retélécharger.",
            "Un modèle personnalisé peut être perdu.",
        ),
        CardText(
            "Ollama models",
            "AI models that run on your PC, often several GB each.",
            "You have to download them again.",
            "A model you customised may be lost.",
        ),
        ("ollama list", "ollama rm NAME"),
    ),
    "ai-models": Card(
        ORANGE,
        CardText(
            "Modèles d'IA téléchargés",
            "Des modèles d'IA et des jeux de données gardés par Hugging Face.",
            "Il faut les retélécharger, ce qui peut être long.",
            "Le modèle existe toujours en ligne et tu y as toujours accès.",
        ),
        CardText(
            "Downloaded AI models",
            "AI models and datasets kept by Hugging Face.",
            "You have to download them again, which can take long.",
            "The model is still online and you still have access to it.",
        ),
    ),
    "toolchain": Card(
        ORANGE,
        CardText(
            "Outil de développement",
            "Un langage ou un kit de développement installé pour toi seul.",
            "Les projets qui l'utilisent ne se construisent plus.",
            "Passe par l'outil lui-même pour retirer les vieilles versions. "
            "Son dossier peut aussi contenir des identifiants.",
        ),
        CardText(
            "Development tool",
            "A language or development kit installed for you only.",
            "Projects that use it can no longer be built.",
            "Use the tool itself to remove old versions. "
            "Its folder may also hold credentials.",
        ),
    ),
    "extensions": Card(
        ORANGE,
        CardText(
            "Extensions d'éditeur",
            "Les extensions installées dans ton éditeur de code.",
            "Tu perds leurs fonctions jusqu'à leur réinstallation.",
            "Désinstalle-les depuis l'éditeur, pas depuis le dossier.",
        ),
        CardText(
            "Editor extensions",
            "Extensions installed in your code editor.",
            "You lose their features until you install them again.",
            "Uninstall them from the editor, not from the folder.",
        ),
    ),
    "pip-package": Card(
        ORANGE,
        CardText(
            "Paquet pip",
            "Un paquet Python installé hors d'un projet.",
            "Les scripts et outils qui s'en servent ne marchent plus.",
            "Regarde quels paquets en dépendent.",
        ),
        CardText(
            "pip package",
            "A Python package installed outside any project.",
            "Scripts and tools that use it stop working.",
            "See which packages depend on it.",
        ),
        ("pip show NAME", "pip uninstall NAME"),
    ),
    "npm-package": Card(
        ORANGE,
        CardText(
            "Outil npm global",
            "Un outil JavaScript installé pour tous tes projets.",
            "Sa commande n'existe plus dans le terminal.",
            "Tu ne t'en sers plus.",
        ),
        CardText(
            "Global npm tool",
            "A JavaScript tool installed for all your projects.",
            "Its command no longer exists in the terminal.",
            "You no longer use it.",
        ),
        ("npm ls --global", "npm uninstall --global NAME"),
    ),
    "apt-package": Card(
        RED,
        CardText(
            "Paquet apt",
            "Un logiciel ou un composant installé par le système.",
            "D'autres logiciels, ou le système lui-même, peuvent cesser de marcher.",
            "autoremove retire les paquets devenus inutiles : "
            "lis la liste avant d'accepter.",
        ),
        CardText(
            "apt package",
            "Software or a component installed by the system.",
            "Other software, or the system itself, may stop working.",
            "autoremove removes packages no longer needed: "
            "read the list before you accept.",
        ),
        ("apt show NAME", "sudo apt autoremove"),
    ),
    "snap-package": Card(
        ORANGE,
        CardText(
            "Application Snap",
            "Une application installée avec Snap.",
            "Elle disparaît, et ses réglages peuvent partir avec elle.",
            "Ce n'est pas une base comme core22 ou snapd, "
            "dont d'autres applications ont besoin.",
        ),
        CardText(
            "Snap application",
            "An application installed with Snap.",
            "It goes away, and its settings may go with it.",
            "It is not a base such as core22 or snapd, which other applications need.",
        ),
        ("snap info NAME", "sudo snap remove NAME"),
    ),
    "flatpak-package": Card(
        ORANGE,
        CardText(
            "Application Flatpak",
            "Une application installée avec Flatpak, ou un composant partagé.",
            "Elle disparaît, mais ses données restent dans ~/.var/app.",
            "La commande ci-dessous retire seulement les composants inutilisés.",
        ),
        CardText(
            "Flatpak application",
            "An application installed with Flatpak, or a shared component.",
            "It goes away, but its data stays in ~/.var/app.",
            "The command below only removes unused components.",
        ),
        ("flatpak uninstall --unused",),
    ),
    "local": Card(
        RED,
        CardText(
            "Dossier ~/.local",
            "Les données de tes applications et des programmes installés pour toi seul.",
            "Tu peux perdre des réglages, des mots de passe enregistrés "
            "et des sauvegardes de jeux.",
            "Ne supprime jamais ce dossier entier : passe par chaque application.",
        ),
        CardText(
            "~/.local folder",
            "Data of your applications and programs installed for you only.",
            "You may lose settings, saved passwords and saved games.",
            "Never delete the whole folder: go through each application.",
        ),
    ),
    "app-data": Card(
        RED,
        CardText(
            "Données d'une application",
            "Un dossier caché ou réservé où une application garde ses réglages.",
            "L'application oublie tout, y compris parfois des clés ou des comptes.",
            "Cherche à quelle application il appartient.",
        ),
        CardText(
            "Application data",
            "A hidden or reserved folder where an application keeps its settings.",
            "The application forgets everything, sometimes keys or accounts too.",
            "Find out which application it belongs to.",
        ),
    ),
    "personal-folder": Card(
        ORANGE,
        CardText(
            "Dossier personnel",
            "Un dossier que tu as créé ou rempli toi-même.",
            "Ce qu'il contient est perdu si tu n'as pas de copie.",
            "Toi seul sais ce qui compte : ouvre-le et fais une sauvegarde.",
        ),
        CardText(
            "Personal folder",
            "A folder you created or filled yourself.",
            "What it holds is lost if you have no copy.",
            "Only you know what matters: open it and make a backup.",
        ),
    ),
    "large-file": Card(
        ORANGE,
        CardText(
            "Gros fichier",
            "Un des plus gros fichiers de ton dossier personnel.",
            "Il est perdu si tu n'as pas de copie.",
            "Regarde dans quel dossier il se trouve : il peut servir à une application.",
        ),
        CardText(
            "Large file",
            "One of the largest files in your home folder.",
            "It is lost if you have no copy.",
            "Look at the folder it is in: an application may need it.",
        ),
    ),
    "manual": Card(
        ORANGE,
        CardText(
            "Logiciel installé à la main",
            "Un logiciel installé sans passer par apt, Snap ou Flatpak.",
            "Il ne marche plus, et rien ne le réinstalle tout seul.",
            "Cherche son propre désinstalleur ou sa documentation.",
        ),
        CardText(
            "Manually installed software",
            "Software installed without apt, Snap or Flatpak.",
            "It stops working, and nothing installs it again by itself.",
            "Look for its own uninstaller or its documentation.",
        ),
    ),
    "logs": Card(
        ORANGE,
        CardText(
            "Journaux du système",
            "L'historique de ce que font le système et ses services.",
            "Tu perds de quoi comprendre une panne passée.",
            "Réduis-les avec la commande, ne supprime pas le dossier.",
        ),
        CardText(
            "System logs",
            "The history of what the system and its services do.",
            "You lose what helps to understand a past failure.",
            "Shrink them with the command, do not delete the folder.",
        ),
        ("journalctl --disk-usage", "sudo journalctl --vacuum-size=500M"),
    ),
    "system-cache": Card(
        ORANGE,
        CardText(
            "Cache du système",
            "Des fichiers gardés par le système, surtout les paquets apt téléchargés.",
            "Le système les recrée ou les retélécharge.",
            "Utilise la commande : le dossier lui-même doit rester.",
        ),
        CardText(
            "System cache",
            "Files kept by the system, mostly downloaded apt packages.",
            "The system creates or downloads them again.",
            "Use the command: the folder itself must stay.",
        ),
        ("sudo apt clean",),
    ),
    "service-data": Card(
        RED,
        CardText(
            "Données d'un service",
            "Les données d'un service du système, par exemple une base de données.",
            "Le service perd ses données ou ne démarre plus.",
            "Passe par le service lui-même, jamais par le dossier.",
        ),
        CardText(
            "Service data",
            "Data of a system service, for example a database.",
            "The service loses its data or no longer starts.",
            "Go through the service itself, never through the folder.",
        ),
    ),
    "swap": Card(
        RED,
        CardText(
            "Mémoire d'échange (swap)",
            "Un fichier qui aide le PC quand la mémoire vive est pleine.",
            "Le PC peut se bloquer ou fermer des applications.",
            "Ne le supprime pas pendant qu'il est utilisé.",
        ),
        CardText(
            "Swap memory",
            "A file that helps the PC when its memory is full.",
            "The PC may freeze or close applications.",
            "Do not delete it while it is in use.",
        ),
        ("swapon --show",),
    ),
}

BY_NAME = {
    "node_modules": "node-modules",
    "venv": "venv",
    ".venv": "venv",
    "nvm": "nvm",
    "Ollama models": "ollama",
    "npm cache": "npm-cache",
    "~/.cache": "cache",
    "~/.local": "local",
    "~/.npm": "npm-cache",
    "~/.nvm": "nvm",
    "~/.ollama": "ollama",
    "~/snap": "app-data",
    **dict.fromkeys(
        (
            "~/.bun",
            "~/.cargo",
            "~/.gradle",
            "~/.m2",
            "~/.pyenv",
            "~/.rbenv",
            "~/.rustup",
            "~/.sdkman",
        ),
        "toolchain",
    ),
}

BY_SOURCE = {
    "apt": "apt-package",
    "snap": "snap-package",
    "flatpak": "flatpak-package",
    "pip": "pip-package",
    "npm": "npm-package",
    "trash": "trash",
}


def card_key(item: ScannedItem) -> str | None:
    """Choose the card of an item, or None when Fala does not know it.
    Choisit la fiche d'un élément, ou None quand Fala ne le connaît pas.
    """
    if item.source in BY_SOURCE:
        return BY_SOURCE[item.source]
    # A file may be called "venv": only folders Fala recognised use their name.
    # Un fichier peut s'appeler « venv » : seuls les dossiers reconnus ont ce droit.
    if item.category != "large-file" and item.name in BY_NAME:
        return BY_NAME[item.name]
    if item.category == "personal":
        hidden = Path(item.path).name.startswith(".")
        return "app-data" if hidden else "personal-folder"
    if item.category == "container":
        return "docker-image"
    return item.category if item.category in CARDS else None


def risk_of(key: str | None) -> str:
    """Give the risk written on a card, or "inconnu" without a card.
    Donne le risque écrit sur une fiche, ou "inconnu" sans fiche.
    """
    return CARDS[key].risk if key in CARDS else UNKNOWN
