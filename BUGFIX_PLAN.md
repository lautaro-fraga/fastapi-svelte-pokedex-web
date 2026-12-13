# Bugfix Plan (Fase 6 en adelante)

**Fecha de auditoría:** 2026-12-13
**Base auditada:** `57b0bcb test(phase-5): expand unit, db and integration coverage`
**Estado de la suite al auditar** (`cd backend && pipenv run pytest -q --tb=short`): **97 passed, 1 xfailed, 6 failed** (las 6 fallas baseline + el `xfail` F9 documentados en `TEST_REPORT.md`).

> Alcance: solo bugs funcionales, validaciones faltantes, excepciones no controladas y desajustes de contrato Backend ↔ Frontend. Quedan **excluidos** los refactors estéticos y los cambios de arquitectura.
> Cada hallazgo se reprodujo contra una copia de `database.db` con `TestClient` (o se verificó directamente en los datos).

---

## 1. Tabla resumen de bugs

| ID | Severidad | Archivo y línea | Comportamiento actual | Comportamiento esperado |
|---|---|---|---|---|
| **B01** | 🔴 Alta | `backend/database/queries/members.py` L252-260 (`update_member`) | `PUT /teams/{id}/members/{mid}/` **no valida la generación de los movimientos** respecto del equipo (sí lo hace `add_move_to_member`, L201). Reproducido: equipo de Gen I + movimiento 168 (Gen II) → `200`. Después de eso el equipo queda bloqueado: `PUT /teams/{id}` con la misma generación devuelve `400 Member moves are not valid for the selected generation`. | `400 "Move does not belong to the team's generation"` y no se persiste ningún cambio. |
| **B02** | 🔴 Alta | `backend/routes/pokemon.py` L32-40 | `GET /pokemon/{id}` con un ID inexistente → `200 []` (F9; baseline `test_get_pokemon_by_id_not_match`). | `404 {"detail": "Pokemon not found"}`; un ID que no es int sigue devolviendo `422`. |
| **B03** | 🟠 Media | `backend/routes/pokemon.py` L23-29 (+ `database/queries/pokemon.py` L417-418) | Búsqueda con filtros (`partial_name` y/o `type_id`) sin resultados → `200 []` (F9; 3 fallas baseline `*_not_match`). | `404 {"detail": "Pokemon not found"}` **solo cuando hay filtros**. El listado sin filtros (`list_pokemon`) sigue devolviendo `200 []` fuera de rango. Ver decisión **D1**. |
| **B04** | 🟠 Media | `backend/database/queries/members.py` L234-258 + `backend/schemas/member.py` L26-28 | El chequeo de duplicados (L244) quedó **fuera** del `if member_data.moves is not None` → `TypeError: len(None)` (xfail F9). Además, con `moves=None`, L253 llama a `validate_moves_for_pokemon(None)` y L258 **borra todos los movimientos**. El schema obliga a enviar `nickname` y `moves` (`422` si falta alguno), así que los chequeos `is not None` son código muerto. | Actualización parcial: `MemberUpdate.nickname: Optional[str] = None`, `MemberUpdate.moves: Optional[list[int]] = None`. Con `moves=None`, se conservan los movimientos actuales; todas las validaciones de movimientos se ejecutan solo dentro del `if moves is not None`. |
| **B05** | 🟡 Baja | `backend/database/queries/teams.py` L111-112 (`update_team`) | Valida `get_generation` antes de `get_team_or_404` → con equipo y generación inexistentes responde `404 Generation not found` (F9; baseline `test_update_non_existent`). | Validar primero el equipo: `404 "Team not found"`. |
| **B06** | 🟠 Media | `backend/database/queries/moves.py` L148-164 (`get_move_detail`) + `backend/routes/moves.py` L14-19 | `INNER JOIN` con `PokemonMoveMethod`: los **138 movimientos que ningún Pokémon aprende** (ej. `165 Forcejeo`) devuelven `404 Move not found` aunque existen. El frontend (`/moves` → `/moves/165`) muestra la página de error. | `200` con los datos del movimiento y `level_pokemon`/`machine_pokemon`/`egg_pokemon` vacíos. Un ID inexistente (ej. `1233`) sigue devolviendo `404`. |
| **B07** | 🟠 Media | `backend/database/queries/pokemon.py` L392-397 · `backend/routes/moves.py` L34-38 | `partial_name.isalpha()` rechaza nombres reales: `porygon2`, `ho-oh`, `mr-mime`, los 236 Pokémon con guion y movimientos con espacio (`"Puño Fuego"`) → `400`. El typeahead envía lo que tipea el usuario, así que se rompe al escribir un espacio o un guion. | Aceptar letras Unicode, dígitos, espacio, guion (`-`), apóstrofe (`'`) y punto (`.`). Rechazar con `400` el valor vacío o solo con espacios y cualquier otro carácter (en particular los comodines de `LIKE`: `%` y `_`). Mismo criterio en Pokémon y en Movimientos. |
| **B08** | 🟡 Baja | `backend/database/queries/members.py` L61-70 (`add_member`) | Los 194 Pokémon sin filas en `pokemon_generation` (megas/formas, ej. `10060 abomasnow-mega`) responden `404 "Pokemon not found"` aunque `GET /pokemon/10060` devuelve `200`. El typeahead de equipos los ofrece. | Si el Pokémon no existe: `404 "Pokemon not found"`. Si existe pero no tiene generación: `400 "Pokemon is not available in any generation"`. |
| **B09** | 🟡 Baja | `backend/database/queries/members.py` L61-65 | La "generación mínima" se toma con `.first()` sobre un JOIN **sin `ORDER BY` ni `MIN`**. Hoy funciona solo por el orden de inserción del seed (798 de 1092 Pokémon tienen varias generaciones). | Usar `func.min(PokemonGeneration.generation_id)` (igual que `update_team` L130-139). |
| **B10** | 🟡 Baja | `backend/routes/pokemon.py` L17-18 · `backend/routes/moves.py` L28-29 | `limit` no tiene cota inferior ni `offset` es `ge=0`: `GET /moves?limit=-1` devuelve **844 movimientos** (saltea `le=50`); `offset=-5` se ignora en silencio; `limit=0` → `[]`. | `offset: int = Query(0, ge=0)`, `limit: int = Query(25, ge=1, le=50)` → `422` fuera de rango. |
| **B11** | 🟡 Baja | `backend/schemas/team.py` L25-27 (`TeamWrite`) | `POST /teams/` con `{"name": ""}` → `201` (equipo sin nombre). Solo lo valida el frontend. | `name` con `min_length=1` después de hacer strip de espacios → `422`. |
| **B12** | 🟡 Baja | `backend/schemas/team.py` L39 (`TeamFilters.id`) | `id: Optional[str]` contra la columna `Team.id` de tipo int: `GET /teams/?id=abc` → `200 []`. | `id: Optional[int] = None` → `422` si no es entero. |
| **B13** | 🟡 Baja | `backend/database/engine.py` L30-34 (`init_db`) | `create_all` se ejecuta solo si el archivo **no existe**. Si `database.db` existe pero está vacío o sin tablas (por un seed interrumpido o un `touch`), el `Seeder` falla con `no such table` y la app no arranca. | Llamar siempre a `SQLModel.metadata.create_all(_engine)` (es idempotente, `checkfirst=True`); `drop_all` solo con `reset=True`. |
| **F01** | 🔴 Alta* | `frontend/src/routes/pokemon/[id]/+page.svelte` L9-15 · `+page.server.js` L3-13 | La página detecta "no encontrado" con `pokemon.length === 0` (depende del `200 []`). Cuando se aplique B02, el body `{"detail": ...}` cae en la rama de render → `toTitleCase(undefined)` → error 500 de SvelteKit. | Si el status es `404`, mostrar `<NotFound message="Pokemon not found" />`; si es `422`, mostrar "Invalid ID syntax"; con cualquier otro error que no sea OK, `error(status)`. |
| **F02** | 🟠 Media | `frontend/src/routes/pokemon/+page.server.js` L23-25 | Ante cualquier respuesta no OK hace `throw error(status)`. Con B03, una búsqueda sin resultados (o la página N+1 de una búsqueda) mostraría la página de error en lugar del `NotFound` "No Pokemon found". Hoy ya pasa con `400` (ver B07). | `404` → `pokemon: []` (se renderiza el `NotFound` existente). `400` → `pokemon: []` + mensaje `searchError` con el `detail`. Otros errores → `error(status)`. |
| **F03** | 🟠 Media | `frontend/src/lib/components/typeahead.svelte` L2, L36-39 | Llama a `error()` de `@sveltejs/kit` dentro de un handler del cliente: queda una promesa rechazada sin manejar, no hay feedback y el dropdown conserva resultados viejos. Pasa con cada `400` (B07) y pasaría con cada búsqueda sin resultados después de B03. | Si `!response.ok`: `results = []` y `showDropdown = false`, sin lanzar errores. Eliminar el import de `error`. |
| **F04** | 🟠 Media | `frontend/src/routes/teams/+page.server.js` L34-36, L40-66 (`actions.create`) | (a) Si `POST /teams/` falla (ej. `400` por nombre duplicado), `error()` muestra la página de error en lugar del popup. (b) Si falla el alta del miembro *k*, el equipo **queda creado a medias** (no es atómico). (c) Se descarta el `detail` del backend y se muestran textos fijos. | (a) `return fail(status, { error: true, detail: body.detail })`. (b) Si falla cualquier miembro, hacer `DELETE /teams/{teamId}` (compensación) antes de devolver el error. (c) Propagar `body.detail`. |
| **F05** | 🟡 Baja | `frontend/src/routes/teams/[id]/+page.svelte` L43-45 | El action `update` devuelve `nicknameError: body.detail`, pero la vista muestra siempre el texto fijo "Could not change nickname". Los errores de quitar movimientos (mismo action) no se muestran. | Renderizar `{form.nicknameError}`. |
| **T01** | ⚪ Test desactualizado | `backend/tests/integration/test_pokemon_move_generation.py` L159-174 (`test_get_pokemon_by_id_match`) | Espera que `machine_moves[0].id == 15` (orden por ID), pero el contrato de golden (`tests/golden/snapshots/pokemon_1.json`, 8/8 en verde desde la Fase 0) ordena por `Move.name`. Falla con `468 == 15` ya en la baseline. **No es un bug de producción.** | Ajustar el test al contrato: comprobar la pertenencia (`15 in ids`, `58 in ids`) o el primer elemento en orden alfabético (`468 "Afilagarras"`). |

