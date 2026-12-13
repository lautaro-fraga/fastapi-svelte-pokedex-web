# Test Report

## Baseline (Phase 0)

**Date:** 2026-12-11  
**Toolchain:** Python 3.13.18 (`pipenv`), Node v20.20.2 (`npm` 10.8.2)

### Commands & Results

- **V-BE** (`cd backend && pipenv run pytest -q --tb=short`): **46 passed, 6 failed**, 5 warnings (6.49s)
- **Golden Contract** (`cd backend && pipenv run pytest tests/golden -q`): **8 passed**, 5 warnings (6.48s)
- **V-FE** (`cd frontend && npm run check && npm run build`): **PASSED** (`svelte-check`: 0 errors, 0 warnings; `vite build` succeeded)
- **V-BOOT** (`cd backend && pipenv run uvicorn main:app --port 8000` + `curl -sf http://localhost:8000/pokemon/1`): **PASSED** (`V-BOOT OK`)

### Pre-existing Failures (Baseline)

These 6 failures are pre-existing in the untouched codebase and do not count against the circuit breaker in subsequent phases:

1. `tests/integration_e2e/test_mov_pok_gen.py::test_search_pokemon_by_partial_name_NOTMATCH`
   - Line 147: `assert response.status_code == 404` -> got `200 OK` (returns empty list `[]`)
2. `tests/integration_e2e/test_mov_pok_gen.py::test_search_pokemon_by_type_NOTMATCH`
   - Line 162: `assert response.status_code == 404` -> got `200 OK`
3. `tests/integration_e2e/test_mov_pok_gen.py::test_search_pokemon_by_TYPE_PARTIAL_NOTMATCH`
   - Line 177: `assert response.status_code == 404` -> got `200 OK`
4. `tests/integration_e2e/test_mov_pok_gen.py::test_get_pokemon_by_ID_MATCH`
   - Line 192: `assert (468 == 15)` (expected 15 machine moves for Pokémon ID 1, got 468)
5. `tests/integration_e2e/test_mov_pok_gen.py::test_get_pokemon_by_ID_NOTMATCH`
   - Line 205: `assert response.status_code == 404` -> got `200 OK`
6. `tests/test_dbequipos.py::TestDatabase::test_update_no_existente`
   - Line 119-120: `with pytest.raises(HTTPException, match="404: Equipo not found"):` raised `404: Generación no encontrada` instead (`database/database.py:752` checks generation before team)

---

## Phase 1 — Remove dead code ("Who's That Pokémon")

**Attempt:** 1/3  
**Status:** PASSED (0 new failures; matches baseline)

### Commands & Results

- **Grep leftover check** (`who'?s that|whos_that|/random|brillo|class="pokeball"`): **PASSED** (0 matches)
- **V-FE** (`cd frontend && npm run check && npm run build`): **PASSED** (`svelte-check`: 0 errors, 0 warnings; `vite build` succeeded; `/random` route and `/whos_that_pokemon.jpg` warning removed)
- **V-BE** (`cd backend && pipenv run pytest -q --tb=short`): **54 passed, 6 failed**, 5 warnings (12.47s) — exact same 6 pre-existing baseline failures
- **Golden Contract** (`cd backend && pipenv run pytest tests/golden -q`): **8 passed**, 5 warnings (5.46s)
- **V-BOOT** (`uvicorn main:app --port 8000` + `curl -sf http://localhost:8000/pokemon/1`): **PASSED** (`V-BOOT OK`)

---

## Phase 2 — Backend modularization

**Attempt:** 1/3  
**Status:** PASSED (0 new failures; matches baseline)

### Commands & Results

- **V-BE** (`cd backend && pipenv run pytest -q --tb=short`): **54 passed, 6 failed**, 5 warnings (11.75s) — exact same 6 pre-existing baseline failures
- **Golden Contract** (`cd backend && pipenv run pytest tests/golden -q`): **8 passed**, 5 warnings (5.89s)
- **V-FE** (`cd frontend && npm run check && npm run build`): **PASSED** (`svelte-check`: 0 errors, 0 warnings; `vite build` succeeded)
- **V-BOOT & CORS** (`uvicorn main:app --port 8000` + `curl -sf http://localhost:8000/pokemon/1` + `OPTIONS /pokemon` preflight): **PASSED** (`V-BOOT OK`, `access-control-allow-origin: http://x`)
- **No import side effects** (`python -c "import main"`): **PASSED** (`database.db` mtime unchanged)
- **`sys.path` check** (`grep -rn "sys.path" backend --include="*.py" --exclude-dir=tests`): **PASSED** (0 matches)

