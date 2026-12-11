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
