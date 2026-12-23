"""Tests du formatage : fonctions pures, donc triviales a tester."""

from github_activity.format import format_event, format_events, supported_event_types


def make_event(type_: str, payload: dict | None = None, repo: str = "user/repo") -> dict:
    return {"type": type_, "repo": {"name": repo}, "payload": payload or {}}


def test_push_with_size():
    event = make_event("PushEvent", {"size": 3, "commits": []})
    assert format_event(event) == "- Pushed 3 commits to user/repo"


def test_push_single_commit_is_singular():
    event = make_event("PushEvent", {"size": 1})
    assert format_event(event) == "- Pushed 1 commit to user/repo"


def test_push_falls_back_on_commits_list():
    # "size" absent : on compte les commits fournis.
    event = make_event("PushEvent", {"commits": [{}, {}]})
    assert format_event(event) == "- Pushed 2 commits to user/repo"


def test_push_without_details():
    # Aucun detail fourni par l'API : on n'invente pas "0 commit".
    event = make_event("PushEvent", {})
    assert format_event(event) == "- Pushed to user/repo"


def test_watch_event():
    assert format_event(make_event("WatchEvent")) == "- Starred user/repo"


def test_issues_event_uses_action():
    assert format_event(make_event("IssuesEvent", {"action": "opened"})) == (
        "- Opened a new issue in user/repo"
    )
    assert format_event(make_event("IssuesEvent", {"action": "closed"})) == (
        "- Closed an issue in user/repo"
    )


def test_pull_request_merged():
    payload = {"action": "closed", "pull_request": {"merged": True}}
    assert format_event(make_event("PullRequestEvent", payload)) == (
        "- Merged a pull request in user/repo"
    )


def test_unknown_event_type_has_fallback():
    assert format_event(make_event("FutureEvent")) == "- FutureEvent in user/repo"


def test_missing_repo_does_not_crash():
    assert format_event({"type": "WatchEvent"}) == "- Starred unknown repository"


def test_format_events_maps_list():
    events = [make_event("WatchEvent"), make_event("ForkEvent")]
    assert format_events(events) == ["- Starred user/repo", "- Forked user/repo"]


def test_supported_event_types_comes_from_formatters():
    types = supported_event_types()
    assert types == sorted(types)
    assert "PushEvent" in types
    assert "WatchEvent" in types
