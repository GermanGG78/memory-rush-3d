@echo off
setlocal
cd /d "%~dp0"
echo ===================================================
echo  MEMORY RUSH 3D - PUBLICACION EN GITHUB
 echo ===================================================
echo Repositorio: GermanGG78/memory-rush-3d (PRIVADO)
echo Se incluiran codigo, audio, documentos y diagramas.
echo No se deben incluir contrasenas ni claves secretas.
echo.
where git >nul 2>nul
if errorlevel 1 (
  echo ERROR: Git no esta instalado o no esta en PATH.
  echo Instala Git desde https://git-scm.com/downloads/win
  pause
  exit /b 1
)
if exist .env (
  echo ERROR: Se detecto un archivo .env. Revisalo antes de publicar.
  pause
  exit /b 1
)
if not exist .git git init
if errorlevel 1 goto failed
git branch -M main
if errorlevel 1 goto failed
git add .
if errorlevel 1 goto failed
echo.
echo REVISA LA LISTA DE ARCHIVOS A PUBLICAR:
git status --short
 echo.
choice /C SN /M "Quieres crear el commit y subir estos archivos"
if errorlevel 2 exit /b 0
git diff --cached --quiet
if errorlevel 1 (
  git commit -m "feat: publicacion inicial de Memory Rush 3D"
  if errorlevel 1 (
    echo ERROR: No se pudo crear el commit. Configura tu identidad Git.
    echo git config --global user.name "GermanGG78"
    echo git config --global user.email "jorge09.may@gmail.com"
    pause
    exit /b 1
  )
)
git remote get-url origin >nul 2>nul
if errorlevel 1 git remote add origin https://github.com/GermanGG78/memory-rush-3d.git
if errorlevel 1 goto failed
git push -u origin main
if errorlevel 1 goto failed
echo.
echo PUBLICACION FINALIZADA. Verifica https://github.com/GermanGG78/memory-rush-3d
pause
exit /b 0
:failed
echo.
echo Hubo un error. No pegues contrasenas ni tokens aqui.
echo Revisa la salida y vuelve a intentarlo.
pause
exit /b 1
