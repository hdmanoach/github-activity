# github-activity

Affiche l'activite recente d'un utilisateur GitHub, en ligne de commande et dans le navigateur.

Projet realise dans le cadre du challenge [GitHub User Activity de roadmap.sh](https://roadmap.sh/projects/github-user-activity).

Projet Python realise avec l'API publique GitHub, sans bibliotheque externe pour la recuperer
(`urllib` de la bibliotheque standard uniquement).

## Fonctionnalites

- **CLI** : `github-activity <username>` avec filtrage par type et sortie JSON
- **Web** : formulaire HTML + endpoint JSON `/api/activity/{username}`
- Gestion des erreurs : utilisateur inconnu (404), quota depasse (403), panne reseau, timeout
- `GITHUB_TOKEN` optionnel (leve la limite de 60 a 5000 requetes/heure)
- Tests (29) et CI GitHub Actions sur Python 3.11, 3.12 et 3.13

## Installation

Prerequis : Python >= 3.11 et [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

## Utilisation - CLI

```bash
$ uv run github-activity sindresorhus -n 5
- Pushed to sindresorhus/sindresorhus.github.com
- Commented on an issue in vadimdemedes/ink
- Closed an issue in sindresorhus/globals
- Published a release in sindresorhus/globals

$ uv run github-activity torvalds -t PushEvent -n 2   # filtrer par type
$ uv run github-activity torvalds --json | jq         # sortie machine
$ uv run github-activity ce-compte-nexiste-pas       # erreur -> code de sortie 1
Erreur : Utilisateur GitHub introuvable : ce-compte-nexiste-pas
```

Options : `-n/--limit` (defaut 10), `-t/--type` (repetable), `--json`, `-h/--help`.

## Utilisation - Web

```bash
uv run uvicorn github_activity.web:app --reload
```

- http://127.0.0.1:8000 : formulaire (nom d'utilisateur, type, nombre d'events)
- http://127.0.0.1:8000/api/activity/sindresorhus?limit=5 : version JSON
- http://127.0.0.1:8000/docs : documentation OpenAPI generee par FastAPI

## Developpement

```bash
uv run pytest --cov=github_activity   # tests + couverture
uv run ruff check .                  # lint
```

La CI (`.github/workflows/ci.yml`) execute le lint et les tests sur chaque push et pull request.

## Structure

```
src/github_activity/
├── api.py        # appel de l'API GitHub (urllib), erreurs typees
├── format.py     # event GitHub -> ligne lisible
├── cli.py        # interface ligne de commande (argparse)
├── web.py        # interface web (FastAPI + Jinja2)
└── templates/index.html
tests/            # test_api, test_format, test_cli, test_web
```

## Choix techniques

- **`urllib` plutot que `requests`** : contrainte du projet (aucune bibliotheque externe pour
  recuperer l'activite GitHub), et cela evite une dependance supplementaire.
- **Separation reseau / formatage / interfaces** : `api.py` ne connait pas l'affichage,
  `format.py` est compose de fonctions pures facilement testables, `cli.py` et `web.py`
  reutilisent la meme logique.
- **Un seul appel reseau puis filtrage local** : economise le quota de l'API.
- **Table de correspondance `FORMATTERS`** au lieu d'une chaine de `if/elif` : ajouter
  un type d'event ne modifie pas le code existant.
- **Code defensif** : `.get()` partout, type d'event inconnu gere, payload incomplet
  (l'API ne fournit pas toujours le nombre de commits).
- **Tests sans reseau** : `urlopen` est mocke, donc rapides et deterministes en CI.

## Limites

- L'API ne renvoie que les events publics des 90 derniers jours (300 maximum).
- Sans token, 60 requetes/heure par IP.
