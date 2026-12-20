# TaskFlow – projet DevOps de bout en bout

[![CI](https://github.com/JoeTLBLearning/taskflow/actions/workflows/ci.yml/badge.svg)](https://github.com/JoeTLBLearning/taskflow/actions/workflows/ci.yml)

TaskFlow est une petite API de gestion de tâches (FastAPI + Redis). L'application est volontairement simple : le projet sert à montrer toute la chaîne DevOps, du poste de travail jusqu'au monitoring en production.

## Stack

| Étape | Outils |
|---|---|
| Poste de travail | Ansible (rôles idempotents) sur Ubuntu WSL2 |
| Application | Python 3.12, FastAPI, Redis, pytest, ruff |
| Conteneurisation | Dockerfile multi-stage non-root, Docker Compose |
| CI/CD | GitHub Actions : lint, tests, build, scan Trivy, push dans GHCR. GitLab CI *(à venir)* |
| Sécurité | Trivy (scan des images) |
| Infrastructure | Terraform, Kubernetes avec kind, Helm *(à venir)* |
| Monitoring | Prometheus, Grafana, alerting *(à venir)* |

## Démarrage rapide

```bash
cp .env.example .env
docker compose up -d --build
curl localhost:8000/health
```

Documentation interactive de l'API : http://localhost:8000/docs

## Endpoints

| Méthode | Route | Rôle |
|---|---|---|
| GET | `/health` | Liveness : le processus répond |
| GET | `/ready` | Readiness : Redis est joignable |
| GET | `/metrics` | Métriques Prometheus |
| GET | `/version` | Version déployée |
| GET, POST | `/tasks` | Lister, créer une tâche |
| GET, DELETE | `/tasks/{id}` | Lire, supprimer une tâche |
| PATCH | `/tasks/{id}/done` | Marquer une tâche comme faite |

## Commandes utiles

```bash
make test     # lint + tests
make up       # lancer la stack Docker Compose
make scan     # scanner l'image avec Trivy
make down     # arrêter la stack
```

Le guide pas à pas est dans [docs/GUIDE.md](docs/GUIDE.md).