\* F01 es Alta porque se rompe en cuanto se aplica B02; por eso los dos van en la misma fase.

### Tests que hoy fijan el comportamiento con bug (los adapta el Tester)

| Test | Fija | Relacionado con |
|---|---|---|
| `tests/test_member_queries.py` L328-336 `test_update_member_moves_none_crashes` (`xfail strict`) | crash con `moves=None` | B04 |
| `tests/test_team_queries.py` L124-128 `test_update_non_existent` (falla) | orden de validación | B05 |
| `tests/routes/test_pokemon_routes.py` L83-86 | `GET /pokemon/999999` → `200 []` | B02 |
| `tests/routes/test_pokemon_routes.py` L43-50 `test_list_pokemon_search_forwards_params` | búsqueda mockeada vacía → `200 []` | B03 |
| `tests/integration/test_pokemon_move_generation.py` L121-180 (5 fallas baseline) | esperan `404` (correcto) | B02, B03, T01 |
| `tests/db/test_pokemon_queries.py` L63-67 | `"bulba123"` → `400` | B07 (pasa a ser válido) |

> Los tests de la capa de queries `tests/db/test_pokemon_queries.py` L61 y L70-73 (`== []`) **se mantienen**: el `404` se lanza en la capa de rutas, así que `get_pokemon`/`search_pokemon` siguen devolviendo `[]`.

