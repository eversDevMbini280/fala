"""Find the processes that heat the PC, and calm them safely.
Trouve les processus qui font chauffer le PC, et les calme sans rien casser.
"""

import time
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


def is_protected(proc: psutil.Process) -> bool:
    """True when this process must be left alone.
    Vrai quand ce processus doit être laissé tranquille.
    """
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
    """Freeze the process; resume with proc.resume().
    Gèle le processus ; reprise avec proc.resume().
    """
    proc.suspend()


def close(proc: psutil.Process) -> None:
    """Ask the process to quit; unsaved work is lost.
    Demande au processus de se fermer ; le travail non enregistré est perdu.
    """
    proc.terminate()