---

## Phase 3 — Model simplification

**Attempt:** 1/3  
**Status:** PASSED (0 new failures; matches baseline)

### Test Sync
- Updated `backend/tests/test_equipos.py` (`test_create_equipo`, `test_update_equipo`) to assert `TeamCreate` and `TeamUpdate` instead of `TeamWrite`.

### Commands & Results

- **V-BE** (`cd backend && pipenv run pytest -q --tb=short`): **54 passed, 6 failed**, 0 warnings (11.75s) — exact same 6 pre-existing baseline failures
- **Golden Contract** (`cd backend && pipenv run pytest tests/golden -q`): **8 passed**, 0 warnings (5.48s) — snapshots unchanged
- **V-FE** (`cd frontend && npm run check && npm run build`): **PASSED** (`svelte-check`: 0 errors, 0 warnings; `vite build` succeeded)
- **V-BOOT** (`uvicorn main:app --port 8000` + `curl -sf http://localhost:8000/pokemon/1`): **PASSED** (`V-BOOT OK`)
- **OpenAPI paths** (`sorted(app.openapi()['paths'])`): **PASSED** (matches Phase 2 output exactly)
- **Grep check** (`class Config|WithRelationships|basico|Simple_Pokemon`): **PASSED** (0 matches)

---

## Phase 4 — Translation and renaming to English

**Attempt:** 1/3  
**Status:** PASSED (0 new failures; matches baseline)

### Test Sync
- Renamed test files to English: `test_team_routes.py`, `test_team_queries.py`, `test_member_routes.py`, `test_member_queries.py`, `integration/test_pokemon_move_generation.py`, `mock_data.py`.
- Synced `conftest.py`, routes, queries, and integration tests to English paths, JSON fields, query params, and error messages.
- Re-keyed all 8 golden snapshots (`generations.json`, `move_230.json`, `moves_list.json`, `types.json`, `pokemon_1.json`, `pokemon_list.json`, `pokemon_search_bulba.json`, `team_flow.json`) and verified all values remained identical.

### Commands & Results

- **V-BE** (`cd backend && pipenv run pytest -q --tb=short`): **54 passed, 6 failed**, 0 warnings (12.02s) — exact same 6 pre-existing baseline failures
- **Golden Contract** (`cd backend && pipenv run pytest tests/golden -q`): **8 passed**, 0 warnings (6.06s)
- **V-FE** (`cd frontend && npm run check && npm run build`): **PASSED** (`svelte-check`: 0 errors, 0 warnings; `vite build` succeeded)
- **V-BOOT & 404 check** (`uvicorn main:app --port 8000` + `curl /pokemon/1` + `curl /teams/` + `curl /equipos/`): **PASSED** (`V-BOOT_OK`, `/teams/` 200, `/equipos/` 404)
- **Spanish leftovers grep** (`backend/` & `frontend/src/`): **PASSED** (0 matches)
- **Spanish/legacy filenames check** (`backend/` & `frontend/src/`): **PASSED** (0 matches)

---

## Phase 5 — Test audit and expansion (Tester)

**Attempt:** 1/3  
**Status:** PASSED (0 new failures; coverage gate **96% >= 80%**)

### New & Extended Test Suites
- **Unit (`tests/unit/`):**
  - `test_schemas.py`: `TeamCreate`/`TeamUpdate`, `MemberUpdate`, `Stats`, `MoveResponse.type` union (`NamedEntity` / `"NOT AVAILABLE"`), `TeamFilters` bounds, `PokemonDetail` defaults.
  - `test_config.py`: `Settings` defaults and env var parsing (`POKEDEX_DB_PATH`, `POKEDEX_DB_ECHO`, `POKEDEX_RESET_DB`, `POKEDEX_CORS_ORIGINS`).
  - `test_app_factory.py`: no import side effects, `create_app()` OpenAPI paths, CORS preflight, `lifespan` execution order.
- **Database & Seed (`tests/db/`, `tests/test_team_queries.py`, `tests/test_member_queries.py`):**
  - `test_pokemon_queries.py`: `list_pokemon`, `get_pokemon` (weaknesses, evolutions/pre-evolutions, machine/level/egg moves by method ID — F7 regression, unknown ID → `[]`), `search_pokemon`.
  - `test_move_queries.py`: `query_moves` pagination/filters, `get_move_detail` grouping, `MoveType` FK target `type.id` (F6 regression).
  - `test_type_generation_queries.py`: `list_types` with weaknesses, `list_generations` ordering, `get_generation` 404.
  - `test_team_queries.py` (extended): name/id filters, `member_count`, duplicate name 400, generation downgrade rejection for members/moves, `MemberMove` cleanup on delete.
  - `test_member_queries.py` (extended): slot reuse, later-generation Pokemon rejection, duplicate/later-generation moves, `moves=[]` clear, `moves=None` documented as `xfail`.
  - `test_seed.py`: `csv_loader` counts (1092 Pokémon, method IDs `{1, 2, 3, 4}`) and `Seeder.seed_if_needed()` idempotency.