---

## 2. Decisiones a confirmar antes de `/code Fase 6`

- **D1 — Búsqueda sin resultados (B03):** el plan sigue la especificación de los tests de integración heredados y de `TEST_REPORT.md` (F9): `404 "Pokemon not found"` cuando hay filtros. La alternativa REST (`200 []` para colecciones) evitaría F02/F03, pero obligaría a reescribir los 3 tests `*_not_match`. **Si prefieres `200 []`, se elimina B03 y la tarea 7.5 cambia a "Tester actualiza los tests `*_not_match` a `200 []`".**
- **D2 — Actualización parcial de miembro (B04):** se proponen campos `Optional` porque el código ya está escrito para eso (`if ... is not None`). El frontend siempre envía ambos campos, así que es retrocompatible.
- **D3 — Caracteres permitidos en `partial_name` (B07):** letras Unicode, dígitos, espacio, `-`, `'` y `.`.

---

## Fase 6 — Backend: integridad de datos, crashes y validaciones (sin impacto en el frontend)

**Objetivo:** corregir los bugs de backend que no cambian ninguna respuesta que consuma el frontend.
**Resultado esperado de la suite:** de 6 a **5 fallas** (solo quedan las 5 de `test_pokemon_move_generation.py`, que se resuelven en la Fase 7), **0 xfail**, golden 8/8.

