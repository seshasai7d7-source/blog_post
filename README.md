# Blog API

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/) [![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/) [![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/) [![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](https://www.python.org/)

A production-minded REST API for creating, publishing, searching, updating, and deleting blog posts. Built with FastAPI, SQLAlchemy, PostgreSQL, and Alembic, with Pydantic validation and isolated pytest coverage.

**Live in minutes:** launch the API, open Swagger UI, and execute real requests against PostgreSQL or a fully isolated SQLite test database.

[Swagger UI](http://127.0.0.1:8000/docs) · [Endpoint reference](#api-reference) · [Portfolio](https://kollaseshasai.vercel.app/) · [GitHub profile](https://github.com/seshasai7d7-source)

## What it delivers

- Complete post lifecycle: create, retrieve, list, partially update, and delete.
- Composable discovery: combine tag, author, date range, sorting, and pagination filters.
- Strong request contracts: Pydantic validates payloads and FastAPI returns clear HTTP errors.
- Production-minded persistence: SQLAlchemy models, PostgreSQL sessions, and Alembic migrations.
- Migration-safe evolution: startup and migration workflows preserve existing post data.
- Fast, database-independent tests: pytest runs against an isolated in-memory SQLite database.

## Stack

| Area | Technology |
| --- | --- |
| API framework | FastAPI |
| Data validation | Pydantic |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Testing | pytest, FastAPI TestClient, SQLite |

## Quick start

### 1. Create and configure the environment

On Windows, create a virtual environment and install dependencies:

```powershell
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create PostgreSQL database `blog_api`:

```sql
CREATE DATABASE blog_api;
```

Copy `.env.example` to `.env`, then set the connection URL:

```dotenv
DATABASE_URL=postgresql+psycopg://postgres@localhost:5432/blog_api
```

Process environment variables override values in `.env`. Never commit credentials.

### 2. Apply migrations and start the API

```powershell
.\venv\Scripts\python.exe -m alembic upgrade head
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) to explore and run every endpoint interactively.

## Try it

Create a post:

```http
POST /posts/
Content-Type: application/json

{
  "title": "Building a FastAPI service",
  "body": "A clean API with validated requests and persistent storage.",
  "author": "Alex",
  "tags": ["python", "fastapi"]
}
```

Search posts with multiple filters:

```text
GET /posts/?tag=python&author=Alex&sort=newest&limit=10
```

Update only the fields that changed:

```http
PATCH /posts/1
Content-Type: application/json

{
  "title": "Building a production-ready FastAPI service"
}
```

## API reference

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/posts/` | Create a post. |
| `GET` | `/posts/` | List posts with pagination, combined filters, date ranges, and sorting. |
| `GET` | `/posts/{post_id}` | Retrieve one post. |
| `PATCH` | `/posts/{post_id}` | Partially update one or more fields. |
| `DELETE` | `/posts/{post_id}` | Delete a post. |

Supported list parameters:

| Parameter | Behavior |
| --- | --- |
| `skip` | Zero-based pagination offset. |
| `limit` | Page size from 1 to 100. |
| `tag` | Filter by tag. |
| `author` | Filter by author. |
| `created_after` / `created_before` | Filter posts by date boundaries. |
| `sort` | `newest` or `oldest`; newest is the default. |

Example combining filters:

```text
/posts/?tag=python&author=Alex&created_after=2026-01-01T00:00:00&created_before=2026-12-31T23:59:59&sort=oldest&skip=0&limit=20
```

## Testing

The suite uses an isolated in-memory SQLite database, so it does not require PostgreSQL or network access:

```powershell
.\venv\Scripts\python.exe -m pytest
```

Coverage includes CRUD behavior, validation, pagination limits, combined filters, sorting, date-range checks, missing resources, and partial updates.

## Architecture

```text
app/
├── main.py          # FastAPI application lifecycle
├── database.py      # SQLAlchemy engine and session management
├── models.py        # Blog post persistence model
├── schemas.py       # Request and response contracts
├── crud.py          # Database operations
└── routers/posts.py # REST endpoints

migrations/          # Alembic schema history
tests/               # Isolated API integration tests
```

## Configuration

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy connection URL for PostgreSQL or another configured database. |

If PostgreSQL requires a password, URL-encode reserved characters before placing the connection string in `.env`.
