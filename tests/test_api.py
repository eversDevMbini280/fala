"""Check the local guard: no token, wrong token, right token, foreign host.
Vérifie le garde local : sans jeton, mauvais jeton, bon jeton, hôte étranger.
"""

from fastapi.testclient import TestClient

from fala.server.main import app
from fala.server.security import TOKEN

client = TestClient(app, base_url="http://127.0.0.1")


def test_without_token_is_refused() -> None:
    """An anonymous call gets a 401.
    Un appel anonyme reçoit un 401.
    """
    assert client.get("/api/status").status_code == 401


def test_wrong_token_is_refused() -> None:
    """A made-up token gets a 401.
    Un jeton inventé reçoit un 401.
    """
    response = client.get("/api/status", headers={"X-Fala-Token": "faux"})
    assert response.status_code == 401


def test_right_token_is_accepted() -> None:
    """The real token opens the API.
    Le vrai jeton ouvre l'API.
    """
    response = client.get("/api/status", headers={"X-Fala-Token": TOKEN})
    assert response.status_code == 200
    assert response.json()["app"] == "fala"


def test_foreign_host_is_refused() -> None:
    """A request aimed at another domain gets a 403.
    Une requête visant un autre domaine reçoit un 403.
    """
    evil = TestClient(app, base_url="http://evil.example")
    response = evil.get("/api/status", headers={"X-Fala-Token": TOKEN})
    assert response.status_code == 403