### Tareas

- [x] **6.1 — B01: validar la generación de los movimientos en `update_member`**
  - **Agente:** Programador
  - **Archivos:** `backend/database/queries/members.py`
  - **Cambio:** después de `validate_moves_for_pokemon` (L254-256), llamar a `self.validate_moves_for_team_generation(session, team_id, valid_ids)` **antes** del `delete(MemberMove)` (L258).
  - **Validación:** `pipenv run pytest tests/test_member_queries.py tests/test_member_routes.py tests/integration/test_team_flow.py -q`

- [x] **6.2 — B04: actualización parcial de miembro y `moves=None`**
  - **Agente:** Programador
  - **Archivos:** `backend/schemas/member.py`, `backend/database/queries/members.py`
  - **Cambio:** `MemberUpdate.nickname: Optional[str] = None`, `MemberUpdate.moves: Optional[list[int]] = None`. En `update_member`, mover el chequeo de duplicados (L244-248), la validación por Pokémon y por generación (6.1), el `delete(MemberMove)` y la reinserción **dentro** de `if member_data.moves is not None:`.
  - **Validación:** `pipenv run pytest tests/test_member_queries.py tests/unit/test_schemas.py -q`

- [x] **6.3 — B05: orden de validación en `update_team`**
  - **Agente:** Programador
  - **Archivos:** `backend/database/queries/teams.py`
  - **Cambio:** invertir L111-112: primero `get_team_or_404`, después `get_generation`.
  - **Validación:** `pipenv run pytest tests/test_team_queries.py -q`

- [x] **6.4 — B06: detalle de movimientos sin aprendices**
  - **Agente:** Programador
  - **Archivos:** `backend/database/queries/moves.py`
  - **Cambio:** en `get_move_detail`, si la consulta extendida devuelve vacío, hacer fallback a `self.query_moves(session, 0, len(move_ids), move_ids=move_ids)` y convertir cada resultado a `MoveDetail` (listas de Pokémon vacías). La ruta conserva el `404` cuando no existe el movimiento.
  - **Validación:** `pipenv run pytest tests/db/test_move_queries.py tests/routes/test_move_routes.py tests/integration/test_pokemon_move_generation.py::test_show_move_not_match tests/golden -q`

- [x] **6.5 — B08 + B09: generación mínima en `add_member`**
  - **Agente:** Programador
  - **Archivos:** `backend/database/queries/members.py`
  - **Cambio:** (1) `pokemon = self.get_pokemon_or_404(session, member_data.pokemon_id)`. (2) `min_generation_id = session.exec(select(func.min(PokemonGeneration.generation_id)).where(PokemonGeneration.pokemon_id == pokemon.id)).one()`. (3) Si es `None`, responder `400 "Pokemon is not available in any generation"`. Mantener el orden actual de los demás chequeos (team 404 → pokemon 404 → 6 miembros → generación).
  - **Validación:** `pipenv run pytest tests/test_member_queries.py tests/integration/test_team_flow.py -q`

