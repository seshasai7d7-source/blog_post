# Blog API | FastAPI and PostgreSQL

A Python REST API for publishing posts and filtering them by author, tag, or date. SQLAlchemy handles persistence, Alembic manages schema changes, and pytest uses isolated SQLite databases.

[Endpoint reference](#endpoints) · [Tests](#tests) · [Portfolio](https://kollaseshasai.vercel.app/) · [GitHub profile](https://github.com/seshasai7d7-source)

## Try a publishing workflow

After [local setup](#setup-on-windows), open [Swagger UI](http://127.0.0.1:8000/docs). Create a post with `POST /posts/` using this JSON.

~~~json
{"title":"Testing FastAPI","body":"Start with an isolated database.","author":"Alex","tags":["python"]}
~~~

Find it with `GET /posts/?author=Alex&tag=python&sort=newest&limit=10`. Use the returned ID with `PATCH /posts/{post_id}` to change only the title.

## Setup on Windows

Create and install into a virtual environment:

```powershell
py -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Activation is optional. To run the app without activating the environment:

```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

If PowerShell activation is preferred but blocked by the current execution policy, allow scripts only for the current PowerShell process and activate:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

The app reads `DATABASE_URL` from a root-level `.env` file when it starts. Copy `.env.example` to `.env` and update the URL for your PostgreSQL server. Values already set in the process environment take precedence over `.env`.

After creating the database and setting `.env`, apply the database schema (this also upgrades the existing `content` column to `body` without discarding post data):

```powershell
.\venv\Scripts\python.exe -m alembic upgrade head
```

Run migrations before starting the application:

```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

## PostgreSQL setup

Install PostgreSQL and create a database for the API:

```sql
CREATE DATABASE blog_api;
```

Set `DATABASE_URL` in `.env`, replacing the username, host, and port with the values for your PostgreSQL server:

```dotenv
DATABASE_URL=postgresql+psycopg://postgres@localhost:5432/blog_api
```

If your PostgreSQL server requires a password, add it to the URL in your local `.env` file, URL-encoding reserved characters as needed. `.env` is ignored by Git; do not commit database credentials. Start the API using the command above. The tables are created automatically on startup.

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/posts/` | Create a post (`title`, `body`, `author`, optional `tags`) |
| `GET` | `/posts/` | List posts; supports `skip`/`limit`, `tag`, `author`, `created_after`, `created_before`, and `sort=newest` or `sort=oldest` |
| `GET` | `/posts/{post_id}` | Get a post |
| `PATCH` | `/posts/{post_id}` | Update one or more post fields |
| `DELETE` | `/posts/{post_id}` | Delete a post |

List filters can be combined, for example:

```text
/posts/?tag=python&author=Alex&created_after=2026-01-01T00:00:00&created_before=2026-12-31T23:59:59&sort=newest&skip=0&limit=20
```

Interactive API documentation is available at `/docs`.

## Tests

Tests use an isolated in-memory SQLite database and do not require a running PostgreSQL server.

```powershell
.\venv\Scripts\python.exe -m pytest
```