- **Routes & Integration (`tests/routes/`, `tests/integration/`):**
  - `test_pokemon_routes.py`, `test_move_routes.py`, `test_generation_routes.py`, `test_type_routes.py`.
  - `test_team_flow.py`: full seeded E2E team lifecycle (create → 6 members → add move → invalid/valid generation change → edit member → delete member → show → delete team).

### Commands & Results

- **Full Suite + Coverage** (`cd backend && pipenv run coverage run -m pytest -q --tb=short`): **97 passed, 1 xfailed, 6 failed** (exact 6 pre-existing baseline failures)
- **Coverage Report** (`coverage report --fail-under=80 --include="core/*,database/*,routes/*,schemas/*,models/*"`): **96% TOTAL** (1191 stmts, 51 missed)
  - `core/`: `config.py` 100%, `lifespan.py` 100%, `middleware.py` 100%, `dependencies.py` 67%
  - `database/`: `queries/*` 94%–100%, `seed/*` 94%–98%, `engine.py` 48%
  - `models/`: **100%**
  - `routes/`: **100%**
  - `schemas/`: **100%**

### Known Production Bugs Left for Programmer (F9) — *Resolved in Phases 6 & 7*
All 3 items above (and the 6 baseline failures) were resolved in Phases 6 & 7.

---

## Phase 6 — Backend data integrity, crashes and validations

**Attempt:** 2/3  
**Status:** PASSED (0 xfail; 105 passed, only the 5 Phase 7 `test_pokemon_move_generation.py` baseline failures remain)

### Commands & Results
- **V-BE + Coverage** (`cd backend && pipenv run coverage run -m pytest -q --tb=short`): **105 passed, 0 xfailed, 5 failed** (only the 5 `test_pokemon_move_generation.py` failures targeted for Phase 7)
- **Coverage Report** (`--include="core/*,database/*,routes/*,schemas/*,models/*"`): **97% TOTAL** (1195 stmts, 41 missed)
- **Golden Contract** (`cd backend && pipenv run pytest tests/golden -q`): **8 passed**
- **V-FE** (`cd frontend && npm run check && npm run build`): **PASSED** (`svelte-check`: 0 errors, 0 warnings; `vite build` OK)

*(Attempt 1/3 caught and resolved B01 nickname persistence on `update_member` failure.)*

---

## Phase 7 — API <-> Frontend Contract: Pokemon 404, search and SvelteKit handling

**Attempt:** 1/3  
**Status:** PASSED (**0 failed, 0 xfailed**)

### Commands & Results
- **V-BE + Coverage** (`cd backend && pipenv run coverage run -m pytest -q --tb=short`): **110 passed, 0 failed, 0 xfailed** (47.48s) — all 6 baseline failures resolved
- **Coverage Report** (`--include="core/*,database/*,routes/*,schemas/*,models/*"`): **97% TOTAL** (1205 stmts, 41 missed)
- **Golden Contract** (`cd backend && pipenv run pytest tests/golden -q`): **8 passed** (5.27s)
- **V-FE** (`cd frontend && npm run check && npm run build`): **PASSED** (`svelte-check`: 0 errors, 0 warnings; `vite build` OK)

---

## Phase 8 — Frontend: team error handling and final validation

**Attempt:** 1/3  
**Status:** PASSED (**0 failed, 0 xfailed**)

### Commands & Results
- **V-BE** (`cd backend && pipenv run pytest -q --tb=short`): **110 passed, 0 failed, 0 xfailed** (25.03s)
- **Golden Contract** (`cd backend && pipenv run pytest tests/golden -q`): **8 passed** (5.46s)
- **V-FE** (`cd frontend && npm run check && npm run build`): **PASSED** (`svelte-check`: 0 errors, 0 warnings; `vite build` succeeded)
- **V-BOOT live checks** (`uvicorn main:app --port 8000`):
  - `GET /pokemon/999999` → `404`
  - `GET /moves/165` → `200`
  - `GET /pokemon?partial_name=ho-oh` → `200`
