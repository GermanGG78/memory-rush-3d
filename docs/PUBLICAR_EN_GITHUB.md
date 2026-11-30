# Publicación del proyecto en GitHub — cuenta GermanGG78

**Situación actual:** este paquete está preparado para publicarse, pero su inclusión en el ZIP no significa que el repositorio remoto se haya creado ni que el profesor tenga acceso. Las acciones deben comprobarse en GitHub.

## Paso A. Crear el repositorio (necesario antes de poder subir archivos)

1. Inicia sesión en https://github.com/new usando la cuenta **GermanGG78**.
2. **Repository name:** `memory-rush-3d`.
3. **Description (opcional):** `Juego de memoria 3D en Three.js con tres niveles, audio y persistencia en Supabase`.
4. **Visibility:** selecciona **Private** (recomendado, el GDD conserva nombres y matrículas académicas). Si necesitas que el profesor entre sin invitación, considera publicar una versión que no contenga datos personales.
5. **No marques** `Add a README file`, `Add .gitignore` ni `Choose a license`: ya se proporcionan README y .gitignore, y los recursos originales aún no tienen licencia de redistribución definida.
6. Pulsa **Create repository**.

## Paso B. Subir TODO desde tu equipo (recomendado)

1. Descomprime `memory-rush-3d-preparado.zip`. Entra a la carpeta **memory-rush-3d** (no subas el ZIP como un único archivo).
2. Instala Git para Windows desde https://git-scm.com/downloads/win si no lo tienes. Abre esa carpeta en VS Code o en Terminal/PowerShell.
3. Configura tu identidad real la primera vez (usa el correo asociado a GitHub o su correo `noreply`; no compartas contraseñas):

   ```bash
   git config --global user.name "GermanGG78"
   git config --global user.email "CORREO_DE_TU_CUENTA"
   ```

4. Ejecuta, desde la carpeta que contiene `index.html`:

   ```bash
   git init
   git branch -M main
   git add .
   git status
   git commit -m "feat: entrega inicial de Memory Rush 3D"
   git remote add origin https://github.com/GermanGG78/memory-rush-3d.git
   git push -u origin main
   ```

5. GitHub puede pedir autenticación mediante ventana del navegador o credenciales gestionadas por Git Credential Manager. No pegues contraseñas ni tokens en el código ni en el chat.
6. Abre https://github.com/GermanGG78/memory-rush-3d y verifica que se ven `index.html`, `src/`, `assets/`, `sql/`, `docs/` y `tests/`.
7. Ve a la pestaña **Actions** y revisa que el flujo `Pruebas automáticas de Memory Rush 3D` termine en verde. Si la política de tu repositorio privado lo impide, habilita Actions en Settings según corresponda.

## Paso C. Dar acceso al docente

En el repositorio entra a **Settings → Collaborators / Collaborators and teams → Add people** y añade su **nombre de usuario de GitHub**, cuando te lo proporcione. Verifica que acepte la invitación. No copies la URL de un repositorio privado como si fuera accesible para todo el mundo.

## Paso D. Completar los apartados 11 y 12 de la rúbrica

- Sube cambios reales mediante ramas `feature/<tarea>` y pull requests; cada integrante debe hacer commits de su propio trabajo.
- Rellena `evidencias/REGISTRO_PRUEBAS.md` con capturas auténticas, pruebas de navegador, ranking y base real de Supabase.
- Registra la solicitud de cambio del profesor en `docs/CAMBIO_DOCENTE.md`, su implementación y una prueba de regresión.
- Al entregar, verifica la URL, el historial de commits, `README.md`, diagramas y GDD. No inventes colaboradores, capturas ni datos en la nube.

## Evita publicar secretos y datos personales

`src/config.js` admite solo la **clave publicable** de Supabase. Nunca subas `service_role`, `sb_secret_*`, contraseñas, secretos, `.env` ni cadenas de conexión privadas. Revisa los nombres y matrículas del GDD antes de hacer público el repositorio.
