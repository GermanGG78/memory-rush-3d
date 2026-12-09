# SC-01 — Ajuste de dificultad del tercer nivel

**Solicitud:** el 23 de noviembre de 2026 un jugador reportó que el nivel 3 (8 × 8, 32 parejas) era casi imposible de completar.

## Antes y después

| Regla | Antes | Después |
|---|---:|---:|
| Tablero final | 8×8, 32 parejas | 8×8, 32 parejas |
| Tiempo máximo | 480 s (08:00) | 720 s (12:00) |
| Visibilidad de error nivel 3 | 900 ms | 1,500 ms |
| Tiempo niveles 1 y 2 | 120 y 270 s | Sin cambios |
| Puntuación máxima teórica | 7,540 | 8,020 |

## Implementación
- `src/engine.js`: ajustes de temporizador y visibilidad de errores en modo local.
- `src/main.js`: actualización de refresco del tablero.
- `sql/01_supabase_memory_rush.sql`: instalación nueva con reglas actualizadas.
- `sql/03_ajuste_nivel_3_EXISTENTE.sql`: migración para **bases ya instaladas**, sin borrar partidas.
- `tests/engine.test.mjs`: 15 pruebas unitarias, incluidas dos de regresión.

## Verificación
Pruebas unitarias de fuente preparada: **15 aprobadas, 0 fallidas**. Verificar nuevamente el resultado del workflow de GitHub Actions sobre este cambio. Para pruebas del navegador y de Supabase, anexar capturas auténticas a `evidencias/REGISTRO_PRUEBAS.md`; no se afirma que la migración remota haya sido ejecutada.

## Trazabilidad
Solicitud: GitHub Issue #6. Revisión de cambios: Pull Request asociado a la rama `fix/balance-nivel-3`. Cambio solicitado por un jugador, **no** por el docente.
