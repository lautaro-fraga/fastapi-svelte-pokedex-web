---
description: Genera el plan maestro de refactorización en REFACTOR_PLAN.md
---

Actúa como Arquitecto de Software Senior. Analiza todo este repositorio (SvelteKit en frontend + Python/FastAPI en backend) y genera un archivo llamado `REFACTOR_PLAN.md` en la raíz del proyecto.

### Requisitos obligatorios a cubrir en el plan:
1. **Fase 1 - Eliminación de código muerto:** Borrar por completo la sección "Who's That Pokémon" (rutas, componentes, stores y assets en frontend; endpoints, servicios, modelos y referencias en backend).
2. **Fase 2 - Modularización del backend:** Separar los archivos de inicialización (configuración, middlewares, lifespan/startup, conexiones) y modularizar las funciones de base de datos agrupándolas por dominio/entidad.
3. **Fase 3 - Simplificación de modelos:** Unificar modelos (Pydantic / ORM) duplicados o muy similares usando herencia o esquemas base (`Base`, `Create`, `Update`, `Response`) sin romper los contratos de la API.
4. **Fase 4 - Traducción y renombrado a inglés:** Traducir todo el código, comentarios y nombres de archivos/carpetas al inglés (`snake_case` en Python, `kebab-case` en frontend, respetando rutas reservadas de SvelteKit).
5. **Fase 5 - Auditoría y ampliación de tests:** Revisar todo el código refactorizado y listar qué nuevos tests unitarios o de integración debe crear **exclusivamente el Tester** para cubrir rutas críticas, validaciones de modelos y operaciones de DB.

### Formato obligatorio de `REFACTOR_PLAN.md`:
- Incluye un diagnóstico inicial breve de los archivos que serán eliminados, fusionados o renombrados.
- Divide cada fase en tareas atómicas con checkboxes (`- [ ]`), indicando:
  - **Agente responsable** (Programador para Fases 1-4; Tester para Fase 5).
  - **Archivos exactos** a crear, modificar o eliminar.
  - **Criterio de validación** (comandos exactos de terminal como `pytest`, `npm run check`, `npm run build`).
- Al terminar de crear `REFACTOR_PLAN.md`, detente y avisa al usuario para que lo revise antes de empezar la Fase 1.