"""Interface web (FastAPI) : formulaire HTML + endpoint JSON.

Lancement :
    uv run uvicorn github_activity.web:app --reload
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from github_activity.api import (
    GitHubError,
    RateLimitExceeded,
    UserNotFound,
    fetch_events,
)
from github_activity.format import format_event, supported_event_types

TEMPLATES_DIR = Path(__file__).parent / "templates"

app = FastAPI(title="GitHub Activity", description="Activite recente d'un utilisateur GitHub.")
templates = Jinja2Templates(directory=TEMPLATES_DIR)


def load_events(username: str, limit: int, event_type: str | None) -> list[dict[str, Any]]:
    """Recupere, filtre et borne les events ; traduit les erreurs en HTTP."""
    try:
        events = fetch_events(username, per_page=100)
    except UserNotFound as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except RateLimitExceeded as error:
        raise HTTPException(status_code=429, detail=str(error)) from error
    except GitHubError as error:
        # 502 Bad Gateway : c'est GitHub qui a echoue, pas notre service.
        raise HTTPException(status_code=502, detail=str(error)) from error

    if event_type:
        events = [event for event in events if str(event.get("type", "")).lower() == event_type.lower()]
    return events[:limit]


def to_view(events: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Prepare les donnees affichees par le template (logique hors HTML)."""
    return [
        {
            "line": format_event(event).removeprefix("- "),
            "date": event.get("created_at", "")[:10],
        }
        for event in events
    ]


@app.get("/", response_class=HTMLResponse)
def index(
    request: Request,
    username: str | None = None,
    limit: int = Query(10, ge=1, le=100),
    event_type: str | None = Query(None, alias="type"),
):
    """Page HTML : le formulaire et les resultats partagent la meme route."""
    activity = None
    error = None
    if username:
        try:
            activity = to_view(load_events(username, limit, event_type))
        except HTTPException as exc:
            # En HTML on affiche l'erreur dans la page au lieu d'une page JSON.
            error = exc.detail
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "activity": activity,
            "error": error,
            "username": username or "",
            "limit": limit,
            "event_type": event_type or "",
            "event_types": supported_event_types(),
        },
    )


@app.get("/api/activity/{username}")
def api_activity(
    username: str,
    limit: int = Query(10, ge=1, le=100),
    event_type: str | None = Query(None, alias="type"),
) -> list[dict[str, Any]]:
    """Version JSON de la meme logique, pour un front JS ou un autre outil."""
    return load_events(username, limit, event_type)
