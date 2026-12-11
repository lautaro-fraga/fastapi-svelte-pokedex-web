---
description: Reglas globales de ownership, convenciones y límite de iteraciones para el refactor
---

# Reglas Estrictas del Proyecto

## 1. Propiedad de Archivos (Ownership)
- **Programador:** Solo modifica código fuente de aplicación. **TIENE PROHIBIDO crear nuevos tests.** Solo puede actualizar rutas de `import` en tests ya existentes si renombra o mueve un archivo.
- **Tester:** Solo crea o modifica archivos de pruebas y el archivo puente `TEST_REPORT.md`. **TIENE PROHIBIDO modificar código de producción.**

## 2. Circuit Breaker (Límite Anti-Bucle)
- Existe un **máximo estricto de 3 intentos de corrección** por fase entre Tester y Programador.
- El archivo `TEST_REPORT.md` lleva el contador de intentos (`Intento: X/3`). Si llega a `3/3` y las pruebas o el build siguen fallando, ambos agentes deben **DETENERSE** y pedir intervención del usuario.

## 3. Estándares del Refactor
- **Idioma:** Todo código nuevo o refactorizado debe quedar 100% en inglés (variables, funciones, clases, docstrings, comentarios, nombres de archivos/carpetas), respetando únicamente los archivos reservados de SvelteKit (`+page.svelte`, `+layout.svelte`, `+server.ts`, etc.).
- **Progreso secuencial:** No se avanza de fase hasta que los tests y type-checks de la fase actual pasen en verde y se haya hecho commit.