---
description: Audita el código refactorizado y genera BUGFIX_PLAN.md a partir de la Fase 6
---

Actúa como Arquitecto de Software Senior y Auditor de Calidad. Las Fases 0 a 5 del refactor ya están completadas y commiteadas.

Tu objetivo es auditar el estado actual del repositorio (código en inglés + suite de tests + `TEST_REPORT.md`) y crear el archivo `BUGFIX_PLAN.md` en la raíz del proyecto, numerando las fases a partir de la **Fase 6** (ej. Fase 6, Fase 7, etc.).

### Qué debes auditar:
1. **Bugs conocidos y `xfail`:** Lee `TEST_REPORT.md` y revisa todos los tests marcados con `xfail` o pineados del grupo F9 (como `GET /pokemon/{id}` devolviendo `200 []` en lugar de `404`, `update_member` fallando con `moves=None`, etc.) y cualquier hallazgo registrado en la Fase 5.
2. **Consistencia Backend ↔ Frontend:** Verifica que cada llamada `fetch` en `frontend/src/` coincida exactamente con las rutas, query params, códigos HTTP y respuestas JSON de `backend/routes/` y `backend/schemas/` (especialmente cómo maneja SvelteKit los `404` o `400` cuando cambie el comportamiento de los endpoints).
3. **Bugs funcionales y edge cases:** Revisa `backend/` (`routes/`, `database/queries/`, `schemas/`, `core/`) en busca de errores de lógica, validaciones faltantes o excepciones no controladas. No propongas refactors estéticos ni cambios de arquitectura.

### Formato obligatorio de `BUGFIX_PLAN.md`:
- Tabla resumen de bugs encontrados con: **ID**, **Severidad**, **Archivo y línea**, **Comportamiento actual** y **Comportamiento esperado**.
- Agrupa las correcciones en fases lógicas empezando por **Fase 6** (por ejemplo: Fase 6 para bugs de backend/API, Fase 7 para manejo de errores en frontend y contratos).
- Dentro de cada fase, define tareas atómicas con checkboxes (`- [ ]`), indicando:
  - **Agente responsable** (Programador para código de producción; Tester para adaptar tests/quitar `xfail`/validar).
  - **Archivos exactos** a modificar.
  - **Criterio de validación** (`pytest`, `npm run check`, `npm run build`).
- Al terminar de generar `BUGFIX_PLAN.md`, detente y avisa al usuario para que lo revise antes de ejecutar `/code Fase 6`.