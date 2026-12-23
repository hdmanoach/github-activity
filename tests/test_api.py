"""Tests de la couche reseau.

Aucun test ne touche le vrai reseau : urlopen est toujours remplace par une
fausse fonction via monkeypatch. C'est plus rapide, deterministe, et ca
fonctionne en CI sans connexion.
"""

import json
import urllib.error
from typing import Self

import pytest

from github_activity.api import (
    GitHubError,
    RateLimitExceeded,
    UserNotFound,
    fetch_events,
)


class FakeResponse:
    """Imite la reponse de urllib : un context manager qui renvoie du JSON."""

    def __init__(self, payload: object) -> None:
        self._data = json.dumps(payload).encode()

    def read(self) -> bytes:
        return self._data

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc: object) -> bool:
        return False


def patch_urlopen(monkeypatch, *, payload=None, error=None) -> dict:
    """Remplace urlopen et retourne un dict pour inspecter les appels."""
    captured: dict = {}

    def _urlopen(request, timeout=None):
        captured["request"] = request
        captured["timeout"] = timeout
        if error is not None:
            raise error
        return FakeResponse(payload)

    monkeypatch.setattr("github_activity.api.urllib.request.urlopen", _urlopen)
    return captured


def test_fetch_events_returns_payload(monkeypatch):
    events = [{"type": "PushEvent"}]
    captured = patch_urlopen(monkeypatch, payload=events)

    assert fetch_events("octocat") == events
    # L'URL doit contenir le nom d'utilisateur et une pagination bornee.
    url = captured["request"].full_url
    assert "/users/octocat/events" in url
    assert "per_page=30" in url


def test_fetch_events_sends_user_agent(monkeypatch):
    # L'API GitHub refuse les requetes sans User-Agent (403).
    captured = patch_urlopen(monkeypatch, payload=[])

    fetch_events("octocat")

    assert captured["request"].get_header("User-agent") == "github-activity"


def test_fetch_events_uses_token_from_env(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "secret-token")
    captured = patch_urlopen(monkeypatch, payload=[])

    fetch_events("octocat")

    assert captured["request"].get_header("Authorization") == "Bearer secret-token"


def test_fetch_events_unknown_user(monkeypatch):
    error = urllib.error.HTTPError("url", 404, "Not Found", {}, None)
    patch_urlopen(monkeypatch, error=error)

    with pytest.raises(UserNotFound):
        fetch_events("ce-compte-nexiste-pas")


def test_fetch_events_rate_limit(monkeypatch):
    headers = {"X-RateLimit-Remaining": "0"}
    error = urllib.error.HTTPError("url", 403, "Forbidden", headers, None)
    patch_urlopen(monkeypatch, error=error)

    with pytest.raises(RateLimitExceeded, match="plus tard"):
        fetch_events("octocat")


def test_fetch_events_rate_limit_mentions_reset_time(monkeypatch):
    # Avec l'en-tete de reset, le message indique l'heure au lieu de "plus tard".
    headers = {"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1893456000"}
    error = urllib.error.HTTPError("url", 403, "Forbidden", headers, None)
    patch_urlopen(monkeypatch, error=error)

    with pytest.raises(RateLimitExceeded, match="Reessaie apres"):
        fetch_events("octocat")


def test_fetch_events_other_http_error(monkeypatch):
    error = urllib.error.HTTPError("url", 500, "Server Error", {}, None)
    patch_urlopen(monkeypatch, error=error)

    with pytest.raises(GitHubError, match="500"):
        fetch_events("octocat")


def test_fetch_events_network_error(monkeypatch):
    patch_urlopen(monkeypatch, error=urllib.error.URLError("hors ligne"))

    with pytest.raises(GitHubError, match="Impossible de joindre"):
        fetch_events("octocat")


def test_invalid_username_does_not_hit_network(monkeypatch):
    # Un nom invalide doit etre rejete avant tout appel reseau.
    def _boom(*args, **kwargs):
        raise AssertionError("urlopen ne doit pas etre appele")

    monkeypatch.setattr("github_activity.api.urllib.request.urlopen", _boom)

    with pytest.raises(UserNotFound):
        fetch_events("bad user!!")
