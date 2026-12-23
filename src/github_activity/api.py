from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from typing import Any

API_URL = "https://api.github.com/users/{username}/events"
TIMEOUT_SECONDS = 10
USERNAME_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")


class GitHubError(Exception):
    """Erreur lors de l'appel a l'API GitHub."""


class UserNotFound(GitHubError):
    """Utilisateur GitHub inexistant ou nom invalide."""


class RateLimitExceeded(GitHubError):
    """Quota de requetes de l'API GitHub depasse."""


def _build_request(username: str, per_page: int, token: str | None) -> urllib.request.Request:
    query = urllib.parse.urlencode({"per_page": per_page})
    url = f"{API_URL.format(username=urllib.parse.quote(username))}?{query}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-activity",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return urllib.request.Request(url, headers=headers)


def _rate_limit_message(headers: Any) -> str:
    """Construit le message d'erreur, avec l'heure de reset si elle est connue."""
    base = "Limite de requetes GitHub atteinte."
    reset = headers.get("X-RateLimit-Reset")
    # L'en-tete contient un timestamp epoch (UTC) : on l'affiche en heure locale.
    if reset and str(reset).isdigit():
        local = datetime.fromtimestamp(int(reset)).strftime("%H:%M")
        return f"{base} Reessaie apres {local} ou definis GITHUB_TOKEN."
    return f"{base} Reessaie plus tard ou definis GITHUB_TOKEN."


def fetch_events(
    username: str,
    per_page: int = 30,
    token: str | None = None,
) -> list[dict[str, Any]]:
    username = username.strip()
    if not USERNAME_RE.match(username):
        raise UserNotFound(f"Nom d'utilisateur invalide : {username!r}")

    request = _build_request(username, max(1, min(per_page, 100)), token or os.environ.get("GITHUB_TOKEN"))
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            events: list[dict[str, Any]] = json.load(response)
            return events
    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise UserNotFound(f"Utilisateur GitHub introuvable : {username}") from error
        if error.code in (403, 429) and error.headers.get("X-RateLimit-Remaining") == "0":
            raise RateLimitExceeded(_rate_limit_message(error.headers)) from error
        raise GitHubError(f"L'API GitHub a repondu {error.code} ({error.reason}).") from error
    except urllib.error.URLError as error:
        raise GitHubError(f"Impossible de joindre l'API GitHub : {error.reason}") from error
    except TimeoutError as error:
        raise GitHubError("L'API GitHub ne repond pas (timeout).") from error
