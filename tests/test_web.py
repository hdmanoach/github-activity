"""Tests de l'interface web via TestClient (aucun serveur lance)."""

from fastapi.testclient import TestClient

from github_activity import web

client = TestClient(web.app)

EVENT = {
    "type": "PushEvent",
    "repo": {"name": "user/repo"},
    "payload": {"size": 2},
    "created_at": "2026-01-15T10:00:00Z",
}


def test_index_without_query_renders_form():
    response = client.get("/")
    assert response.status_code == 200
    assert "Activité GitHub" in response.text
    # Le select de types est genere depuis FORMATTERS.
    assert "PushEvent" in response.text
    assert "WatchEvent" in response.text


def test_index_shows_activity(monkeypatch):
    monkeypatch.setattr(web, "fetch_events", lambda *a, **k: [EVENT])

    response = client.get("/?username=user")

    assert response.status_code == 200
    assert "Pushed 2 commits to user/repo" in response.text
    assert "2026-01-15" in response.text


def test_index_unknown_user_shows_error(monkeypatch):
    def _fail(*args, **kwargs):
        raise web.UserNotFound("Utilisateur GitHub introuvable : inconnu")

    monkeypatch.setattr(web, "fetch_events", _fail)

    response = client.get("/?username=inconnu")

    # En HTML, l'erreur est affichee dans la page (pas de page JSON).
    assert response.status_code == 200
    assert "introuvable" in response.text


def test_api_returns_json(monkeypatch):
    monkeypatch.setattr(web, "fetch_events", lambda *a, **k: [EVENT])

    response = client.get("/api/activity/user?limit=1")

    assert response.status_code == 200
    assert response.json()[0]["type"] == "PushEvent"


def test_api_unknown_user_returns_404(monkeypatch):
    def _fail(*args, **kwargs):
        raise web.UserNotFound("introuvable")

    monkeypatch.setattr(web, "fetch_events", _fail)

    response = client.get("/api/activity/inconnu")

    assert response.status_code == 404
