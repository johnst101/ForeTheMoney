# ForeTheMoney
A golf pool web app where players select 6 golfers from weekly tiers and compete by accumulating real PGA Tour earnings throughout the season.

## Overview
<!-- Briefly explain the app's purpose, target users, and core game loop in 3-5 sentences. -->

## Features
<!-- List key product capabilities (for example: weekly picks, tier validation, leaderboard tracking, season totals). -->

## Tech Stack
<!-- Summarize major technologies used by layer: backend framework, ORM, database, migrations, and any planned frontend stack. -->

## Project Structure
<!-- Add a short tree or bullets describing the most important folders and what each one owns. -->

## Getting Started
<!-- Explain prerequisites (Python version, PostgreSQL, etc.) and how to clone/open the project. -->

## Backend Setup
Docker is not required for local development. Install Python and PostgreSQL, or
use a separate PostgreSQL development database, then from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

If you don't already have a `.env` file, copy `.env.example` to `.env`.
Set `DATABASE_URL_LOCAL` in `.env` to your development database and keep
`DB_TARGET=LOCAL`. Never point development at a production database. Once the
database is available, run `cd backend && alembic upgrade head` to apply
migrations. A registered user is needed to test login; users can be created
with the registration endpoint in the API docs.

Use `postgresql+psycopg2://` for the database URL selected by `DB_TARGET`
(for example, `DATABASE_URL_DEV` when `DB_TARGET=DEV`). A plain `postgresql://`
URL may select psycopg 3 and fail with `No module named 'psycopg'`; the
requirements install psycopg2 instead.

## Running the App
With the virtual environment active, from the `backend` directory run:

```bash
uvicorn app.main:app --reload
```

Open [the login page](http://localhost:8000/login) or the
[API docs](http://localhost:8000/docs). FastAPI serves the plain HTML, CSS and
JavaScript and the API from the same origin. Set `APP_ORIGIN` in `.env` to the
exact browser origin (the default is `http://localhost:8000`) for login,
logout, and profile update requests. The `127.0.0.1` address printed by Uvicorn is a different
origin from `localhost`; opening it with the default configuration causes a
403 on login. Use the `localhost` link above, or set `APP_ORIGIN` to
`http://127.0.0.1:8000` and restart the server. Python changes restart the
server; refresh the browser after editing HTML, CSS or JavaScript. Account and
pool placeholders are not all implemented yet.

The deployment image also includes the frontend. Build it from the repository
root with `docker build -f backend/Dockerfile .`, or use the existing compose
configuration with `docker compose up --build` and open
`http://localhost:8000/login`. Both local Uvicorn and Compose use this origin by
default.

## Database
<!-- Document connection details, migration workflow, and any seed/init strategy for local development. -->

## API Notes
The account page is at `/account`. The existing account JSON endpoint moved
from `/account/` to `/api/account/`; update clients that use the old URL.
Authentication endpoints remain under `/auth`. New account passwords must be
10 to 64 characters with no other character requirements; no accounts predate
this rule.
The account form saves the complete email, first name, and last name profile
through `/auth/session/update`, using the browser session cookie. Successful
saves refresh the displayed profile; failed saves keep edits visible with an
error message. `/auth/update` remains the bearer-token endpoint for API clients.

## Testing
Install the test dependencies and the test browser once, from the repository root
with the virtual environment active:

```bash
pip install -r backend/requirements-dev.txt
playwright install chromium
```

Run backend tests with `cd backend && ../.venv/bin/python -m pytest`. This
includes the end-to-end sign-in and session tests in
`backend/tests/test_e2e.py`, which start their own server with a temporary
SQLite database (PostgreSQL and a running app are not needed). They are reported
as skipped if Playwright is not installed.
Run frontend regression tests from the repository root with
`node --test frontend/tests/*.test.js`.

## Color palette

The Modern Clubhouse palette uses these shared color roles:

| Role | Color | Suggested use |
| --- | --- | --- |
| Green | `#165B33` | Primary actions and brand elements |
| Gold | `#F4B400` | Payouts and highlights |
| Coral | `#FF5A36` | Highlights and alerts |
| Cream | `#F9F8F3` | Page backgrounds |
| White | `#FFFFFF` | Card surfaces |
| Charcoal | `#1C2520` | Primary text |
| Slate | `#66736B` | Secondary text and input borders |

Use at least 4.5:1 contrast for normal-sized text. White on green is 8.14:1;
charcoal on gold is 8.52:1, and charcoal on coral is 5.07:1. Avoid white text
on gold or coral. Slate was darkened from the original `#6E7A73` to achieve
4.97:1 against white. Check each new foreground/background combination, retain
visible keyboard focus, and don't use color alone to convey meaning.

## Configuration

The application relies on environment variables for runtime configuration. The current contract is:

- `APP_ENV` — identifies the runtime environment (`local`, `stage`, or `prod`)
- `DATABASE_URL` — the database connection string for the active environment; use the PostgreSQL URL format expected by the installed driver, currently `postgresql+psycopg2://...`
- `SECRET_KEY` — JWT signing key used for authentication
- `ALGORITHM` — the JWT algorithm used to sign tokens
- `ACCESS_TOKEN_EXPIRE_DAYS` — lifetime of JWT access tokens in days
- `APP_ORIGIN` — exact browser origin allowed for session login, logout, and profile updates

For local development, copy `.env.example` to `.env` and set your values there.

For AWS deployment, the preferred pattern is to store these values in AWS Systems Manager Parameter Store under the project namespace:

- `/forethemoney/stage/DATABASE_URL`
- `/forethemoney/stage/SECRET_KEY`
- `/forethemoney/stage/ALGORITHM`
- `/forethemoney/stage/ACCESS_TOKEN_EXPIRE_DAYS`
- `/forethemoney/stage/APP_ORIGIN`
- `/forethemoney/prod/DATABASE_URL`
- `/forethemoney/prod/SECRET_KEY`
- `/forethemoney/prod/ALGORITHM`
- `/forethemoney/prod/ACCESS_TOKEN_EXPIRE_DAYS`
- `/forethemoney/prod/APP_ORIGIN`

This keeps secrets out of source control and makes the app environment-aware without changing the runtime contract.

## Roadmap
<!-- Capture near-term and long-term planned features to show project direction. -->

## Contributing
<!-- Outline contribution workflow (branching, PR expectations, code style, and review process). -->

## License
<!-- State the project license and point to the LICENSE file. -->
