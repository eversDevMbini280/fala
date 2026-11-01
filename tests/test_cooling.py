"""Check the guards: our own process is protected, the list is cut.
Vérifie les garde-fous : notre propre processus est protégé, la liste est coupée.
"""

import os

import psutil

from fala.core.cooling import is_protected, top_processes


def test_own_process_is_protected() -> None:
    """Fala never touches its own process.
    Fala ne touche jamais son propre processus.
    """
    assert is_protected(psutil.Process(os.getpid()))


def test_top_processes_returns_at_most_count() -> None:
    """The list never exceeds the requested count.
    La liste ne dépasse jamais le nombre demandé.
    """
    assert len(top_processes(3, interval=0.1)) <= 3