- [x] **6.6 — B10 + B11 + B12: validaciones de entrada**
  - **Agente:** Programador
  - **Archivos:** `backend/routes/pokemon.py`, `backend/routes/moves.py`, `backend/schemas/team.py`
  - **Cambio:** `offset: int = Query(0, ge=0)` y `limit: int = Query(25, ge=1, le=50)` en `/pokemon` y `/moves`. En `TeamWrite`: `name: str = Field(min_length=1)` con strip de espacios (`Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]`). `TeamFilters.id: Optional[int] = None`.
  - **Validación:** `pipenv run pytest tests/unit tests/routes tests/test_team_routes.py tests/golden -q`

- [x] **6.7 — B13: `init_db` robusto ante un archivo vacío**
  - **Agente:** Programador
  - **Archivos:** `backend/database/engine.py`
  - **Cambio:** `if reset: drop_all(...)`; después, **siempre** `create_all(...)`.
  - **Validación:** `pipenv run pytest tests/unit/test_app_factory.py tests/db/test_seed.py -q`. Además, `touch /tmp/empty.db && POKEDEX_DB_PATH=/tmp/empty.db pipenv run uvicorn main:app --port 8001` arranca y `curl -sf localhost:8001/pokemon/1` devuelve `200`.

- [x] **6.8 — Tests de la Fase 6**
  - **Agente:** Tester
  - **Archivos:** `backend/tests/test_member_queries.py`, `backend/tests/test_member_routes.py`, `backend/tests/test_team_queries.py`, `backend/tests/db/test_move_queries.py`, `backend/tests/routes/test_move_routes.py`, `backend/tests/routes/test_pokemon_routes.py`, `backend/tests/unit/test_schemas.py`, `backend/tests/test_team_routes.py`, `backend/tests/unit/test_app_factory.py`, `TEST_REPORT.md`
  - **Cambios:**
    - Quitar el `xfail` de `test_update_member_moves_none_crashes` y convertirlo en `test_update_member_moves_none_keeps_moves` (con `moves=None`, se actualiza el nickname y se conservan los movimientos).
    - Agregar casos: `update_member` con un movimiento de una generación posterior → `400` y sin cambios persistidos (B01); `PUT` solo con `nickname` → `200` (B04); `get_move_detail(165)` → `MoveDetail` con listas vacías y `GET /moves/165` → `200` (B06); `add_member(10060)` → `400` y `add_member(999999)` → `404` (B08); `limit=0`, `limit=-1` y `offset=-1` → `422` en `/pokemon` y `/moves` (B10); `TeamCreate(name="  ")` → `ValidationError` (B11); `GET /teams/?id=abc` → `422` (B12); `init_db` sobre un archivo vacío crea las tablas (B13).
    - `test_update_non_existent` debería pasar sin cambios (B05).
    - Registrar la Fase 6 en `TEST_REPORT.md` (`Intento: X/3`).
  - **Validación:** `cd backend && pipenv run pytest -q --tb=short` → **0 xfail y solo 5 fallas** (las 5 de `test_pokemon_move_generation.py`). `pipenv run pytest tests/golden -q` → 8 passed. `cd frontend && npm run check && npm run build` → OK.

---

## Fase 7 — Contrato API ↔ Frontend: `404` de Pokémon, búsqueda y su manejo en SvelteKit

**Objetivo:** aplicar los cambios de contrato (B02, B03, B07) **junto con** la adaptación del frontend (F01-F03) en el mismo commit, para que ninguna fase deje la UI rota.
**Resultado esperado de la suite:** **0 fallas**, 0 xfail, golden 8/8 y frontend en verde.

### Tareas

