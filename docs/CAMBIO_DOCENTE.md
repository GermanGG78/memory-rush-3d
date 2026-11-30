# Solicitud de cambio controlado (apartados 10.8 y 12.3)

**No completado todavía: depende de una solicitud concreta del profesor.** Este formato conserva trazabilidad cuando ocurra.

| Campo | Completar después de que el docente indique el cambio |
|---|---|
| Fecha de solicitud | [FECHA REAL] |
| Solicitante | [NOMBRE DOCENTE] |
| Requisito / código afectado | [POR DEFINIR] |
| Comportamiento anterior | [DESCRIBIR] |
| Nuevo comportamiento solicitado | [DESCRIBIR EXACTO] |
| Archivo(s) modificados | [RUTAS] |
| Commit GitHub | [HASH REAL] |
| Prueba de regresión | [CASO / CAPTURA REAL] |
| Estado | Pendiente de solicitud |

## Proceso para responder cuando ocurra

1. Apunta literalmente lo pedido por el docente y acepta el alcance acotado.
2. Crea rama de Git: `git checkout -b fix/cambio-docente`.
3. Modifica el código pertinente sin alterar otras reglas de puntos 1–6.
4. Ejecuta `npm test` y añade un test adicional correspondiente al cambio.
5. Prueba el escenario en Chrome; guarda una captura o grabación real antes/después.
6. Documenta resultado real en el GDD y matriz de evidencias, anota el hash del commit.
7. Publica la rama/PR para revisión; combina tras aprobación.

**Ejemplo ilustrativo, no solicitud real:** si se pide cambiar el texto del mensaje de acierto, edita `src/main.js`, la llamada `showToast('¡Pareja encontrada! +100 puntos')`, prueba que la puntuación continúa intacta, documenta y comitea. Este ejemplo **no cuenta** como el cambio que solicite el docente.
