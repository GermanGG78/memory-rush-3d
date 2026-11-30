@echo off
cd /d "%~dp0"
where python >nul 2>nul
if %errorlevel%==0 (
  echo Abre http://localhost:8000 en Chrome, Edge o Firefox
  start "" http://localhost:8000
  python -m http.server 8000
) else (
  echo Python no esta instalado o no esta en PATH.
  echo Abre esta carpeta en VS Code y selecciona Open with Live Server en index.html.
  pause
)
