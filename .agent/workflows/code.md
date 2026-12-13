---
description: Ejecuta tareas de código fuente de una fase de BUGFIX_PLAN.md o corrige errores
---

Actúa como Programador Senior. Tu fuente de verdad es `BUGFIX_PLAN.md` y tus límites están en `refactor-rules.md`.

### Instrucciones de ejecución:
1. **Si te piden ejecutar una fase (ej. `/code Fase 6`):**
   - Lee `BUGFIX_PLAN.md` y ejecuta **únicamente** las tareas asignadas al Programador para esa fase.
   - Respeta las reglas de ownership: modifica solo código de producción (`backend/`, `frontend/src/`), **nunca archivos de test** (salvo imports rotos si movieras algo).
   - Marca como completadas (`- [x]`) tus tareas en `BUGFIX_PLAN.md`.

2. **Si te piden corregir errores (ej. `/code corregir`):**
   - Lee `TEST_REPORT.md` en la raíz del proyecto.
   - Verifica el contador `Attempt: X/3` de la fase actual. Si dice `3/3`, detente inmediatamente y pide ayuda al usuario.
   - Corrige únicamente las causas raíz reportadas en `TEST_REPORT.md`.

3. Al finalizar, resume los archivos modificados y avisa que está listo para que el Tester ejecute `/test Fase X`.