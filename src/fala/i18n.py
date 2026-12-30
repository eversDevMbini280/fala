"""French and English messages, and how the language is chosen.
Messages français et anglais, et comment la langue est choisie.
"""

import os
from locale import getlocale

LANGS = ("fr", "en")

MESSAGES: dict[str, dict[str, str]] = {
    "cli.tagline": {
        "fr": "comprends ton PC avant d'y toucher",
        "en": "understand your PC before you touch it",
    },
    "cli.hint": {
        "fr": "Tape [cyan]fala --help[/cyan] pour voir les commandes.",
        "en": "Type [cyan]fala --help[/cyan] to list the commands.",
    },
    "cli.menu.scan": {"fr": "analyser le disque", "en": "scan the disk"},
    "cli.menu.search": {"fr": "chercher un élément", "en": "search an item"},
    "cli.menu.find": {"fr": "filtrer les éléments", "en": "filter items"},
    "cli.menu.top": {"fr": "voir les processus actifs", "en": "see active processes"},
    "cli.menu.cool": {"fr": "calmer le PC", "en": "cool the PC"},
    "cli.menu.serve": {"fr": "ouvrir l'interface web", "en": "open the web interface"},
    "cli.menu.report": {"fr": "voir le rapport", "en": "show the report"},
    "cli.menu.duplicates": {"fr": "voir les doublons", "en": "show duplicates"},
    "cli.duplicates.running": {
        "fr": "Comparaison des fichiers en cours, cela peut durer...",
        "en": "Comparing files, this can take a while...",
    },
    "cli.duplicates.group": {
        "fr": "{count} fichiers identiques de {size} Mo",
        "en": "{count} identical files of {size} MB",
    },
    "cli.duplicates.done": {
        "fr": "{count} groupe(s). Les copies occupent {size} Mo. Rien n'est supprimé.",
        "en": "{count} group(s). Copies take {size} MB. Nothing is deleted.",
    },
    "cli.duplicates.empty": {
        "fr": "Aucun fichier identique d'au moins {size} Mo.",
        "en": "No identical files of at least {size} MB.",
    },
    "cli.menu.ask_search": {"fr": "Texte à chercher :", "en": "Text to search:"},
    "cli.menu.ask_large": {
        "fr": "Taille minimale en Mo (vide pour tout) :",
        "en": "Minimum size in MB (empty for all):",
    },
    "cli.scan.running": {"fr": "Analyse en cours...", "en": "Scanning..."},
    "cli.scan.name": {"fr": "Nom", "en": "Name"},
    "cli.scan.source": {"fr": "Source", "en": "Source"},
    "cli.scan.category": {"fr": "Catégorie", "en": "Category"},
    "cli.scan.size": {"fr": "Taille (Ko)", "en": "Size (KB)"},
    "cli.scan.risk": {"fr": "Risque", "en": "Risk"},
    "cli.scan.hint": {
        "fr": "Pour comprendre un élément : [cyan]fala search[/cyan] et son nom.",
        "en": "To understand an item: [cyan]fala search[/cyan] and its name.",
    },
    "source.developer": {"fr": "Outils dev", "en": "Dev tools"},
    "source.home": {"fr": "Personnel", "en": "Home"},
    "source.trash": {"fr": "Corbeille", "en": "Trash"},
    "source.system": {"fr": "Système", "en": "System"},
    "source.unidentified": {"fr": "Non identifié", "en": "Unidentified"},
    "cli.menu.unknown": {
        "fr": "Commande inconnue. Utilise un numéro ou une commande Fala.",
        "en": "Unknown command. Use a number or a Fala command.",
    },
    "report.title": {"fr": "Rapport Fala", "en": "Fala report"},
    "report.total": {
        "fr": "{count} éléments · {size} octets",
        "en": "{count} items · {size} bytes",
    },
    "report.by_source": {"fr": "Résumé par source", "en": "Summary by source"},
    "report.largest": {
        "fr": "Éléments les plus lourds",
        "en": "Largest items",
    },
    "report.events": {
        "fr": "Événements historiques : {count}",
        "en": "Past events: {count}",
    },
    "report.section": {"fr": "Section", "en": "Section"},
    "report.items": {"fr": "Éléments", "en": "Items"},
    "report.bytes": {"fr": "Octets", "en": "Bytes"},
    "risk.vert": {"fr": "se recrée", "en": "can come back"},
    "risk.orange": {"fr": "à vérifier", "en": "check first"},
    "risk.rouge": {"fr": "à garder", "en": "keep"},
    "risk.inconnu": {"fr": "à évaluer", "en": "to review"},
    "cli.card.without": {"fr": "Si tu l'enlèves : ", "en": "Without it: "},
    "cli.card.check": {"fr": "À vérifier : ", "en": "Check: "},
    "cli.card.commands": {
        "fr": "Commandes propres (Fala ne les lance pas) :",
        "en": "Clean commands (Fala does not run them):",
    },
    "cli.scan.done": {
        "fr": "{count} éléments trouvés.",
        "en": "{count} items found.",
    },
    "cli.serve.interface": {
        "fr": "Interface web locale : ",
        "en": "Local web interface: ",
    },
    "cli.serve.browser": {
        "fr": "Ouvre cette adresse dans ton navigateur.",
        "en": "Open this address in your browser.",
    },
    "cli.serve.stop": {"fr": "Ctrl+C pour arrêter.", "en": "Ctrl+C to stop."},
    "cli.results": {
        "fr": "{count} résultat(s).",
        "en": "{count} result(s).",
    },
    "cli.search.empty": {
        "fr": "Rien trouvé. As-tu lancé [cyan]fala scan[/cyan] ?",
        "en": "Nothing found. Did you run [cyan]fala scan[/cyan]?",
    },
    "error.host": {"fr": "Hôte refusé", "en": "Host refused"},
    "error.origin": {"fr": "Origine refusée", "en": "Origin refused"},
    "error.token": {"fr": "Jeton invalide", "en": "Invalid token"},
    "error.scan_unknown": {"fr": "Scan inconnu", "en": "Unknown scan"},
    "error.process_gone": {
        "fr": "Ce processus n'existe plus",
        "en": "This process no longer exists",
    },
    "error.process_protected": {
        "fr": "Ce processus est protégé",
        "en": "This process is protected",
    },
    "error.process_refused": {
        "fr": "Le système refuse cette action",
        "en": "The system refuses this action",
    },
    "error.duplicates_unknown": {
        "fr": "Recherche de doublons inconnue",
        "en": "Unknown duplicate search",
    },
    "cli.top.temperature": {
        "fr": "Température : {value}",
        "en": "Temperature: {value}",
    },
    "cli.top.unknown": {"fr": "indisponible ici", "en": "unavailable here"},
    "cli.top.cpu": {"fr": "CPU %", "en": "CPU %"},
    "cli.top.pid": {"fr": "PID", "en": "PID"},
    "cli.top.process": {"fr": "Processus", "en": "Process"},
    "cli.cool.no_culprit": {
        "fr": "Aucun processus coupable. Si le PC chauffe quand même,",
        "en": "No guilty process. If the PC still heats up,",
    },
    "cli.cool.hardware": {
        "fr": "regarde le matériel : ventilateur, poussière, pâte thermique.",
        "en": "look at the hardware: fan, dust, thermal paste.",
    },
    "cli.cool.choice": {
        "fr": "{name} (PID {pid}) {cpu} % CPU\n"
        r"\[b] baisser la priorité, \[p] pause, \[f] fermer, \[i] ignorer",
        "en": "{name} (PID {pid}) {cpu} % CPU\n"
        r"\[b] lower priority, \[p] pause, \[f] close, \[i] ignore",
    },
    "cli.cool.paused": {
        "fr": "{name} (PID {pid}) est en pause\n" r"\[r] reprendre, \[i] ignorer",
        "en": "{name} (PID {pid}) is paused\n" r"\[r] resume, \[i] ignore",
    },
    "cli.cool.closes_with": {
        "fr": "Peut aussi se fermer : {names}",
        "en": "May also close: {names}",
    },
    "cli.cool.confirm_close": {
        "fr": "Le travail non enregistré sera perdu. Fermer ?",
        "en": "Unsaved work will be lost. Close it?",
    },
    "cli.cool.failed": {"fr": "Impossible : {error}", "en": "Cannot do it: {error}"},
}


def resolve_lang(explicit: str | None = None) -> str:
    """Pick the language, from the option down to English.
    Choisit la langue, de l'option jusqu'à l'anglais.
    """
    for candidate in (explicit, os.environ.get("FALA_LANG"), getlocale()[0]):
        code = (candidate or "")[:2].lower()
        if code in LANGS:
            return code
    return "en"


def t(key: str, lang: str, **values: object) -> str:
    """Return one message in one language.
    Renvoie un message dans une langue.
    """
    texts = MESSAGES.get(key, {})
    return (texts.get(lang) or texts.get("en") or key).format(**values)


def source_name(source: str, lang: str) -> str:
    """Name a source; apt, snap or docker keep their own name.
    Nomme une source ; apt, snap ou docker gardent leur nom.
    """
    key = f"source.{source}"
    return t(key, lang) if key in MESSAGES else source
