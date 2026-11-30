# Evidencias de validación — no inventar resultados

**Última preparación de este paquete:** 12 de noviembre de 2026.

## Evidencias automáticas disponibles

| ID | Prueba / evidencia | Estado | Ubicación |
|---|---|---|---|
| AT-01 | Pruebas lógicas (13/13) | Verificado con Node en entorno de creación | `tests/engine.test.mjs`; volver a ejecutar `npm test` en tu equipo |
| AT-02 | Integridad sintáctica JS | Verificado por `node --check` | `src/*.js` |
| AT-03 | Archivos Ogg | Archivos originales incluidos; reproducción en navegador por verificar | `assets/audio` |
| AT-04 | SQL/RLS y RPC | Archivo generado; NO ejecutado en Supabase real | `sql/01_supabase_memory_rush.sql` |

## Evidencias que DEBES completar y adjuntar después de la instalación

| ID | Acción real | Captura o registro sugerido | Estado inicial |
|---|---|---|---|
| EV-01 | Menú principal visible en navegador | `evidencias/01_menu.png` | Pendiente |
| EV-02 | Nivel 1: tablero 4×4 y tiempo 02:00 | `evidencias/02_nivel1.png` | Pendiente |
| EV-03 | Dos cartas iguales se mantienen descubiertas | `evidencias/03_pareja.png` | Pendiente |
| EV-04 | Pausa / reanuda con mismo tiempo | `evidencias/04_pausa.png` | Pendiente |
| EV-05 | Tablero 6×6 y 8×8 legible (dos capturas) | `evidencias/05_niveles.png` | Pendiente |
| EV-06 | Supabase SQL Editor sin errores; 3 tablas | `evidencias/06_supabase_tablas.png` | Pendiente |
| EV-07 | Primera sesión remota terminada y `partidas` con 1 fila | `evidencias/07_partida1_sql.png` | Pendiente |
| EV-08 | Segunda sesión remota terminada; 2 filas reales | `evidencias/08_partida2_sql.png` | Pendiente |
| EV-09 | Ranking obtiene datos reales y muestra orden | `evidencias/09_ranking.png` | Pendiente |
| EV-10 | Manejo de red desconectada y recuperación | `evidencias/10_error_red.png` | Pendiente |
| EV-11 | GitHub README, URL e historial real de commits | `evidencias/11_github.png` | Pendiente |
| EV-12 | Cambio docente implementado con regresión | `evidencias/12_cambio.png` | Pendiente |

Escribir aquí la URL del repositorio GitHub cuando exista: **[PENDIENTE]**.

Anotar fecha, navegador, sistema, resultado observado (aprobado/rechazado) y evidencia real por prueba. Una captura de boceto es referencia de diseño, **no** acredita funcionalidad ejecutada.
