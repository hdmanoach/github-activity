"""Tests de la CLI : on remplace fetch_events pour rester hors ligne."""

import json

import pytest

from github_activity import cli
from github_activity.api import UserNotFound

EVENTS = [
    {
        "type": "PushEvent",
        "repo": {"name": "user/repo"},
        "payload": {"size": 2},
    },
    {
        "type": "WatchEvent",
        "repo": {"name": "user/other"},
        "payload": {},
    },
]


@pytest.fixture
def fake_fetch(monkeypatch):
    """Retourne une liste d'events et enregistre les arguments recus."""
    calls: dict = {}

    def _fetch(username, per_page=30, token=None):
        calls["username"] = username
        calls["per_page"] = per_page
        return list(EVENTS)

    monkeypatch.setattr(cli, "fetch_events", _fetch)
    return calls


def test_cli_prints_formatted_events(fake_fetch, capsys):
    assert cli.main(["octocat"]) == 0
    out = capsys.readouterr().out
    assert "- Pushed 2 commits to user/repo" in out
    assert "- Starred user/other" in out
    assert fake_fetch["username"] == "octocat"


def test_cli_limit(fake_fetch, capsys):
    cli.main(["octocat", "-n", "1"])
    out = capsys.readouterr().out
    assert "Pushed 2 commits" in out
    assert "Starred" not in out


def test_cli_filter_by_type(fake_fetch, capsys):
    cli.main(["octocat", "-t", "watchevent"])
    out = capsys.readouterr().out
    assert "Starred user/other" in out
    assert "Pushed" not in out


def test_cli_json_output(fake_fetch, capsys):
    cli.main(["octocat", "--json", "-n", "1"])
    payload = json.loads(capsys.readouterr().out)
    assert len(payload) == 1
    assert payload[0]["type"] == "PushEvent"


def test_cli_error_returns_exit_code_1(monkeypatch, capsys):
    def _fail(*args, **kwargs):
        raise UserNotFound("Utilisateur GitHub introuvable : inconnu")

    monkeypatch.setattr(cli, "fetch_events", _fail)
    assert cli.main(["inconnu"]) == 1
    captured = capsys.readouterr()
    assert "Erreur" in captured.err
    assert captured.out == ""


def test_cli_no_events(monkeypatch, capsys):
    monkeypatch.setattr(cli, "fetch_events", lambda *a, **k: [])
    assert cli.main(["octocat"]) == 0
    assert "Aucune activite" in capsys.readouterr().out
