"""Interface en ligne de commande : github-activity <username>."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from github_activity.api import GitHubError, fetch_events
from github_activity.format import format_events


def build_parser() -> argparse.ArgumentParser:
    """Declare les options une seule fois (reutilisable dans les tests)."""
    parser = argparse.ArgumentParser(
        prog="github-activity",
        description="Affiche l'activite recente d'un utilisateur GitHub.",
    )
    parser.add_argument("username", help="nom d'utilisateur GitHub")
    parser.add_argument(
        "-n",
        "--limit",
        type=int,
        default=10,
        help="nombre d'evenements a afficher (defaut : 10)",
    )
    parser.add_argument(
        "-t",
        "--type",
        action="append",
        metavar="TYPE",
        help="filtrer par type d'evenement (ex : PushEvent), option repetable",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="afficher les evenements bruts en JSON",
    )
    return parser


def _filter_and_limit(events: list[dict[str, Any]], types: list[str] | None, limit: int) -> list[dict[str, Any]]:
    if types:
        # Comparaison insensible a la casse pour tolerer "pushevent" comme "PushEvent".
        wanted = {event_type.lower() for event_type in types}
        events = [event for event in events if str(event.get("type", "")).lower() in wanted]
    return events[: max(limit, 0)]


def main(argv: list[str] | None = None) -> int:
    """Point d'entree du script ; renvoie un code de sortie (0 = succes)."""
    args = build_parser().parse_args(argv)

    try:
        # Un seul appel reseau : on recupere une page d'events puis on filtre
        # localement, ce qui economise le quota (60 requetes/heure sans token).
        events = fetch_events(args.username, per_page=100)
    except GitHubError as error:
        # Message d'erreur sur stderr + code de sortie non nul : standard Unix,
        # indispensable pour que le script soit utilisable dans un pipeline.
        print(f"Erreur : {error}", file=sys.stderr)
        return 1

    events = _filter_and_limit(events, args.type, args.limit)

    if args.json:
        # Sortie machine-readable : permet de chainer avec jq par exemple.
        print(json.dumps(events, indent=2, ensure_ascii=False))
        return 0

    if not events:
        print("Aucune activite recente a afficher.")
        return 0

    print("\n".join(format_events(events)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
