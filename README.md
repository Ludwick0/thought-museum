# Thought Museum

Thought Museum is a Python application with a FastAPI backend and a React
TypeScript frontend for creating and preserving personal thoughts.

## Application structure

- `thought_museum/core/`: domain model, `ThoughtService`, and storage
  implementations.
- `thought_museum/api/`: FastAPI app, schemas, auth verification, and
  dependency injection.
- `thought_museum/cli.py`: command-line interface.
- `thought_museum/ui/`: interactive terminal interface.
- `supabase/migrations/`: PostgreSQL schema and row-level security policies.
- `frontend/`: React and TypeScript web application.
- `tests/`: unit and API tests plus an opt-in Supabase integration test.

## Local JSON application

Create a virtual environment and install the project:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e .
```

Run the JSON-backed API:

```bash
uvicorn thought_museum.api:app --reload
```

The JSON backend is designed for a single process. It uses an in-process lock
for concurrent requests and atomically replaces the storage file.

Use the CLI:

```bash
thought create
thought list
thought open --open 1
thought edit --edit 1
thought delete --delete 1
```

Use the interactive terminal application:

```bash
python3 -m thought_museum.ui.interactive
```

## Supabase API

Apply the migration in `supabase/migrations` to your Supabase project. The
migration creates the `thoughts` table, ownership constraints, indexes, and
row-level security policies for authenticated users.

In the Supabase dashboard, open **SQL Editor**, paste the contents of
`supabase/migrations/20261226120000_create_thoughts.sql`, and run it against
the project selected by `SUPABASE_URL`. A `404` from `/rest/v1/thoughts`
usually means this migration has not been applied or the project's API schema
cache has not refreshed.

Configure the backend:

```bash
export SUPABASE_URL=https://your-project.supabase.co
export SUPABASE_ANON_KEY=your-anon-key
export CORS_ORIGINS=http://localhost:5173
```

Run the authenticated Supabase-backed API:

```bash
uvicorn thought_museum.api.supabase_app:app --env-file .env --reload
```

The API verifies Supabase access tokens through the Supabase Auth `/user`
endpoint. Every storage operation uses the authenticated user ID and the
PostgreSQL policies enforce ownership independently of the application.

For a real isolation test, create two Supabase test users and configure:

```bash
cp .env.example .env
```

Edit `.env` and set `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and the two test
user credentials. Create both users in Supabase **Authentication > Users** and
confirm their email addresses. In **Authentication > Providers > Email**, enable
email/password sign-in and, if email confirmation is enabled, confirm both test
users. Pytest automatically loads `.env` for the integration test:

```bash
python3 -m pytest tests/test_supabase_integration.py -m integration
```

The test is skipped when these variables are not configured.

## React frontend

Install Node dependencies and start the frontend:

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Set `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, and `VITE_API_URL` in
`frontend/.env`. Use the same Supabase project URL and anon key as root `.env`,
and keep `VITE_API_URL=http://localhost:8000`. Restart Vite after changing
frontend environment variables. The frontend supports sign-up, sign-in,
password reset email, sign-out, and authenticated thought CRUD.

## Tests

Run the Python suite:

```bash
python3 -m pytest
```

The suite covers validation, timestamp parsing, atomic JSON persistence,
concurrent ID allocation, ID renumbering, CLI behavior, API auth and errors,
and API CRUD.
