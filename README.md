# Mini Issue Tracker API

Mini Issue Tracker API is a production-quality FastAPI backend for a lightweight Jira/Linear-style issue tracker. It includes JWT authentication, PostgreSQL persistence, project membership permissions, issue lifecycle management, soft archive behavior, append-only activity history, and async pytest coverage.

## Features

- User registration and login with JWT bearer authentication
- Project ownership and member-based authorization
- Issue creation, retrieval, filtering, sorting, updating, and soft archive
- Append-only activity logging for title, description, status, priority, and assignee changes
- Pagination for project, issue, and activity listings
- Consistent structured JSON error responses
- OpenAPI documentation for Swagger UI and ReDoc
- PostgreSQL persistence with Tortoise ORM and Aerich migrations
- Docker and Docker Compose support
- Async pytest coverage for auth, permissions, projects, issues, pagination, sorting, archive behavior, and activity logs

## Tech Stack

- Python 3.11+
- FastAPI
- PostgreSQL
- Tortoise ORM
- Aerich
- Pydantic v2
- python-jose
- bcrypt
- uv
- pytest / pytest-asyncio

## Project Structure

```text
issue-tracker/
|- app/
|  |- core/
|  |- models/
|  |- routers/
|  |- schemas/
|  |- services/
|  |- utils/
|  |- config.py
|  |- database.py
|  `- main.py
|- migrations/
|- tests/
|- .dockerignore
|- .env.example
|- .gitignore
|- aerich.ini
|- docker-compose.yml
|- Dockerfile
|- pyproject.toml
|- README.md
`- uv.lock
```

## Environment Setup

Create a local `.env` file from the example:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Update the placeholder values in `.env`. Do not commit `.env`.

Required variables:

```env
POSTGRES_DB=issue_tracker
POSTGRES_USER=issue_tracker_user
POSTGRES_PASSWORD=replace-with-a-local-development-password
DATABASE_URL=postgres://issue_tracker_user:replace-with-a-local-development-password@localhost:5432/issue_tracker
DOCKER_DATABASE_URL=postgres://issue_tracker_user:replace-with-a-local-development-password@db:5432/issue_tracker
TEST_DATABASE_URL=postgres://issue_tracker_user:replace-with-a-local-development-password@localhost:5432/issue_tracker_test
SECRET_KEY=replace-with-a-random-secret-key-at-least-32-characters
ACCESS_TOKEN_EXPIRE_MINUTES=60
ALGORITHM=HS256
```

If a password contains URL-reserved characters, URL-encode it in `DATABASE_URL` and `DOCKER_DATABASE_URL`. For example, `@` becomes `%40`.

## Local Development

Install dependencies:

```bash
uv sync --extra dev --python 3.11
```

Create the PostgreSQL databases:

```bash
createdb issue_tracker
createdb issue_tracker_test
```

Apply migrations:

```bash
uv run aerich upgrade
```

Start the API:

```bash
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

API documentation:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Docker

Create `.env` from `.env.example` and replace the placeholder values first. Then start the full stack:

```bash
docker compose up --build
```

For older Docker Compose installations:

```bash
docker-compose up --build
```

This starts:

- PostgreSQL on `localhost:5432`
- FastAPI on `http://localhost:8000`

The API container runs Aerich migrations before starting Uvicorn.

## Authentication Flow

1. Register a user with `POST /auth/register`.
2. Login with `POST /auth/login`.
3. Copy the returned `access_token`.
4. In Swagger UI, click `Authorize` and paste the token value.
5. Swagger sends requests with `Authorization: Bearer <token>`.

## API Overview

### Authentication

- `POST /auth/register`
- `POST /auth/login`

### Users

- `GET /users/me`

### Projects

- `POST /projects`
- `GET /projects`
- `GET /projects/{id}`
- `POST /projects/{id}/members`
- `DELETE /projects/{id}/members/{uid}`

### Issues

- `POST /projects/{id}/issues`
- `GET /projects/{id}/issues`
- `GET /projects/{id}/issues/{iid}`
- `PATCH /projects/{id}/issues/{iid}`
- `DELETE /projects/{id}/issues/{iid}`

### Activity

- `GET /projects/{id}/issues/{iid}/activity`

## Status Codes

- `200 OK` for successful reads, updates, login, deletions, and membership removal
- `201 Created` for user, project, issue, and project membership creation
- `401 Unauthorized` for missing or invalid authentication
- `403 Forbidden` for authenticated users without required permissions
- `404 Not Found` for missing projects, users, issues, or archived issue reads
- `409 Conflict` for duplicate email or username registration
- `422 Unprocessable Entity` for validation errors

## Testing

Run the full async test suite:

```bash
uv run pytest
```

The tests use `TEST_DATABASE_URL` when it is set. They cover authentication, authorization, project membership, issue filtering/sorting/pagination, soft archive behavior, and activity logging.

## Migrations

Apply existing migrations:

```bash
uv run aerich upgrade
```

Create a new migration after model changes:

```bash
uv run aerich migrate
```

Downgrade the most recent migration:

```bash
uv run aerich downgrade
```

## Security Notes

- `.env`, virtual environments, caches, local database files, and logs are ignored by Git.
- `.env.example` contains placeholders only.
- Set a strong `SECRET_KEY` before running outside local development.
- Archived issues are excluded from normal reads and lists.
- Activity rows are append-only and are not updated or deleted by application logic.
