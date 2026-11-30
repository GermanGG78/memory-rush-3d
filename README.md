# Memory Rush 3D — Entrega técnica v2.0

Juego web de memoria con **Three.js r0.187.0**, JavaScript, 3 niveles (4×4, 6×6, 8×8), música y efectos Ogg, puntuación exacta y clasificación remota de los 10 mejores resultados. Incluye motor de **práctica local** y modo oficial con validación de jugadas y cálculo de puntuación en **Supabase PostgreSQL**.

> **Estado honesto:** el juego, las reglas locales, el esquema y endpoints de nube y los documentos están preparados. Para tener ranking REAL y demostrar persistencia se debe crear un proyecto de Supabase, ejecutar `sql/01_supabase_memory_rush.sql`, configurar `src/config.js` y completar las pruebas presenciales. La nube todavía **no se probó en una instancia real**. El render de Three.js se carga desde CDN, de modo que se necesita internet para iniciar incluso en práctica local; práctica local significa sin base de datos, no necesariamente sin internet.

## Iniciar la versión jugable

1. Descomprime `Memory_Rush_3D_Entrega_Final.zip`.
2. En **Windows** ejecuta `iniciar_windows.bat`, o abre la carpeta en VS Code con **Live Server**. En Linux/macOS ejecuta `./iniciar_linux.sh`.
3. Abre **http://localhost:8000** en Chrome, Edge o Firefox con internet. No abras `index.html` con doble clic como `file://`.
4. Escribe un alias de 3 a 20 caracteres. Pulsa **Jugar ahora**.
5. Hasta configurar Supabase se inicia la **práctica local** (sin guardado ni ranking). Esta modalidad permite comprobar cartas, puntos, derrota, victoria, pausa y sonidos.
6. **P** o **Esc** pausa/reanuda; **M** silencia. El menú ♫ regula música y efectos por separado. Los ajustes se guardan en `localStorage` del navegador.

## Reglas oficiales (GDD 1–6 conservado)

| Nivel | Tablero | Parejas | Tiempo |
|---|---|---|---|
| Fácil | 4×4 | 8 | 120 s |
| Medio | 6×6 | 18 | 270 s |
| Difícil | 8×8 | 32 | 480 s |

- Se destapan **exactamente dos cartas distintas** por intento. Cada figura aparece en dos cartas.
- Coincidencia: quedan descubiertas, suman 100 puntos.
- Error: se descuenta 20, se muestran 0.9 segundos y vuelven al reverso; no se permiten clics nuevos durante el bloqueo.
- Al terminar un nivel: +2 puntos por cada segundo entero sobrante; se carga el siguiente tablero con su reloj completo.
- `P = max(0, 100 × aciertos − 20 × errores + 2 × segundos restantes bonificados)`; límite teórico 7,540.
- Sin vidas. Se pierde al acabar un tiempo de nivel; se gana al completar los tres. Reiniciar empieza en nivel 1. Abandonar al menú no registra una puntuación.

## Carpeta del proyecto

```
index.html                      Interfaz de juego
styles/main.css                 Diseño y adaptación a pantalla
src/main.js                     Navegación, HUD, controles y eventos
src/threeBoard.js               Tablero tridimensional en Three.js + raycasting
src/engine.js                   Reglas puras y práctica local
src/audio.js                    12 recursos de audio Ogg Vorbis
src/cloud.js                    Adaptador HTTPS a API RPC de Supabase
src/config.js                   URL de nube y clave PUBLICABLE (lo completa el usuario)
assets/audio/musica/            Cuatro pistas originales
assets/audio/efectos/           Ocho efectos originales
sql/01_supabase_memory_rush.sql Tablas, seguridad RLS y lógica autoritativa del servidor
tests/engine.test.mjs           13 pruebas automatizadas
scripts/make_diagrams.py        Regenera los diagramas
fuentes/generar_audio.py        Fuente de audios originales
docs/                           Manuales, GDD, diagramas y bocetos
evidencias/                     Plantillas para pruebas y capturas REALES
```

## Realizar la integración real en nube

**Lee `docs/GUIA_PASO_A_PASO.md` de principio a fin.** Paso resumido:

1. Entra a https://supabase.com, crea cuenta si hace falta y un proyecto.
2. Abre **SQL Editor**, pega el contenido completo de `sql/01_supabase_memory_rush.sql` y ejecútalo una vez.
3. En **Settings > API Keys** copia **Publishable key**, que comienza `sb_publishable_...` (no uses `Secret` ni `service_role`). En la sección de configuración copia **Project URL** `https://<ref>.supabase.co`.
4. Abre `src/config.js` en VS Code, llena `supabaseUrl` y `publishableKey` con esos dos datos públicos. Guarda.
5. Inicia el sitio de nuevo. El encabezado mostrará **Nube disponible**. **Desmarca modo práctica** y comienza a jugar.
6. Para comprobar un guardado real, deja que se agote el tiempo del primer nivel. Luego abre Ranking, comprueba que sale la partida y verifica en **Table Editor > partidas** la fila almacenada. Abandonar **no** debe crear una fila.
7. Realiza las evidencias exigidas en la guía: dos ejecuciones, navegación y fallo de conexión simulado. No inventes capturas, puntuaciones ni direcciones URL.

El servicio puede devolver errores de CORS/red, cuota, permisos o SQL; para diagnóstico abre `F12 > Console/Network`, verifica el proyecto y consulta los mensajes de error. Nunca desactives la seguridad ni publiques una clave secreta para resolverlo.

## Validación local

```
node --version
npm test
```

No se instala ningún paquete npm para las pruebas. La batería comprueba 13 comportamientos de las reglas. El render 3D depende de conectividad con el CDN de Three.js. Las pruebas de nube, navegadores y GitHub necesitan realizarse en el equipo del alumno y documentarse; no se incluyen resultados falsos.

## Repositorio GitHub previsto

**Nombre del repositorio:** `memory-rush-3d` · **Cuenta:** `GermanGG78`.
El repositorio remoto `GermanGG78/memory-rush-3d` ya fue creado (privado). Su contenido deberá publicarse desde la computadora con `publicar_github_windows.bat` o siguiendo `docs/SUBIR_A_GITHUB_AHORA.md`. Consulta **`docs/SUBIR_A_GITHUB_AHORA.md`** para subir todos los archivos y comprobar GitHub Actions. El paquete incluye un flujo `.github/workflows/pruebas.yml` que ejecutará las pruebas después de publicar el código. Recomendamos repositorio privado porque el GDD incluye información académica.

## Publicar en GitHub

Consulta `docs/GITHUB_Y_ENTREGA.md`. Debes subir el contenido de esta carpeta, no el ZIP, a **tu repositorio real**. Nunca subas `sb_secret_*`, `service_role`, contraseñas ni un archivo `.env`. La clave publicable no es secreta, pero es importante mantener los privilegios restringidos mediante las políticas SQL.

## Licencias

- Three.js: MIT (https://github.com/mrdoob/three.js/blob/master/LICENSE).
- Música y efectos de `assets/audio/`: recursos originales generados para el proyecto; se adjunta fuente `fuentes/generar_audio.py`. El equipo deberá decidir la licencia de sus propias pistas al publicar.
- Los símbolos de cartas, escenarios, textos y CSS fueron creados como parte de esta versión; los bocetos anteriores se conservan en `docs/bocetos`.
- **No se deben utilizar logotipos, música o imágenes de terceros sin verificar la licencia.**

**Preparado para el GDD y la demostración académica. La evidencia real de nube, repositorio y solicitud de cambio del docente aún requiere las acciones documentadas.**