- [x] **7.1 — B02 + B03: `404` en la capa de rutas de Pokémon**
  - **Agente:** Programador
  - **Archivos:** `backend/routes/pokemon.py`
  - **Cambio:** `get_pokemon` → si `db.get_pokemon(...)` devuelve vacío, `raise HTTPException(404, "Pokemon not found")`. Tipo de retorno `-> PokemonDetail` y `responses={404: {"model": ErrorResponse}}`. `list_pokemon` → en la rama de búsqueda, si el resultado es vacío, `404 "Pokemon not found"`. La rama sin filtros no cambia. **No modificar** `database/queries/pokemon.py` para esto.
  - **Validación:** `pipenv run pytest tests/integration/test_pokemon_move_generation.py tests/golden -q`

- [x] **7.2 — B07: relajar la validación de `partial_name`**
  - **Agente:** Programador
  - **Archivos:** `backend/database/queries/pokemon.py` (L392-397), `backend/routes/moves.py` (L34-38)
  - **Cambio:** reemplazar `isalpha()` por la regla de D3 (por ejemplo, `re.fullmatch(r"[^\W_]+(?:[ '.\-]+[^\W_]+)*", value.strip())`, aplicado al valor sin espacios en los extremos). Conservar el `400` y los mensajes actuales para los valores inválidos.
  - **Validación:** `pipenv run pytest tests/db/test_pokemon_queries.py tests/routes -q`. Comprobar a mano que `GET /pokemon?partial_name=porygon2` y `GET /pokemon?partial_name=ho-oh` devuelven `200`, que `GET /moves?partial_name=Puño%20Fuego` devuelve `200` y que `GET /pokemon?partial_name=bulba%25` devuelve `400`.

- [x] **7.3 — F01: detalle de Pokémon ante `404` y `422`**
  - **Agente:** Programador
  - **Archivos:** `frontend/src/routes/pokemon/[id]/+page.server.js`, `frontend/src/routes/pokemon/[id]/+page.svelte`
  - **Cambio:** en `load`, si `response.status === 404` o `422`, devolver `{ pokemon: null, errorType: response.status }`. Si hay otro error que no sea OK, `error(response.status)`. En la vista: `{#if errorType === 404}` → `NotFound "Pokemon not found"`, `{:else if errorType === 422}` → "Invalid ID syntax". Eliminar la dependencia de `pokemon.length`.
  - **Validación:** `cd frontend && npm run check && npm run build`

- [x] **7.4 — F02 + F03: listado de Pokémon y typeahead tolerantes a `404` y `400`**
  - **Agente:** Programador
  - **Archivos:** `frontend/src/routes/pokemon/+page.server.js`, `frontend/src/routes/pokemon/+page.svelte`, `frontend/src/lib/components/typeahead.svelte`
  - **Cambio:** en el listado, `404` → `pokemon: []` y `hasMore: false`; `400` → lo mismo más `searchError: body.detail`, que se muestra en la vista; otros errores → `error(status)`. En el typeahead, quitar `import { error }`; si `!response.ok`, `results = []` y `showDropdown = false`; envolver el `fetch` en `try/catch` con el mismo efecto.
  - **Validación:** `cd frontend && npm run check && npm run build`

- [x] **7.5 — Tests de la Fase 7**
  - **Agente:** Tester
  - **Archivos:** `backend/tests/routes/test_pokemon_routes.py`, `backend/tests/db/test_pokemon_queries.py`, `backend/tests/integration/test_pokemon_move_generation.py`, `backend/tests/routes/test_move_routes.py`, `TEST_REPORT.md`
  - **Cambios:**
    - `test_get_pokemon_by_id_and_invalid_id`: `999999` → `404 "Pokemon not found"`.
    - `test_list_pokemon_search_forwards_params`: con un mock que devuelve `[]` → `404`; agregar una variante con un mock no vacío → `200`.
    - `test_pokemon_queries.py` L63-67: usar un valor inválido según D3 (`"bulba%"`) en lugar de `"bulba123"`. Agregar casos válidos (`"porygon2"`, `"ho-oh"`).
    - Agregar casos de `/moves?partial_name=Puño Fuego` → `200` y `partial_name=a_b` → `400`.
    - **T01:** reescribir las aserciones de `test_get_pokemon_by_id_match` según el contrato golden (pertenencia de los IDs 15 y 58, o primer elemento en orden alfabético).
    - Registrar la Fase 7 en `TEST_REPORT.md` y sacar del apartado "pre-existing" las 6 fallas baseline, ya resueltas.
  - **Validación:** `cd backend && pipenv run pytest -q --tb=short` → **0 failed, 0 xfailed**. `pipenv run pytest tests/golden -q` → 8 passed. `pipenv run coverage run -m pytest -q && pipenv run coverage report --fail-under=80 --include="core/*,database/*,routes/*,schemas/*,models/*"`. `cd frontend && npm run check && npm run build` → OK.

