"""Check the guards: our own process is protected, the list is cut.
Vérifie les garde-fous : notre propre processus est protégé, la liste est coupée.
"""

import os
import socket
import subprocess
import sys
from collections.abc import Iterator

import psutil
import pytest
from fastapi.testclient import TestClient
from typer.testing import CliRunner

from fala.cli.main import app as cli
from fala.core import cooling
from fala.core.cooling import browser_pids, is_protected, top_processes
from fala.server.main import app
from fala.server.security import TOKEN

HEADERS = {"X-Fala-Token": TOKEN, "X-Fala-Lang": "en"}


@pytest.fixture
def client() -> TestClient:
    """A page that talks to the local server.
    Une page qui parle au serveur local.
    """
    return TestClient(app, base_url="http://127.0.0.1", headers=HEADERS)


@pytest.fixture
def sleeper() -> Iterator[psutil.Process]:
    """A harmless process of ours, closed at the end.
    Un processus à nous, sans danger, fermé à la fin.
    """
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    yield psutil.Process(child.pid)
    child.kill()
    child.wait(timeout=10)


def _ask(client: TestClient, proc: psutil.Process, action: str, shift: float = 0):
    """Send one action, as the page does.
    Envoie une action, comme le fait la page.
    """
    body = {"started": proc.create_time() + shift, "action": action}
    return client.post(f"/api/processes/{proc.pid}", json=body)


def _state(client: TestClient, proc: psutil.Process) -> str | None:
    """Read the state shown by the page, None when it is not listed.
    Lit l'état montré par la page, None quand il n'est pas dans la liste.
    """
    shown = client.get("/api/cpu?count=1").json()["processes"]
    return next((one["state"] for one in shown if one["pid"] == proc.pid), None)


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


def test_page_can_pause_resume_and_close(client: TestClient, sleeper) -> None:
    """A paused process stays listed, or nobody could wake it up.
    Un processus en pause reste affiché, sinon personne ne pourrait le relancer.
    """
    assert _ask(client, sleeper, "pause").status_code == 200
    assert _state(client, sleeper) == "paused"

    assert _ask(client, sleeper, "resume").status_code == 200
    assert not cooling.is_paused(sleeper)

    assert _ask(client, sleeper, "slow").status_code == 200
    assert cooling.is_slowed(sleeper)

    assert _ask(client, sleeper, "close").status_code == 200
    assert psutil.wait_procs([sleeper], timeout=10)[0]


def test_reused_number_is_refused(client: TestClient, sleeper) -> None:
    """Another process may now have the number the page showed.
    Un autre processus peut avoir pris le numéro montré par la page.
    """
    assert _ask(client, sleeper, "close", shift=-60).status_code == 404
    assert sleeper.is_running()


def test_protected_process_is_refused(client: TestClient) -> None:
    """The server checks again, whatever the page sends.
    Le serveur contrôle à nouveau, quoi que la page envoie.
    """
    me = psutil.Process()

    assert _ask(client, me, "pause").status_code == 403


def test_action_needs_the_token_and_a_known_name(client: TestClient, sleeper) -> None:
    """No token or an invented action: nothing happens.
    Sans jeton ou avec une action inventée : rien ne se passe.
    """
    body = {"started": sleeper.create_time(), "action": "close"}
    stranger = TestClient(app, base_url="http://127.0.0.1")

    assert stranger.post(f"/api/processes/{sleeper.pid}", json=body).status_code == 401
    assert _ask(client, sleeper, "delete").status_code == 422
    assert sleeper.is_running()


def test_browser_of_the_page_is_protected() -> None:
    """The program at the other end of the connection is left alone.
    Le programme à l'autre bout de la connexion est laissé tranquille.
    """
    code = (
        "import os, socket, sys, time;"
        "s = socket.create_connection(('127.0.0.1', int(sys.argv[1])));"
        "s.sendall(str(os.getpid()).encode());"
        "time.sleep(60)"
    )
    with socket.create_server(("127.0.0.1", 0)) as server:
        server.settimeout(20)
        port = str(server.getsockname()[1])
        child = subprocess.Popen([sys.executable, "-c", code, port])
        try:
            link, (_, client_port) = server.accept()
            with link:
                link.settimeout(20)
                # On Windows, the venv python only starts another process.
                # Sous Windows, le python du venv ne fait que lancer un autre processus.
                caller = int(link.recv(20))
                browser = browser_pids(client_port)
                assert caller in browser
                assert is_protected(psutil.Process(caller), browser)
        finally:
            child.kill()
            child.wait(timeout=10)


def test_page_cannot_be_framed(client: TestClient) -> None:
    """Another site must not hide the page under its own buttons.
    Un autre site ne doit pas cacher la page sous ses propres boutons.
    """
    headers = client.get("/").headers

    assert "frame-ancestors 'none'" in headers["content-security-policy"]
    assert headers["x-content-type-options"] == "nosniff"


def test_terminal_offers_to_resume(monkeypatch, sleeper) -> None:
    """`fala cool` wakes up what it paused.
    `fala cool` relance ce qu'il a mis en pause.
    """
    cooling.pause(sleeper)
    hog = cooling.Hog(sleeper.pid, "sleeper", 0, sleeper)
    monkeypatch.setattr(cooling, "paused_processes", lambda: [hog])
    monkeypatch.setattr(cooling, "top_processes", lambda count: [])

    shown = CliRunner().invoke(cli, ["--lang", "fr", "cool"], input="r\n").output

    assert "[r] reprendre" in shown
    assert not cooling.is_paused(sleeper)
