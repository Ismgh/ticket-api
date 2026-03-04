# Ticket Management API

A RESTful API for managing support tickets, built with **FastAPI**, **SQLAlchemy** (SQLite in-memory), and **Pydantic**.

---

## Tech Stack

| Layer | Library |
|---|---|
| Framework | FastAPI 0.115 |
| ORM | SQLAlchemy 2.0 |
| Database | SQLite (in-memory) |
| Validation | Pydantic v2 |
| Server | Uvicorn |
| Tests | Pytest + pytest-cov |
| Linting | Ruff |

---

## Project Structure

```
ticket-api/
├── app/
│   ├── main.py          # App entrypoint & router registration
│   ├── database.py      # SQLAlchemy engine & session setup
│   ├── models.py        # ORM model (Ticket table)
│   ├── schemas.py       # Pydantic schemas & TicketStatus enum
│   ├── crud.py          # Data access layer (pure DB operations)
│   └── routers/
│       └── tickets.py   # HTTP route handlers
├── tests/
│   ├── conftest.py      # Pytest fixtures (test DB, TestClient)
│   └── test_tickets.py  # Full endpoint test suite
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── pyproject.toml       # Ruff & pytest configuration
└── requirements.txt
```

---

## Getting Started : en local vs en Docker

Tu peux lancer l’API et les commandes de dev **en local** (avec Python et Make sur ta machine) ou **en Docker** (tout dans un conteneur). Le tableau ci‑dessous résume les commandes dans les deux cas.

| Action | En local | En Docker |
|--------|----------|-----------|
| **Lister les commandes** | `make help` | `docker-compose run --rm api make help` |
| **Installer les deps** | `make install` | *(déjà fait dans l’image)* |
| **Lancer l’API** | `make run` | `docker-compose up` |
| **Tests + couverture** | `make test` | `docker-compose run --rm api make test` |
| **Linter** | `make lint` | `docker-compose run --rm api make lint` |
| **Format / auto-fix** | `make format` | `docker-compose run --rm api make format` |

L’API est alors disponible sur **http://localhost:8000** (docs : `/docs`, ReDoc : `/redoc`).

---

### En local

**Prérequis :** Python 3.10+, pip, Make (souvent déjà installé sur Linux/macOS).

```bash
# 1. Installer les dépendances
make install

# 2. Lancer l’API (avec rechargement à chaud)
make run
```

Pour les tests et le lint, exécute directement sur ta machine :

```bash
make test    # tests + rapport de couverture (échec si < 80 %)
make lint    # vérifier le code avec Ruff
make format  # corriger automatiquement avec Ruff
```

---

### En Docker

**Prérequis :** Docker et Docker Compose.

```bash
# Démarrer l’API (build si besoin)
docker-compose up --build

# Arrêter
docker-compose down
```

L’image contient **Make** : tu peux lancer les mêmes cibles qu’en local en exécutant une commande dans le conteneur.

**Dans un conteneur dédié (recommandé pour test/lint)** — une fois l’image buildée :

```bash
# Tests + couverture (échec si couverture < 80 %)
docker-compose run --rm api make test

# Linter
docker-compose run --rm api make lint

# Auto-fix du code
docker-compose run --rm api make format
```

**Ou en se connectant à un conteneur déjà lancé** (si l’API tourne avec `docker-compose up`) :

```bash


# Ouvrir un shell dans le conteneur
docker-compose exec  api bash

# Puis à l’intérieur :
make test
make lint
make format
exit
```

`--rm` supprime le conteneur après la commande ; sans `--rm`, le conteneur reste pour inspection.

---

## Résumé des commandes Make

| Commande | Description |
|----------|-------------|
| `make help` | Affiche les commandes disponibles |
| `make install` | Installe les dépendances (`pip install -r requirements.txt`) |
| `make run` | Démarre l’API (uvicorn avec reload) |
| `make test` | Lance pytest avec couverture (term-missing, fail si < 80 %) |
| `make lint` | Vérifie le code avec Ruff |
| `make format` | Corrige le code avec Ruff (`ruff check --fix`) |

---

## API Endpoints

| Method | URL | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `POST` | `/tickets/` | Create a new ticket |
| `GET` | `/tickets/` | List all tickets |
| `GET` | `/tickets/{id}` | Get a ticket by ID |
| `PUT` | `/tickets/{id}` | Update a ticket |
| `PATCH` | `/tickets/{id}/close` | Close a ticket |

### Ticket model

```json
{
  "id": 1,
  "title": "Login page broken",
  "description": "The login page returns a 500 error on submit.",
  "status": "open",
  "created_at": "2026-03-04T10:00:00Z"
}
```

### Status values

| Value | Meaning |
|---|---|
| `open` | Newly created, awaiting action |
| `stalled` | Blocked or waiting for more info |
| `closed` | Resolved, no further action needed |

### Example: Create a ticket

```bash
curl -X POST http://localhost:8000/tickets/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Login page broken", "description": "500 error on submit."}'
```

### Example: Close a ticket

```bash
curl -X PATCH http://localhost:8000/tickets/1/close
```

### Error handling

| Status | Situation |
|---|---|
| `404 Not Found` | Ticket ID does not exist |
| `409 Conflict` | Closing a ticket that is already closed |
| `422 Unprocessable Entity` | Invalid or missing fields |


