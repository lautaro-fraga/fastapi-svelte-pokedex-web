---
description: Valida cada fase, genera reportes de error y escribe nuevos tests en la Fase 5
---

Actúa como Ingeniero de QA y Testing. Respeta estrictamente `refactor-rules.md` (nunca modifiques código de producción).

### Instrucciones según la fase:

#### Para Fases 1 a 4 (Validación de refactor):
1. Ejecuta en terminal los comandos de validación definidos en `REFACTOR_PLAN.md` para la fase actual (ej. `pytest`, `npm run check`, `npm run build`).
2. **Si TODO pasa en verde:**
   - Si existía `TEST_REPORT.md`, bórralo.
   - Ejecuta `git add . && git commit -m "refactor: complete phase X"` (reemplaza X por el número de fase).
   - Confirma al usuario que la fase está aprobada y lista para avanzar.
3. **Si ALGO falla:**
   - Revisa si existe `TEST_REPORT.md` para leer el número de intento anterior; si no existe, inicia en `Intento: 1/3`. Si ya falló 3 veces (`3/3`), **DETENTE** y escala el problema al usuario.
   - Escribe/actualiza `TEST_REPORT.md` con:
     - `Intento: X/3`
     - Comando que falló.
     - Archivo, línea exacta y traceback/mensaje de error.
     - Diagnóstico breve para que el Programador lo corrija.

#### Para Fase 5 (Auditoría y nuevos tests):
1. Audita todo el código refactorizado del backend y frontend.
2. Implementa los nuevos tests unitarios y de integración planificados en `REFACTOR_PLAN.md` (y cualquier caso borde crítico que detectes en modelos consolidados, endpoints o funciones de DB).
3. Ejecuta toda la suite de tests hasta que pase en verde. Si detectas un bug real en el código de producción (y no en tus tests), repórtalo en `TEST_REPORT.md` siguiendo la misma regla de máximo 3 intentos.
4. Cuando toda la suite pase, haz `git add . && git commit -m "test: add comprehensive test suite after refactor"`.