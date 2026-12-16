<p align="right">
  <a href="README.md">English</a> | <b>Español</b>
</p>

# Aplicación Web Pokédex Full-Stack

Una Pokédex full-stack construida con **FastAPI** y **SvelteKit**. Permite explorar y buscar Pokémon, ver sus estadísticas base y sus cadenas evolutivas completas (preevoluciones y evoluciones), consultar movimientos agrupados por método de aprendizaje (por nivel, por MT/máquina y por huevo), revisar los tipos y sus debilidades, explorar las generaciones y armar equipos Pokémon validados según una generación seleccionada: hasta 6 integrantes por equipo, hasta 4 movimientos por integrante y solo Pokémon y movimientos disponibles en esa generación.

**Funcionalidades implementadas:** listados paginados de Pokémon y movimientos con búsqueda por nombre parcial y tipo · detalle de Pokémon (estadísticas, habilidades, altura/peso, tipos con debilidades, cadena evolutiva, movimientos por nivel/máquina/huevo) · detalle de movimiento con los Pokémon que lo aprenden · tipos y debilidades · generaciones · gestión de equipos (crear, renombrar, eliminar, agregar/editar/quitar integrantes, asignar movimientos) con validación por generación · carga automática de la base de datos a partir de archivos CSV · documentación interactiva OpenAPI.

**Tecnologías utilizadas:**

