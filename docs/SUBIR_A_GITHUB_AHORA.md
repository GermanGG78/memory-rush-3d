# Subir Memory Rush 3D al repositorio ya creado

**Repositorio confirmado:** `GermanGG78/memory-rush-3d` (privado, rama `main`, vacío al 17 de noviembre de 2026).

## Windows: opción sencilla

1. Descomprime `memory-rush-3d-listo-para-subir.zip`.
2. Entra a la carpeta **memory-rush-3d** que contiene `index.html`, `src/`, `docs/`, `assets/` y `publicar_github_windows.bat`.
3. Si no tienes Git, instálalo en https://git-scm.com/downloads/win y vuelve a abrir la carpeta.
4. Ejecuta `publicar_github_windows.bat` y revisa la lista de archivos antes de confirmar.
5. Si Git pide identidad de autor, abre la terminal en la carpeta y ejecuta:

   ```bash
   git config --global user.name "GermanGG78"
   git config --global user.email "TU_CORREO_ASOCIADO_A_GITHUB"
   ```

6. Repite el archivo `.bat`. Si te solicita iniciar sesión, hazlo desde la ventana de autenticación de GitHub; no pegues tokens en la terminal o documentos.
7. Entra al repositorio para verificar `src/`, `assets/audio/`, `sql/`, `docs/`, `tests/` y `.github/workflows/pruebas.yml`.
8. En **Actions**, confirma que la prueba automática termine en verde.

## Alternativa: terminal de VS Code

Desde la carpeta `memory-rush-3d`:

```bash
git init
git branch -M main
git add .
git status
git commit -m "feat: publicacion inicial de Memory Rush 3D"
git remote add origin https://github.com/GermanGG78/memory-rush-3d.git
git push -u origin main
```

Si `origin` ya existe, omite `git remote add origin`. Si el servidor indica que hay nuevos commits remotos, no fuerces el push: revisa los cambios primero.

## Después de subir

- Revisa las cinco tareas de GitHub **Issues #1 a #5** (H1–H5) y adjunta evidencias auténticas al avanzar.
- Conecta Supabase siguiendo `docs/GUIA_PASO_A_PASO.md`; el ranking remoto todavía no está validado en una nube real.
- No publiques claves `service_role`, `sb_secret_*`, contraseñas ni `.env`.
- Para dar acceso al profesor en este repositorio privado, usa **Settings → Collaborators → Add people**.