---

## Fase 8 — Frontend: manejo de errores en Equipos

**Objetivo:** que los errores del backend lleguen a la UI y evitar equipos creados a medias.
**Resultado esperado:** el frontend queda en verde y la suite de backend sigue en 0 fallas (esta fase no toca el backend).

### Tareas

- [ ] **8.1 — F04: alta de equipo atómica y errores propagados**
  - **Agente:** Programador
  - **Archivos:** `frontend/src/routes/teams/+page.server.js`
  - **Cambio:** (a) Si falla `POST /teams/`: `const body = await response.json(); return fail(response.status, { success: false, error: true, detail: body.detail ?? "Could not create team" })`. (b) En el bucle de miembros, ante el primer fallo: `await fetch(\`${API_BASE_URL}/teams/${teamId}\`, { method: "DELETE" })` y después `return fail(memberResponse.status, { success: false, error: true, detail: body.detail })`. (c) Eliminar los textos fijos "Invalid member generation" e "Invalid team members".
  - **Validación:** `cd frontend && npm run check && npm run build`. Prueba manual con el backend levantado: crear un equipo de Gen I con un Pokémon de Gen II → el popup muestra `Pokemon is not valid for this generation` y `GET /teams/` no lista el equipo.

- [ ] **8.2 — F05: mostrar el detalle del error al editar un miembro**
  - **Agente:** Programador
  - **Archivos:** `frontend/src/routes/teams/[id]/+page.svelte`
  - **Cambio:** en L43-45, renderizar `{form.nicknameError}` en lugar del texto fijo. Mostrar el mismo bloque también junto a la lista de movimientos (formularios "X" de L85-99), que usan el mismo action `update`.
  - **Validación:** `cd frontend && npm run check && npm run build`

- [ ] **8.3 — Validación final y registro**
  - **Agente:** Tester
  - **Archivos:** `TEST_REPORT.md`
  - **Cambio:** ejecutar la batería completa y registrar la Fase 8. Incluir V-BOOT (`uvicorn main:app --port 8000`): `curl -s -o /dev/null -w "%{http_code}" localhost:8000/pokemon/999999` → `404`; `curl -sf localhost:8000/moves/165` → `200`; `curl -sf "localhost:8000/pokemon?partial_name=ho-oh"` → `200`.
  - **Validación:** `cd backend && pipenv run pytest -q --tb=short` (0 failed); `pipenv run pytest tests/golden -q` (8 passed); `cd frontend && npm run check && npm run build` (OK).

---

## Hallazgos revisados y descartados (no son bugs o están fijados por contrato)

- `add_move_to_member` con un `move_id` inexistente responde `400 "Invalid move"` y no `404`. Está fijado explícitamente por `tests/test_member_queries.py` L113-130 y `tests/test_member_routes.py` L117.
- Orden alfabético (por `Move.name`) de `level_moves`/`machine_moves`/`egg_moves`: es el contrato golden (ver T01).
- `move.category.toLowerCase() === 'físico'` en el frontend: coincide con los datos (`físico`/`especial`/`estado`).
- Los `if not <ScalarResult>` en `get_member_move_ids` (L143) y `list_teams` (L34) son código muerto, pero no tienen efecto funcional (fuera de alcance: no se proponen refactors estéticos).
- Las consultas N+1 en `list_teams` y `build_members_with_stats` son de rendimiento, no de corrección (fuera de alcance).
