<p align="right">
  <b>English</b> | <a href="README.es.md">Español</a>
</p>

# Pokédex Full-Stack Web Application

A full-stack Pokédex built with **FastAPI** and **SvelteKit**. It lets users browse and search Pokémon, view their base stats and full evolution chains (pre-evolutions and evolutions), check moves grouped by learn method (level-up, TM/machine and egg), look up types and their weaknesses, explore generations, and build Pokémon teams that are validated against a selected generation: up to 6 members per team, up to 4 moves per member, and only Pokémon and moves available in that generation.

**Implemented features:** paginated Pokémon and move lists with search by partial name and type · Pokémon detail (stats, abilities, height/weight, types with weaknesses, evolution chain, level/machine/egg moves) · move detail with the Pokémon that learn it · types and weaknesses · generations · team management (create, rename, delete, add/edit/remove members, assign moves) with per-generation validation · automatic database seeding from CSV files · interactive OpenAPI docs.

**Technologies used:**

| Layer | Stack |
| --- | --- |
| Backend | Python 3.13, FastAPI (`fastapi[standard]`, Uvicorn), SQLModel (SQLAlchemy + Pydantic), SQLite |
| Testing | Pytest, pytest-mock, coverage.py, golden (contract) snapshots |
| Frontend | SvelteKit 2, Svelte 5, Vite 6, JavaScript, TypeScript (`svelte-check`), CSS |
| Tooling | pipenv, npm, [Bruno](https://www.usebruno.com/) API collection (`backend/bruno/`) |

## Background

This project started as a university assignment at **FIUBA** (Facultad de Ingeniería, Universidad de Buenos Aires) for the subject **Introduction to Software Development**.

In this repository I reworked the original submission to bring it closer to a production-ready standard:

- **Full migration to English** of the code, architecture, database schema, API contracts and UI, while keeping the Pokémon domain data (names, descriptions, etc.) in Spanish.
- **Refactored the backend into a clean, modular architecture**: a `core/` package with an *app factory* (`create_app`), a *lifespan* handler that initializes and seeds the database, and environment-based configuration; plus a data access layer split by domain into *mixins* under `database/queries/` (Pokémon, moves, types, generations, teams, members) composed into a single `Database` repository.
- **Consolidated Pydantic schemas through inheritance** (`schemas/`) and cleaned up the ORM models (`models/`), removing duplication and fixing referential integrity constraints.
- **Centralized API communication in SvelteKit** (base URL in `lib/api.js`), propagated HTTP errors to the UI from load functions and form actions, and removed dead code (e.g. the unused "Who's That Pokémon" feature).
- **Built an automated test suite** with `pytest`, covering unit, data-layer, route, integration and contract (*golden*) tests, with coverage above 80% (97% on `core/`, `database/`, `routes/`, `schemas/` and `models/` in the latest report).
- **Fixed functional bugs** found along the way: atomic team creation, consistent 404 responses for missing Pokémon, search input validation, and enforcement of team rules (generation, member and move limits).

## Development Methodology (Multi-Agent Workflow with Antigravity)

To carry out the end-to-end refactoring and stabilization without introducing silent regressions, I designed a structured workflow in **Antigravity IDE** orchestrating three specialized agents under strict governance rules:

- **Architect / Planner:** Audited the entire codebase upfront to produce atomic, phased execution blueprints (`REFACTOR_PLAN.md` for structural Phases 0–5, followed by `BUGFIX_PLAN.md` after a post-refactor audit for Phases 6–8).
- **Programmer:** Scoped strictly to production source code (`backend/` and `frontend/src/`), explicitly prohibited from writing or modifying test files to prevent self-validating bias.
- **Tester / QA:** Sole owner of the test suite (`tests/`), assertion synchronization, and verification logs (`TEST_REPORT.md`), with read-only access to production code.

#### Quality & Governance Guardrails

- **Strict File Ownership:** Workspace-level rules (`.agent/rules/`) enforced clear boundaries on which files each role could create, edit, or delete.
- **Contract Protection (Golden Snapshots):** Prior to any structural changes, JSON snapshots of core endpoints were recorded (Phase 0). This verified that backend modularization (Phase 2) and schema consolidation (Phase 3) preserved exact API behavior before executing the full English contract migration (Phase 4).
- **Anti-Loop Circuit Breaker:** A hard cap of **3 fix-and-retest iterations** per phase (`Attempt: X/3`) prevented infinite agent loops and escalated unresolved issues for human review.
- **Gated Incremental Commits:** Each phase was committed independently only after passing backend tests (`pytest`), frontend static type checking (`svelte-check`), and production builds (`vite build`), concluding with **110 passing tests** and **97% backend code coverage**.

## Screenshots

### Home
![Home page with navigation to Pokémon, moves, types, generations and teams](screenshots/home.png)

### Pokémon detail
![Pokémon detail page with stats, types, evolution chain and moves](screenshots/pokemon-detail.png)

### Team builder
![Team builder page with members and their moves](screenshots/teams.png)

### Backend

All backend commands must be run from the `backend/` directory.

1. Install dependencies (add `--dev` to also install the test tooling):

   ```bash
   cd backend
   pipenv install --dev
   ```

2. *(Optional)* Configure environment variables:

   | Variable | Default | Description |
   | --- | --- | --- |
   | `POKEDEX_DB_PATH` | `backend/database.db` | Path to the SQLite database file. |
   | `POKEDEX_RESET_DB` | `false` | If `true`, drops and recreates all tables on startup (data is re-seeded from CSV). |
   | `POKEDEX_CORS_ORIGINS` | `*` | Comma-separated list of allowed CORS origins. |
   | `POKEDEX_DB_ECHO` | `false` | If `true`, logs the SQL statements executed by SQLAlchemy. |

   Example:

   ```bash
   export POKEDEX_CORS_ORIGINS="http://localhost:5173"
   export POKEDEX_RESET_DB=true
   ```

3. Start the server:

   ```bash
   pipenv run uvicorn main:app --reload
   ```

   On the first startup, the database is created and automatically seeded from the CSV files in `backend/data/`.

   - API: http://localhost:8000
   - Interactive docs (Swagger UI): http://localhost:8000/docs

4. *(Optional)* Run the tests:

   ```bash
   pipenv run pytest
   # with coverage
   pipenv run coverage run -m pytest && pipenv run coverage report
   ```

#### API endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/pokemon` | List Pokémon (paginated with `offset`/`limit`; filters `partial_name`, `type_id`). |
| `GET` | `/pokemon/{id}` | Pokémon detail. |
| `GET` | `/moves` | List moves (paginated; filters `partial_name`, `type_id`). |
| `GET` | `/moves/{id}` | Move detail, including the Pokémon that learn it. |
| `GET` | `/types/` | Types with their weaknesses. |
| `GET` | `/generations` | Available generations. |
| `GET` / `POST` | `/teams/` | List (filters `id`, `name`) / create teams. |
| `GET` / `PUT` / `DELETE` | `/teams/{id}` | Get / update / delete a team. |
| `POST` | `/teams/{team_id}/members/` | Add a member to a team. |
| `PUT` / `DELETE` | `/teams/{team_id}/members/{member_id}/` | Update (nickname, moves) / remove a member. |
| `POST` | `/teams/{team_id}/members/{member_id}/moves` | Assign a move to a member. |

### Frontend

1. Install dependencies:

   ```bash
   cd frontend
   npm install
   ```

2. Start the development server:

   ```bash
   npm run dev
   ```

   - App: http://localhost:5173

## Acknowledgments

I would like to thank Professors Federico Esteban, Daniela Riego and Juan Ignacio Kristal and my teammates for the original project, Adar Menin Ruiz and Uri Buchmann.