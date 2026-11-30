# Guía paso a paso de entrega — Memory Rush 3D

## A. Ejecutar y comprobar el juego en tu computadora

1. Descarga el ZIP y extrae todo, sin mover archivos individuales de sus carpetas.
2. Conecta la computadora a internet (se necesita para obtener Three.js desde CDN).
3. En Windows, haz doble clic en `iniciar_windows.bat`. Si aparece "python no existe", instala Python desde https://www.python.org/downloads/ marcando "Add Python to PATH" o utiliza VS Code + extensión Live Server sobre `index.html`.
4. Abre `http://localhost:8000` (no `file://`). Debe aparecer Memory Rush 3D.
5. Introduce `JugadorPrueba01`, presiona Jugar. Comienza el nivel 1, 4×4, 02:00.
6. Haz clic en dos cartas. Comprueba que si son diferentes se cierran tras 0.9 s, y que si coinciden quedan descubiertas.
7. Presiona **P**: comprueba que el reloj se detiene. Reanuda con **Esc** o botón Continuar.
8. Pulsa **M** y modifica música/efectos en ♫. El juego debe seguir funcionando sin audio.
9. Para la prueba de derrota puedes dejar que corran los 120 segundos del nivel 1, después anota la puntuación que muestre.

## B. Crear la base de datos REAL en la nube (obligatorio)

**No reutilices la base `sportpulse` ni tu Ubuntu de otro proyecto:** este trabajo es **Memory Rush 3D**, y su persistencia es independiente en **PostgreSQL de Supabase**.

1. En el navegador ingresa a `https://supabase.com` y haz clic en **Start your project** o Sign up. Regístrate o entra.
2. Crea una organización gratuita si la interfaz te lo solicita. En **New project**, escribe `memory-rush-3d`, elige contraseña sólida de base de datos, región cercana y espera la creación.
3. Dentro de tu proyecto entra en **SQL Editor** → **New query**.
4. Abre en VS Code el archivo `sql/01_supabase_memory_rush.sql` de esta entrega. Copia **todo** el SQL en la nueva consulta. Presiona **Run** y verifica que no reporte errores.
5. Ve a **Table Editor**. Deben existir `jugadores`, `sesiones` y `partidas`. Al comenzar están vacías.
6. Abre la configuración de API: **Project Settings / API Keys**, según la versión del panel. Ubica **Project URL**, normalmente `https://xxxxxxxxxxxx.supabase.co`, y **Publishable key**, que empieza por `sb_publishable_`.
7. Abre `src/config.js` en VS Code y cambia:
   ```js
   export const config = {
     supabaseUrl: 'https://TU_PROYECTO.supabase.co',
     publishableKey: 'sb_publishable_TU_CLAVE_PUBLICA',
     defaultMode: 'auto'
   };
   ```
   No agregues nunca `sb_secret_...` ni `service_role` al frontend, GitHub, informes, capturas o chats.
8. Guarda y reinicia tu servidor local o recarga la pestaña. En el encabezado aparece **Nube disponible**.
9. En el menú escribe alias y comprueba que **NO** está marcada la casilla "Jugar solo en modo práctica". Pulsa Jugar.
10. Tras iniciar, abre Table Editor → `sesiones`. Debe aparecer la sesión en curso y su alias. Si no, abre F12 → Console y Network, comprueba el estado y que el SQL se ejecutó.
11. Para forzar un resultado legítimo, no manipules la puntuación: deja terminar el reloj de nivel 1 sin completar las parejas. El servidor registrará una **derrota** y guardará su puntuación válida.
12. Abre **Ranking mundial**. Debe figurar el alias y puntuación real. En Table Editor → `partidas` debe aparecer una fila nueva con `id_jugador`, `puntuacion`, `nivel_alcanzado`, `fecha_partida` y `resultado`.
13. Para la segunda ejecución crea otra partida con alias diferente, comete un número de errores distinto y deja terminar. Refresca el ranking; debe haber dos registros. Captura Table Editor y la pantalla de ranking.
14. Para probar reinicio y abandono, comienza otra partida, presiona Pausa → Abandonar; no debe insertarse en `partidas`. Si deseas confirmar desde SQL Editor, ejecuta:
   ```sql
   SELECT j.alias, p.puntuacion, p.nivel_alcanzado, p.fecha_partida, p.resultado
   FROM public.partidas p JOIN public.jugadores j ON j.id=p.id_jugador
   ORDER BY p.puntuacion DESC, p.fecha_partida ASC LIMIT 10;
   ```
