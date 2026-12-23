"""Transformation des evenements bruts de l'API GitHub en lignes lisibles.

Un evenement GitHub ressemble a ceci :
    {"type": "PushEvent", "repo": {"name": "user/repo"}, "payload": {...}}

Le champ "payload" change de structure selon le "type" : on isole donc chaque
cas dans une petite fonction dediee. Avantage : chaque cas est testable
separement et l'ajout d'un nouveau type ne touche pas au code existant.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

# Signature commune a toutes les fonctions de formatage :
# elles recoivent le payload de l'event et le nom du depot, et renvoient une phrase.
Formatter = Callable[[dict[str, Any], str], str]


def _plural(count: int, word: str) -> str:
    """Accorde un mot simple : 1 commit, 3 commits."""
    return f"{count} {word}" + ("s" if count > 1 else "")


def _format_push(payload: dict[str, Any], repo: str) -> str:
    # payload["size"] est le vrai nombre de commits : la liste "commits" est
    # tronquee a 20 elements par l'API, donc on ne l'utilise qu'en secours.
    count = payload.get("size")
    if count is None:
        count = len(payload.get("commits", []))
    # Si l'API ne fournit aucun detail, on affiche au moins le depot concerne
    # plutot qu'un trompeur "Pushed 0 commit".
    if not count:
        return f"Pushed to {repo}"
    return f"Pushed {_plural(count, 'commit')} to {repo}"


def _format_watch(payload: dict[str, Any], repo: str) -> str:
    # "WatchEvent" = l'utilisateur a mis une etoile sur le depot.
    return f"Starred {repo}"


def _format_fork(payload: dict[str, Any], repo: str) -> str:
    return f"Forked {repo}"


def _format_issues(payload: dict[str, Any], repo: str) -> str:
    # "action" vaut opened / closed / reopened : on l'utilise pour varier le message.
    messages = {
        "opened": "Opened a new issue",
        "closed": "Closed an issue",
        "reopened": "Reopened an issue",
    }
    return f"{messages.get(payload.get('action', ''), 'Updated an issue')} in {repo}"


def _format_issue_comment(payload: dict[str, Any], repo: str) -> str:
    return f"Commented on an issue in {repo}"


def _format_pull_request(payload: dict[str, Any], repo: str) -> str:
    action = payload.get("action", "")
    # Cas particulier : une PR "closed" peut etre fusionnee ou simplement fermee.
    if action == "closed" and payload.get("pull_request", {}).get("merged"):
        return f"Merged a pull request in {repo}"
    messages = {
        "opened": "Opened a pull request",
        "closed": "Closed a pull request",
        "reopened": "Reopened a pull request",
    }
    return f"{messages.get(action, 'Updated a pull request')} in {repo}"


def _format_pull_request_review(payload: dict[str, Any], repo: str) -> str:
    return f"Reviewed a pull request in {repo}"


def _format_create(payload: dict[str, Any], repo: str) -> str:
    # ref_type = branch / tag / repository : la creation d'un depot n'a pas de sens
    # formule comme "dans le depot", on traite ce cas a part.
    ref_type = payload.get("ref_type", "repository")
    if ref_type == "repository":
        return f"Created repository {repo}"
    return f"Created a {ref_type} in {repo}"


def _format_delete(payload: dict[str, Any], repo: str) -> str:
    return f"Deleted a {payload.get('ref_type', 'branch')} in {repo}"


def _format_release(payload: dict[str, Any], repo: str) -> str:
    return f"Published a release in {repo}"


def _format_public(payload: dict[str, Any], repo: str) -> str:
    return f"Made {repo} public"


def _format_commit_comment(payload: dict[str, Any], repo: str) -> str:
    return f"Commented on a commit in {repo}"


def _format_gollum(payload: dict[str, Any], repo: str) -> str:
    return f"Updated the wiki in {repo}"


def _format_member(payload: dict[str, Any], repo: str) -> str:
    return f"Added a collaborator to {repo}"


# Table de correspondance type -> fonction. Alternative a une longue chaine
# if/elif : chaque nouveau type s'ajoute ici sans modifier le reste du code.
FORMATTERS: dict[str, Formatter] = {
    "PushEvent": _format_push,
    "WatchEvent": _format_watch,
    "ForkEvent": _format_fork,
    "IssuesEvent": _format_issues,
    "IssueCommentEvent": _format_issue_comment,
    "PullRequestEvent": _format_pull_request,
    "PullRequestReviewEvent": _format_pull_request_review,
    "CreateEvent": _format_create,
    "DeleteEvent": _format_delete,
    "ReleaseEvent": _format_release,
    "PublicEvent": _format_public,
    "CommitCommentEvent": _format_commit_comment,
    "GollumEvent": _format_gollum,
    "MemberEvent": _format_member,
}


def format_event(event: dict[str, Any]) -> str:
    """Formate un event en une ligne du type '- Pushed 3 commits to user/repo'."""
    # .get() partout avec une valeur par defaut : l'API peut renvoyer des
    # champs manquants et le programme ne doit pas planter pour autant.
    repo = event.get("repo", {}).get("name", "unknown repository")
    formatter = FORMATTERS.get(event.get("type", ""))
    if formatter is None:
        # Type inconnu (l'API en ajoute de temps en temps) : message generique.
        return f"- {event.get('type', 'Unknown event')} in {repo}"
    return f"- {formatter(event.get('payload', {}), repo)}"


def format_events(events: list[dict[str, Any]]) -> list[str]:
    """Formate une liste d'events (fonction pure, facile a tester)."""
    return [format_event(event) for event in events]


def supported_event_types() -> list[str]:
    """Types d'events formates explicitement.

    Derive de FORMATTERS pour que l'interface (web, aide CLI) reste toujours
    synchronisee avec ce que le code sait reellement afficher.
    """
    return sorted(FORMATTERS)
