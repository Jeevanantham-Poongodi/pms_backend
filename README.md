# PMS Backend

The API for the Pharmacy Management System: FastAPI on Python 3.12, talking to Supabase
PostgreSQL with psycopg 3. Schema changes are Alembic migrations.

This is a clean starting point: it boots, verifies Supabase sign-in tokens and answers a health
check. Features are built with Spec Kit (see [docs/speckit-guide.md](../docs/speckit-guide.md) in
the root repository).

## Setup

```bash
python -m venv venv
# Windows: venv\Scripts\Activate.ps1    macOS/Linux: source venv/bin/activate
pip install -r requirements-dev.txt
```

Create `.env` (git-ignored; [.env.example](.env.example) lists the keys):

| Variable | What it is |
| --- | --- |
| `SUPABASE_URL` | Supabase project URL |
| `DATABASE_URL` | Postgres connection string (Supabase → Connect → Session pooler) |
| `SUPABASE_JWT_MODE` | `jwks` for projects with signing keys (the default), else `secret` |
| `SUPABASE_JWT_SECRET` | Only for `secret` mode |
| `CORS_ORIGINS` | Browser origins allowed to call the API, e.g. `http://localhost:5173` |

## Running

```bash
uvicorn main:app --reload        # http://localhost:8000
```

- `GET /api/v1/health`: API and database status
- Interactive API docs: http://localhost:8000/docs

Errors always look like `{"error": {"code", "message", "details", "request_id"}}`.

## Database migrations

```bash
alembic revision --autogenerate -m "..."   # after adding a model to app/models.py
alembic upgrade head                        # apply
alembic current                             # where the database is
```

Autogenerate does not add row-level security, grants or policies; add them to each new revision
by hand (the template reminds you). Never change the schema in the Supabase dashboard.

## Code layout

```
app/
├── api/v1/          routes.py (health), schemas.py
├── core/            config, auth (token verification), db (pool + per-user transaction),
│                    errors (error envelope), logging (request ID)
└── models.py        table definitions for Alembic
alembic/             migrations
scripts/migrate.py   applies raw SQL files from supabase/migrations/
tests/               pytest
```

## Tests

```bash
pytest
ruff check . && ruff format --check .
```

## Docker and deployment

`docker compose up --build` runs the API with `.env`. The GitHub workflow in
[.github/workflows/deploy.yml](.github/workflows/deploy.yml) builds the image and deploys it to
EC2 on every push to `main`.
