# Guía de GitHub y entrega reproducible

La rúbrica exige repositorio **real** accesible, `README.md`, historial de commits, ramas o colaboración documentada y un cambio solicitado por el docente. La carpeta entregada tiene el código y README preparados, pero **no incluye un enlace GitHub confirmado ni commits atribuidos a personas que no han intervenido**.

## Estructura de documentación entregable

- `README.md`: propósito, dependencias, requisitos de red y ejecución.
- `docs/GDD_Memory_Rush_3D_Puntos_1_al_12.docx`: GDD acumulativo (1–6 originales + 7–12 de implementación).
- `docs/GDD_Puntos_7_al_12_Anexo.docx`: puntos nuevos por si el estudiante desea pegarlos al documento anterior.
- `docs/diagramas/`: arquitectura, componentes, modelo entidad-relación, casos de uso y flujo de partida.
- `docs/bocetos/`: bocetos originales de pantallas y tableros de los puntos 4 y 5.
- `sql/01_supabase_memory_rush.sql`: tablas, políticas y funciones.
- `tests/engine.test.mjs`: 13 pruebas automatizadas con `node --test`.
- `evidencias/REGISTRO_PRUEBAS.md`: matriz de evidencia, para rellenar con resultados reales.
- `docs/CAMBIO_DOCENTE.md`: plantilla de solicitud, cambio y regresión.

## Commits / ramas sugeridos (no afirmar que ya existen)

1. `feat: memoria 3d con tres niveles y puntuación` — juego y motor.
2. `feat: persistencia nube con Supabase RPC` — SQL y adaptador.
3. `test: casos de reglas de juego` — pruebas.
4. `docs: GDD arquitectura y evidencias` — diagramas y Word.
5. `fix: cambio solicitado por el docente` — solo tras recibirlo e implementarlo.

Usar una rama `feature/<nombre>` por cada cambio si trabajan dos o más personas. Registrar autor real del commit. No colocar contraseñas, tokens secretos ni información de alumnos en documentación pública.

## Demostración / control de integridad

- Verificar que todo el ZIP se descomprime y permite iniciar la aplicación con Live Server.
- Verificar que `npm test` retorna 13 pruebas correctas.
- Verificar que las capturas de `evidencias/` son del juego real y de la base conectada, nunca bocetos.
- Verificar que el repositorio contiene los archivos, las ramas y README y que el profesor puede entrar.
- Verificar el estado SQL en la instancia de nube real y que la tabla `partidas` incluye dos ejecuciones.
- Verificar que el ranking no muestra datos de demostración si no hay nube.
