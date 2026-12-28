"""Check that everything on the disk is counted, once.
Vérifie que tout le disque est compté, une seule fois.
"""

import os
from pathlib import Path
from types import SimpleNamespace

from fala.core import scan_service, system_info
from fala.scanners import system
from fala.scanners.base import ScannedItem, directory_size
from fala.scanners.docker import DockerScanner
from fala.scanners.flatpak import FlatpakScanner
from fala.scanners.home import HomeScanner
from fala.scanners.system import SystemScanner


def _output(text: str):
    """Imitate a finished command.
    Imite une commande terminée.
    """
    return lambda *args, **kwargs: SimpleNamespace(stdout=text)


def _write(path: Path, size: int) -> Path:
    """Create a file of a given size, with its folders.
    Crée un fichier d'une taille donnée, avec ses dossiers.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x" * size)
    return path


def test_manual_software_is_found_but_not_apt_packages(tmp_path, monkeypatch) -> None:
    """A folder owned by an apt package is already counted by apt.
    Un dossier qui appartient à un paquet apt est déjà compté par apt.
    """
    _write(tmp_path / "opt/node/bin/node", 70)
    _write(tmp_path / "opt/google/chrome", 90)
    _write(tmp_path / "lib/postgresql/base", 30)
    _write(tmp_path / "lib/docker/layer", 500)
    monkeypatch.setattr(system, "MANUAL_ROOTS", (tmp_path / "opt",))
    monkeypatch.setattr(system, "SYSTEM_PATHS", {tmp_path / "missing": "logs"})
    monkeypatch.setattr(system, "VAR_LIB", tmp_path / "lib")
    owned = f"google-chrome-stable: {tmp_path / 'opt/google'}\n"
    monkeypatch.setattr("subprocess.run", _output(owned))

    items = SystemScanner().scan()

    assert [(item.path, item.category, item.size) for item in items] == [
        (str(tmp_path / "opt/node"), "manual", 70),
        (str(tmp_path / "lib/postgresql"), "service-data", 30),
    ]


def test_hard_links_are_counted_once(tmp_path, monkeypatch) -> None:
    """uv links one file into a cache and a venv: the disk holds it once.
    uv lie un fichier dans un cache et un venv : le disque le garde une fois.
    """
    original = _write(tmp_path / ".cache/uv/lib.so", 100)
    (tmp_path / "app/.venv").mkdir(parents=True)
    os.link(original, tmp_path / "app/.venv/lib.so")
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    items = HomeScanner().scan()

    assert sum(item.size for item in items if item.category == "personal") == 100
    assert directory_size(tmp_path) == 100


def test_docker_volumes_and_cache_are_listed(monkeypatch) -> None:
    """Images are listed one by one, the rest of Docker as totals.
    Les images sont listées une à une, le reste de Docker en totaux.
    """
    usage = "Images\t2\t1GB\nLocal Volumes\t3\t2.5GB\nBuild Cache\t0\t0B\n"
    monkeypatch.setattr("subprocess.run", _output(usage))

    items = DockerScanner().scan()

    assert [(item.name, item.category, item.size) for item in items] == [
        ("Docker Local Volumes (3)", "docker-volumes", 2_500_000_000)
    ]


def test_user_flatpak_gives_its_real_folder(tmp_path, monkeypatch) -> None:
    """The folder lets the report take these bytes out of the home share.
    Le dossier permet au rapport de retirer ces octets de la part personnelle.
    """
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    folder = tmp_path / ".local/share/flatpak/app/org.fala.App/x86_64/stable"
    folder.mkdir(parents=True)
    line = "org.fala.App\tFala\t1.0\t1.2 MB\tx86_64\tstable\tuser\n"
    monkeypatch.setattr("subprocess.run", _output(line))

    assert FlatpakScanner().scan()[0].path == str(folder)


def test_each_disk_is_counted_once(monkeypatch) -> None:
    """btrfs mounts one disk at / and /home; /data is another disk.
    btrfs monte un même disque sur / et /home ; /data est un autre disque.
    """
    root = Path("/")
    mounts = [
        SimpleNamespace(mountpoint=str(root), device="/dev/sda2"),
        SimpleNamespace(mountpoint=str(root / "home"), device="/dev/sda2"),
        SimpleNamespace(mountpoint=str(root / "data"), device="/dev/sdb1"),
    ]
    monkeypatch.setattr(system_info.psutil, "disk_partitions", lambda all: mounts)
    sizes = {root: 100, root / "home": 100, root / "data": 7}
    monkeypatch.setattr(
        system_info.shutil,
        "disk_usage",
        lambda path: SimpleNamespace(used=sizes[path]),
    )

    folders = [root, root / "home" / "me", root / "data" / "x", root / "opt"]

    assert system_info.used_space(folders) == 107


def test_the_rest_of_the_disk_is_admitted(monkeypatch) -> None:
    """What nobody explained becomes one item, never a negative one.
    Ce que personne n'explique devient un élément, jamais négatif.
    """
    monkeypatch.setattr(scan_service.sys, "platform", "linux")
    monkeypatch.setattr(scan_service, "used_space", lambda folders: 100)
    known = ScannedItem("a", "", 60, None, "apt", "application")

    assert [item.size for item in scan_service._unidentified([known])] == [40]
    assert scan_service._unidentified([known, known]) == []
