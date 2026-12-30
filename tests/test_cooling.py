"""Check the guards: our own process is protected, the list is cut.
Vérifie les garde-fous : notre propre processus est protégé, la liste est coupée.
"""

import os
import socket
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager

import psutil
import pytest
from fastapi.testclient import TestClient
from typer.testing import CliRunner

from fala.cli.main import app as cli
from fala.core import cooling
from fala.core.cooling import browser_pids, closes_with, is_protected, top_processes
from fala.server.main import app
from fala.server.security import TOKEN

HEADERS = {"X-Fala-Token": TOKEN, "X-Fala-Lang": "en"}


@pytest.fixture
def client() -> TestClient:
    """A page that talks to the local server.
    Une page qui parle au serveur local.
    """
    return TestClient(app, base_url="http://127.0.0.1", headers=HEADERS)


@contextmanager
def _started() -> Iterator[psutil.Process]:
    """Run a harmless process of ours, closed at the end.
    Lance un processus à nous, sans danger, fermé à la fin.
    """
    code = "import time; print('ready', flush=True); time.sleep(60)"
    child = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE)
    # On macOS, Python restarts itself first: a pause sent then could be lost.
    # Sous macOS, Python se relance d'abord : une pause envoyée là peut se perdre.
    child.stdout.readline()
    yield psutil.Process(child.pid)
    child.kill()
    child.communicate(timeout=10)


@pytest.fixture
def sleeper() -> Iterator[psutil.Process]:
    """One such process for the test.
    Un tel processus pour le test.
    """
    with _started() as proc:
        yield proc


@pytest.fixture
def family() -> Iterator[psutil.Process]:
    """A process that started two others, all closed at the end.
    Un processus qui en a lancé deux autres, tous fermés à la fin.
    """
    code = (
        "import subprocess, sys, time;"
        "nap = [sys.executable, '-c', 'import time; time.sleep(60)'];"
        "subprocess.Popen(nap); subprocess.Popen(nap);"
        "print('ready', flush=True); time.sleep(60)"
    )
    parent = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE)
    parent.stdout.readline()
    everyone = [
        *psutil.Process(parent.pid).children(recursive=True),
        psutil.Process(parent.pid),
    ]
    yield everyone[-1]
    for proc in everyone:
        if proc.is_running():
            proc.kill()
    parent.communicate(timeout=10)


def _ask(client: TestClient, proc: psutil.Process, action: str, shift: float = 0):
    """Send one action, as the page does.
    Envoie une action, comme le fait la page.
    """
    body = {"started": proc.create_time() + shift, "action": action}
    return client.post(f"/api/processes/{proc.pid}", json=body)


def _accepted(client: TestClient, proc: psutil.Process, action: str) -> None:
    """Send one action that must work, and show why if it does not.
    Envoie une action qui doit marcher, et montre pourquoi sinon.
    """
    answer = _ask(client, proc, action)
    assert answer.status_code == 200, answer.text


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
    _accepted(client, sleeper, "pause")
    assert _state(client, sleeper) == "paused"

    _accepted(client, sleeper, "resume")
    assert not cooling.is_paused(sleeper)

    _accepted(client, sleeper, "slow")
    assert cooling.is_slowed(sleeper)

    _accepted(client, sleeper, "close")
    assert psutil.wait_procs([sleeper], timeout=10)[0]


def test_pause_works_right_after_the_start(client: TestClient) -> None:
    """A new process is still settling: several tries show a rare refusal.
    Un processus neuf s'installe encore : plusieurs essais montrent un refus rare.
    """
    for _ in range(5):
        with _started() as proc:
            _accepted(client, proc, "pause")
            _accepted(client, proc, "resume")
            assert not cooling.is_paused(proc)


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
        address = server.getsockname()
        child = subprocess.Popen([sys.executable, "-c", code, str(address[1])])
        try:
            link, client = server.accept()
            with link:
                link.settimeout(20)
                # On Windows, the venv python only starts another process.
                # Sous Windows, le python du venv ne fait que lancer un autre processus.
                caller = int(link.recv(20))
                browser = browser_pids(client, address)
                assert caller in browser
                assert is_protected(psutil.Process(caller), browser)
        finally:
            child.kill()
            child.wait(timeout=10)


def test_same_port_going_elsewhere_is_not_the_browser() -> None:
    """Two programs may share port numbers: only the one calling Fala counts.
    Deux programmes peuvent avoir les mêmes ports : seul celui qui appelle Fala compte.
    """
    with (
        socket.create_server(("127.0.0.1", 0)) as elsewhere,
        socket.create_connection(elsewhere.getsockname()) as link,
    ):
        used, wrong = link.getsockname(), elsewhere.getsockname()

        assert os.getpid() in browser_pids(used, wrong)
        assert browser_pids(used, ("127.0.0.1", wrong[1] + 1)) == set()
        assert browser_pids(("127.0.0.2", used[1]), wrong) == set()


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


class _Child:
    """A child process that only has a name.
    Un processus enfant qui n'a qu'un nom.
    """

    def __init__(self, name: str) -> None:
        self._name = name

    def name(self) -> str:
        """Give the name, or fail like a process that just ended.
        Donne le nom, ou échoue comme un processus qui vient de finir.
        """
        if self._name == "gone":
            raise psutil.NoSuchProcess(1)
        return self._name


class _Parent:
    """A process whose children are known.
    Un processus dont les enfants sont connus.
    """

    def __init__(self, *names: str) -> None:
        self._names = names

    def children(self, recursive: bool) -> list[_Child]:
        """Give every descendant.
        Donne tous les descendants.
        """
        assert recursive
        return [_Child(name) for name in self._names]


def test_warning_groups_names_and_stays_short() -> None:
    """Same names are counted, ended ones skipped, a long list is cut.
    Les mêmes noms sont comptés, les finis ignorés, une longue liste est coupée.
    """
    assert closes_with(_Parent()) == []
    assert closes_with(_Parent("node", "gone", "esbuild", "node")) == [
        "node (2)",
        "esbuild",
    ]
    assert closes_with(_Parent("a", "b", "c"), limit=2) == ["a", "b", "…"]


def test_page_reads_what_may_close(client: TestClient, family) -> None:
    """The list is for the process the user saw, and needs the token.
    La liste concerne le processus vu par l'utilisateur, et demande le jeton.
    """
    url = f"/api/processes/{family.pid}/children?started="
    started = family.create_time()
    stranger = TestClient(app, base_url="http://127.0.0.1")

    names = client.get(f"{url}{started}").json()["closes_with"]

    assert names == closes_with(family)
    assert "python" in names[0].lower()
    assert client.get(f"{url}{started - 60}").status_code == 404
    assert client.get(f"{url}nan").status_code == 404
    assert stranger.get(f"{url}{started}").status_code == 401


def test_terminal_warns_before_closing(monkeypatch, family) -> None:
    """The user reads what may close, says no, and nothing closes.
    L'utilisateur lit ce qui peut se fermer, dit non, et rien ne se ferme.
    """
    hog = cooling.Hog(family.pid, "family", 90, family)
    monkeypatch.setattr(cooling, "paused_processes", list)
    monkeypatch.setattr(cooling, "top_processes", lambda count: [hog])

    shown = CliRunner().invoke(cli, ["--lang", "fr", "cool"], input="f\nn\n").output

    assert "Peut aussi se fermer" in shown
    assert closes_with(family)[0] in shown
    assert family.is_running()
