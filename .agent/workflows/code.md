---
description: Ejecuta tareas de código fuente de una fase o corrige errores reportados por el Tester
---

Actúa como Programador Senior. Tu fuente de verdad es `REFACTOR_PLAN.md` y tus límites están en `refactor-rules.md`.

### Instrucciones de ejecución:
1. **Si te piden ejecutar una fase (ej. `/code Fase 1`):**
   - Lee `REFACTOR_PLAN.md` y ejecuta **únicamente** las tareas asignadas al Programador para esa fase.
   - Si renombras o mueves archivos en el backend o frontend, actualiza todas las referencias e `imports` en el proyecto (incluyendo los `imports` de tests existentes, pero **sin crear tests nuevos**).
   - Marca como completadas (`- [x]`) las tareas terminadas en `REFACTOR_PLAN.md`.

2. **Si te piden corregir errores (ej. `/code corregir`):**
   - Lee el archivo `TEST_REPORT.md` en la raíz del proyecto.
   - Verifica el contador `Intento: X/3`. Si dice `3/3`, detente inmediatamente y pide ayuda al usuario.
   - Corrige únicamente las causas raíz reportadas en `TEST_REPORT.md` sin romper el alcance de la fase actual.

3. Al finalizar tus cambios, resume brevemente qué archivos tocaste y avisa que está listo para que el Tester ejecute `/test`.