15. En una sesión de prueba desconecta temporalmente Wi-Fi después de abrir el juego, intenta refrescar Ranking y toma captura del mensaje de error. Reconecta e inténtalo de nuevo; no deben mostrarse resultados ficticios.

**Nota técnica:** La API remota, los movimientos y el cálculo del puntaje se ejecutan del lado de PostgreSQL. La clave publicable solo identifica a la aplicación y no a una persona. El alias no es una cuenta con contraseña: otra persona puede usar el mismo alias. Para autenticación individual se necesitaría Supabase Auth en una versión futura.

## C. Probar con Node y obtener evidencias

1. Instala Node.js 18 o superior desde https://nodejs.org si hace falta.
2. Desde VS Code abre una terminal en la carpeta `Memory_Rush_3D_Final`.
3. Ejecuta `npm test`. Deben finalizar sin fallos las 13 pruebas del motor local.
4. Toma captura de la terminal, de la pantalla de inicio, del tablero 4×4 y de su estado de pausa.
5. Prueba el menú Ranking sin conexión: debe mostrar un aviso, no puntuaciones inventadas.
6. Captura la partida remota, su ranking y Table Editor con una fila real. Registra el nombre de evidencia y el resultado en `evidencias/REGISTRO_PRUEBAS.md`.
7. Abre el juego desde Chrome y Edge o Firefox, vuelve a probar clics, pausa y lectura de 8×8. Ajusta zoom al 90 % si el viewport de tu PC es pequeño.

## D. Publicar código y documentación en GitHub

1. Inicia sesión en GitHub https://github.com.
2. Crea un repositorio NUEVO llamado `memory-rush-3d`; selecciona visibilidad que permita al profesor revisar (normalmente Public, si el docente así lo solicita).
3. No marques "Add README" si vas a subir el que entregué, para evitar conflictos.
4. Si tienes Git en Windows: abre Git Bash en la carpeta del proyecto y ejecuta:
   ```bash
   git init
   git add .
   git commit -m "feat: memoria 3D tres niveles y base de nube"
   git branch -M main
   git remote add origin https://github.com/TU_USUARIO/memory-rush-3d.git
   git push -u origin main
   ```
   Sustituye `TU_USUARIO`; GitHub te pedirá iniciar sesión por navegador o token de acceso (nunca pegues la contraseña en comandos). Si el origen existe, usa `git remote set-url origin URL`.
5. Tras editar alguna cosa (por ejemplo, configuración de audio o un texto), guarda `git add .`, `git commit -m "docs: mejora instrucciones"`, `git push`.
6. Ve a la página del repositorio, copia su URL real, añádela a la portada del GDD y en `evidencias/REGISTRO_PRUEBAS.md`.
7. Para colaboración, abre **Settings → Collaborators** e invita a los compañeros reales; que acepten y hagan un commit verificable. No inventes integrantes ni commits.
8. Si vas a publicar la página con GitHub Pages: Settings → Pages → Deploy from branch → `main` / root. La URL real la asigna GitHub. Verifica que el CDN Three.js y Supabase funcionen desde HTTPS y que se carguen las rutas relativas `./`.

## E. Preparación de la demostración final del profesor (PASO 1–PASO 6)

1. Mostrar el alias y pulsar Jugar. Señalar el tablero 3D, puntaje y tiempo.
2. Descubrir dos cartas, demostrar coincidencia y error, y explicar +100 y −20.
3. Enseñar la puntuación real de esa sesión en PostgreSQL (si se terminó) con SQL Editor o Table Editor.
4. Regresar a Inicio → Ranking y actualizar. Identificar el nuevo registro.
5. Simular error desconectando internet y refrescando Ranking. Mostrar error legible; reconectar y recuperar.
6. Atender el cambio que el docente solicite, documentarlo, aplicarlo y ejecutar una regresión; usar `docs/CAMBIO_DOCENTE.md`.

## F. Qué NO está confirmado hasta que tú lo ejecutes

- Proyecto Supabase creado, SQL ejecutado y backend remoto conectado.
- Acceso real desde internet y prueba de base de datos remota, registros de 2 ejecuciones.
- Ranking real, capturas de navegador y consultas, prueba de error real.
- Repositorio GitHub subido, colaboradores y ramas verificables.
- Solicitud de modificación del docente (no podemos adivinarla).
- Prueba cruzada de navegadores y demostración en tu dispositivo.

Cuando realices cada punto, guarda la captura correspondiente y marca el registro. **Nunca inventes una URL, captura, commit o tabla con resultados ficticios para la entrega.**