| Capa | Stack |
| --- | --- |
| Backend | Python 3.13, FastAPI (`fastapi[standard]`, Uvicorn), SQLModel (SQLAlchemy + Pydantic), SQLite |
| Testing | Pytest, pytest-mock, coverage.py, snapshots de contrato (*golden*) |
| Frontend | SvelteKit 2, Svelte 5, Vite 6, JavaScript, TypeScript (`svelte-check`), CSS |
| Herramientas | pipenv, npm, colección de API de [Bruno](https://www.usebruno.com/) (`backend/bruno/`) |

## Contexto

Este proyecto surgió como un trabajo práctico universitario de la **FIUBA** (Facultad de Ingeniería, Universidad de Buenos Aires) para la materia **Introducción al Desarrollo de Software**.

En este repositorio reestructuré la entrega original para acercarla a un estándar de producción:

- **Migración completa al inglés** del código, la arquitectura, el esquema de base de datos, los contratos de API y la UI, manteniendo en español los datos del dominio Pokémon (nombres, descripciones, etc.).
- **Refactorización del backend hacia una arquitectura modular limpia**: un paquete `core/` con *app factory* (`create_app`), un manejador de *lifespan* que inicializa y carga la base de datos, y configuración por variables de entorno; además de una capa de acceso a datos dividida por dominio mediante *mixins* en `database/queries/` (Pokémon, movimientos, tipos, generaciones, equipos, integrantes) que se componen en un único repositorio `Database`.
- **Consolidación de los esquemas Pydantic mediante herencia** (`schemas/`) y limpieza de los modelos ORM (`models/`), eliminando duplicación y corrigiendo restricciones de integridad referencial.
- **Centralización de la comunicación con la API en SvelteKit** (URL base en `lib/api.js`), propagación de los errores HTTP a la UI desde las funciones `load` y las *form actions*, y eliminación de código muerto (por ejemplo, la funcionalidad sin uso "¿Quién es ese Pokémon?").
- **Implementación de una suite de pruebas automatizadas** con `pytest`, que abarca pruebas unitarias, de capa de datos, de rutas, de integración y de contrato (*golden tests*), con una cobertura superior al 80% (97% sobre `core/`, `database/`, `routes/`, `schemas/` y `models/` en el último reporte).
- **Corrección de bugs funcionales** detectados en el proceso: creación atómica de equipos, respuestas 404 consistentes para Pokémon inexistentes, validación de los parámetros de búsqueda y cumplimiento de las reglas de equipos (generación, límite de integrantes y de movimientos).

## Metodología de desarrollo (Flujo Multi-Agente con Antigravity)

Para ejecutar la refactorización integral y la estabilización del proyecto sin romper contratos existentes, diseñé un flujo de trabajo estructurado en **Antigravity IDE** basado en tres agentes especializados con responsabilidades aisladas y reglas de gobernanza estrictas:

- **Arquitecto / Planificador:** Analizó el repositorio completo de forma previa a la escritura de código para generar planes de ejecución atómicos por fases (`REFACTOR_PLAN.md` para las fases estructurales 0–5 y `BUGFIX_PLAN.md` tras una auditoría posterior para las fases 6–8).
- **Programador:** Encargado exclusivamente del código fuente de producción (`backend/` y `frontend/src/`), con prohibición explícita de crear o alterar pruebas para evitar sesgos de validación.
- **Tester / QA:** Responsable único de la suite de pruebas (`tests/`), la sincronización de aserciones y el registro de métricas en `TEST_REPORT.md`, sin permisos de edición sobre el código de producción.

#### Mecanismos de control y calidad

- **Propiedad estricta de archivos (*Ownership*):** Reglas globales en `.agent/rules/` delimitaron qué directorios podía modificar cada rol en cada turno.
- **Protección de contrato (*Golden Tests*):** Antes de modificar la arquitectura, se capturaron *snapshots* JSON de los endpoints principales (Fase 0). Esto garantizó que la modularización del backend (Fase 2) y la unificación de modelos (Fase 3) conservaran intactas las respuestas antes de ejecutar la migración de contratos al inglés (Fase 4).
- **Circuit Breaker anti-bucles:** Se estableció un límite máximo de **3 intentos de corrección** por fase entre el Tester y el Programador (`Attempt: X/3`), escalando el control ante cualquier bloqueo persistente.
- **Integración incremental por fases:** Ninguna fase avanzaba ni generaba un commit en Git hasta superar en verde las pruebas de backend (`pytest`), el chequeo estático de tipos en frontend (`svelte-check`) y el build de producción (`vite build`), cerrando el proceso con **110 tests aprobados** y un **97% de cobertura** en el backend.

## Capturas de pantalla

### Inicio
![Página de inicio con navegación a Pokémon, movimientos, tipos, generaciones y equipos](screenshots/home.png)

### Detalle de Pokémon
![Página de detalle de un Pokémon con estadísticas, tipos, cadena evolutiva y movimientos](screenshots/pokemon-detail.png)

### Armado de equipos
![Página de armado de equipos con sus integrantes y movimientos](screenshots/teams.png)

## Instrucciones de ejecución

### Requisitos previos

- [Python 3.13](https://www.python.org/downloads/)
- [pipenv](https://pipenv.pypa.io/)
- [Node.js](https://nodejs.org/) >= 20
- npm (incluido con Node.js)

### Backend

Todos los comandos del backend deben ejecutarse desde el directorio `backend/`.

1. Instalar las dependencias (agregar `--dev` para instalar también las herramientas de testing):

   ```bash
   cd backend
   pipenv install --dev
   ```

2. *(Opcional)* Configurar variables de entorno:

   | Variable | Valor por defecto | Descripción |
   | --- | --- | --- |
   | `POKEDEX_DB_PATH` | `backend/database.db` | Ruta al archivo de la base de datos SQLite. |
   | `POKEDEX_RESET_DB` | `false` | Si es `true`, elimina y recrea todas las tablas al iniciar (los datos se vuelven a cargar desde los CSV). |
   | `POKEDEX_CORS_ORIGINS` | `*` | Lista de orígenes CORS permitidos, separados por comas. |
   | `POKEDEX_DB_ECHO` | `false` | Si es `true`, registra las sentencias SQL ejecutadas por SQLAlchemy. |

   Ejemplo:

   ```bash
   export POKEDEX_CORS_ORIGINS="http://localhost:5173"
   export POKEDEX_RESET_DB=true
   ```

3. Iniciar el servidor:

   ```bash
   pipenv run uvicorn main:app --reload
   ```

   En el primer arranque se crea la base de datos y se carga automáticamente a partir de los archivos CSV de `backend/data/`.

   - API: http://localhost:8000
   - Documentación interactiva (Swagger UI): http://localhost:8000/docs

4. *(Opcional)* Ejecutar las pruebas:

   ```bash
   pipenv run pytest
   # con cobertura
   pipenv run coverage run -m pytest && pipenv run coverage report
   ```

#### Endpoints de la API

| Método | Ruta | Descripción |
| --- | --- | --- |
| `GET` | `/pokemon` | Lista de Pokémon (paginada con `offset`/`limit`; filtros `partial_name`, `type_id`). |
| `GET` | `/pokemon/{id}` | Detalle de un Pokémon. |
| `GET` | `/moves` | Lista de movimientos (paginada; filtros `partial_name`, `type_id`). |
| `GET` | `/moves/{id}` | Detalle de un movimiento, incluidos los Pokémon que lo aprenden. |
| `GET` | `/types/` | Tipos con sus debilidades. |
| `GET` | `/generations` | Generaciones disponibles. |
| `GET` / `POST` | `/teams/` | Listar (filtros `id`, `name`) / crear equipos. |
| `GET` / `PUT` / `DELETE` | `/teams/{id}` | Obtener / actualizar / eliminar un equipo. |
| `POST` | `/teams/{team_id}/members/` | Agregar un integrante a un equipo. |
| `PUT` / `DELETE` | `/teams/{team_id}/members/{member_id}/` | Actualizar (apodo, movimientos) / quitar un integrante. |
| `POST` | `/teams/{team_id}/members/{member_id}/moves` | Asignar un movimiento a un integrante. |

### Frontend

1. Instalar las dependencias:

   ```bash
   cd frontend
   npm install
   ```

2. Iniciar el servidor de desarrollo:

   ```bash
   npm run dev
   ```

   - Aplicación: http://localhost:5173

## Agradecimientos

Agradezco a los profesores Federico Esteban, Daniela Riego y Juan Ignacio Kristal y a mis compañeros del trabajo práctico original Adar Menin Ruiz y Uri Buchmann.
