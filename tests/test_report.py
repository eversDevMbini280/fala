"""Check scan report aggregation.
Vérifie l'agrégation du rapport de scan.
"""

from datetime import datetime
from pathlib import Path

from fala.core.database import SessionLocal
from fala.core.models import Item, Scan, TimelineEvent, create_tables
from fala.core.report import build_report, size_by_risk, size_by_source


def test_report_groups_sources_and_counts_timeline() -> None:
    """The report groups sizes and counts historical events."""
    create_tables()
    with SessionLocal() as db:
        scan = Scan(system="linux")
        scan.items = [
            Item(
                name="a", path="", size=10, source="apt", category="app", risk="inconnu"
            ),
            Item(
                name="b",
                path="",
                size=20,
                source="snap",
                category="app",
                risk="inconnu",
            ),
        ]
        scan.events = [
            TimelineEvent(
                occurred_at=datetime(2026, 1, 1),
                action="install",
                source="apt",
                package="a",
                old_version="<none>",
                new_version="1",
            )
        ]
        db.add(scan)
        db.commit()

        report = build_report(db)

    assert report.total_items == 2
    assert report.total_size == 30
    assert report.sources[0].source == "snap"
    assert report.timeline_count == 1


def _item(path: Path | str, size: int, source: str) -> Item:
    """Build an unsaved item with only what the size count needs.
    Construit un élément non enregistré, avec le strict nécessaire au calcul.
    """
    return Item(name="x", path=str(path), size=size, source=source)


def test_home_details_are_not_counted_twice(tmp_path: Path) -> None:
    """A folder already includes its node_modules and its large files.
    Un dossier contient déjà son node_modules et ses gros fichiers.
    """
    project = tmp_path / "project"
    items = [
        _item(project, 100, "home"),
        _item(project / "node_modules", 80, "home"),
        _item(project / "node_modules" / "big.bin", 80, "home"),
        _item(tmp_path / "video.mp4", 50, "home"),
    ]

    assert size_by_source(items) == {"home": 150}


def test_nested_sources_share_the_size_without_overlap(tmp_path: Path) -> None:
    """Tools and trash inside the home folder are taken out of its share.
    Les outils et la corbeille du dossier personnel sont retirés de sa part.
    """
    nvm = tmp_path / ".nvm" / "versions"
    trashed = tmp_path / ".local" / "Trash" / "old.iso"
    items = [
        _item(nvm, 90, "developer"),
        _item(nvm / "node_modules" / "npm", 30, "npm"),
        _item(tmp_path / ".nvm", 100, "home"),
        _item(nvm / "node_modules", 40, "home"),
        _item(nvm / "node_modules" / "npm" / "big.js", 20, "home"),
        _item(tmp_path / ".local", 70, "home"),
        _item(trashed, 60, "home"),
        _item(trashed, 60, "trash"),
    ]

    sizes = size_by_source(items)

    assert sizes == {"developer": 60, "npm": 30, "home": 20, "trash": 60}
    assert sum(sizes.values()) == 170


def test_risks_add_up_to_the_same_total(tmp_path: Path) -> None:
    """node_modules leaves its folder; a big file keeps the risk of its folder.
    node_modules sort de son dossier ; un gros fichier garde le risque du sien.
    """
    project = tmp_path / "projects"
    items = [
        _item(project, 100, "home"),
        _item(project / "web" / "node_modules", 60, "home"),
        _item(tmp_path / ".cache", 50, "home"),
        _item(tmp_path / ".cache" / "model.bin", 40, "home"),
        _item("", 5, "unidentified"),
    ]
    for item, risk in zip(
        items, ("orange", "vert", "vert", "orange", "inconnu"), strict=True
    ):
        item.risk = risk
    items[3].category = "large-file"

    risks = size_by_risk(items)

    assert risks == {"orange": 40, "vert": 110, "inconnu": 5}
    assert sum(risks.values()) == sum(size_by_source(items).values())


def test_same_folder_from_two_sources_counts_once(tmp_path: Path) -> None:
    """A tool that is also a home folder belongs to the tool.
    Un outil qui est aussi un dossier personnel revient à l'outil.
    """
    items = [_item(tmp_path, 40, "home"), _item(tmp_path, 40, "developer")]

    assert size_by_source(items) == {"home": 0, "developer": 40}


def test_items_without_a_real_path_are_all_counted() -> None:
    """Package names and image identifiers are not places on the disk.
    Un nom de paquet ou un identifiant d'image n'est pas un lieu du disque.
    """
    items = [_item("", 10, "apt"), _item("", 20, "apt"), _item("abc", 5, "docker")]

    assert size_by_source(items) == {"apt": 30, "docker": 5}


def test_docker_image_with_two_tags_counts_once() -> None:
    """Two tags of one image share the same bytes; another image adds its own.
    Deux étiquettes d'une image partagent les mêmes octets ; une autre s'ajoute.
    """
    items = [
        _item("abc", 500, "docker"),
        _item("abc", 500, "docker"),
        _item("def", 70, "docker"),
    ]

    assert size_by_source(items) == {"docker": 570}
