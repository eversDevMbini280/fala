"""Find the processes that heat the PC, and calm them safely.
Trouve les processus qui font chauffer le PC, et les calme sans rien casser.
"""

import time
from collections import Counter
from dataclasses import dataclass

import psutil

# System and desktop processes: never touched.
# Processus du système et du bureau : on n'y touche jamais.
PROTECTED = {
    "systemd",
    "init",
    "Xorg",
    "Xwayland",
    "gnome-shell",
    "gdm",
    "sshd",
    "dbus-daemon",
    "NetworkManager",
    "pipewire",
    "wireplumber",
    "explorer.exe",
    "winlogon.exe",
    "launchd",
    "WindowServer",
    "Finder",
}


@dataclass
class Hog:
    """One greedy process and its share of one core.
    Un processus gourmand et sa part d'un cœur.
    """

    pid: int
    name: str
    cpu: float  # % d'un cœur, peut dépasser 100
    proc: psutil.Process


def cpu_temperature() -> float | None:
    """CPU temperature in °C on Linux, None elsewhere.
    Température du processeur en °C sous Linux, None ailleurs.
    """
    if not hasattr(psutil, "sensors_temperatures"):
        return None
    sensors = psutil.sensors_temperatures()
    for key in ("coretemp", "k10temp", "cpu_thermal", "acpitz"):
        if sensors.get(key):
            return max(reading.current for reading in sensors[key])
    return None


def _own_pids() -> set[int]:
    """Fala itself and the terminal chain that started it.
    Fala lui-même et la chaîne de terminaux qui l'a lancé.
    """
    me = psutil.Process()
    return {me.pid, *(parent.pid for parent in me.parents())}


def browser_pids(client: tuple[str, int], server: tuple[str, int]) -> set[int]:
    """Processes of the browser that called the server from this address and port.
    Processus du navigateur qui a appelé le serveur depuis cette adresse et ce port.

    Both ends count: another program may use the same port to go elsewhere.
    Les deux bouts comptent : un autre programme peut avoir le même port, vers ailleurs.

    Freezing them would also freeze the page that can wake them up.
    Les geler gèlerait aussi la page qui permet de les relancer.
    """
    for proc in psutil.process_iter():
        try:
            ends = [
                (tuple(link.laddr), tuple(link.raddr))
                for link in proc.net_connections("tcp")
                if link.raddr
            ]
            if (client, server) not in ends:
                continue
            program = proc.exe()
            while (parent := proc.parent()) and parent.exe() == program:
                proc = parent
            return {proc.pid, *(child.pid for child in proc.children(recursive=True))}
        except psutil.Error:
            continue
    return set()


def is_protected(
    proc: psutil.Process, browser: set[int] | frozenset[int] = frozenset()
) -> bool:
    """True when this process must be left alone.
    Vrai quand ce processus doit être laissé tranquille.
    """
    try:
        return (
            proc.pid in (0, 1)
            or proc.pid in browser
            or proc.pid in _own_pids()
            or proc.name() in PROTECTED
            or proc.username() != psutil.Process().username()
        )
    except psutil.Error:
        return True  # en cas de doute, on protège


def top_processes(count: int = 10, interval: float = 1.0) -> list[Hog]:
    """The processes that use the most CPU.
    Les processus qui consomment le plus de processeur.
    """
    procs = list(psutil.process_iter())
    for proc in procs:
        try:
            proc.cpu_percent(None)  # démarre la mesure
        except psutil.Error:
            pass
    time.sleep(interval)
    hogs = []
    for proc in procs:
        try:
            hogs.append(Hog(proc.pid, proc.name(), proc.cpu_percent(None), proc))
        except psutil.Error:
            continue
    return sorted(hogs, key=lambda hog: hog.cpu, reverse=True)[:count]


def lower_priority(proc: psutil.Process) -> None:
    """Keep running, but give way to others.
    Le processus continue, mais cède la place aux autres.
    """
    if psutil.WINDOWS:
        proc.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    else:
        proc.nice(10)


def pause(proc: psutil.Process) -> None:
    """Freeze the process; nothing is lost.
    Gèle le processus ; rien n'est perdu.
    """
    proc.suspend()


def resume(proc: psutil.Process) -> None:
    """Wake up a paused process.
    Relance un processus en pause.
    """
    proc.resume()


def close(proc: psutil.Process) -> None:
    """Ask the process to quit; unsaved work is lost.
    Demande au processus de se fermer ; le travail non enregistré est perdu.
    """
    proc.terminate()


def closes_with(proc: psutil.Process, limit: int = 5) -> list[str]:
    """Name the programs this one started, such as ``node (3)``.
    Nomme les programmes lancés par celui-ci, comme ``node (3)``.

    They may close with it, or keep running alone: nobody can know before.
    Ils peuvent se fermer avec lui, ou continuer seuls : on ne le sait pas d'avance.
    """
    names: Counter[str] = Counter()
    for child in proc.children(recursive=True):
        try:
            names[child.name()] += 1
        except psutil.Error:
            continue  # fermé entre-temps
    shown = [
        f"{name} ({count})" if count > 1 else name
        for name, count in names.most_common(limit)
    ]
    return [*shown, "…"] if len(names) > limit else shown


ACTIONS = {"slow": lower_priority, "pause": pause, "resume": resume, "close": close}


def find(pid: int, started: float) -> psutil.Process:
    """Find the process the user saw, never another one.
    Retrouve le processus vu par l'utilisateur, jamais un autre.

    The system reuses numbers: the start time proves it is the same process.
    Le système réutilise les numéros : l'heure de départ prouve que c'est le même.
    """
    proc = psutil.Process(pid)
    if not abs(proc.create_time() - started) <= 1:  # refuse aussi « nan »
        raise psutil.NoSuchProcess(pid)
    return proc


def act(pid: int, started: float, action: str, browser: set[int]) -> None:
    """Run one action on the process the user saw, or refuse.
    Lance une action sur le processus vu par l'utilisateur, ou refuse.
    """
    proc = find(pid, started)
    if is_protected(proc, browser):
        raise PermissionError(pid)
    ACTIONS[action](proc)


def is_paused(proc: psutil.Process) -> bool:
    """True when the process is frozen.
    Vrai quand le processus est gelé.
    """
    try:
        return proc.status() == psutil.STATUS_STOPPED
    except psutil.Error:
        return False


def is_slowed(proc: psutil.Process) -> bool:
    """True when the process already gives way to others.
    Vrai quand le processus cède déjà la place aux autres.
    """
    try:
        if psutil.WINDOWS:
            return proc.nice() == psutil.BELOW_NORMAL_PRIORITY_CLASS
        return proc.nice() >= 10
    except psutil.Error:
        return False


def paused_processes() -> list[Hog]:
    """Frozen processes: they use no CPU, so the top never shows them.
    Processus gelés : ils n'utilisent plus de CPU, donc le top ne les montre pas.
    """
    return [
        Hog(proc.pid, proc.name(), 0, proc)
        for proc in psutil.process_iter()
        if is_paused(proc) and not is_protected(proc)
    ]
