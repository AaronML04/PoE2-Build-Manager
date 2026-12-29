@echo off
setlocal EnableExtensions
set "TARGET=%~dp0"
if not exist "%TARGET%app.pyw" if not exist "%TARGET%PoE2BuildManager.exe" set "TARGET=%USERPROFILE%\PoE2_Build_Manager_V1.1\"
if not exist "%TARGET%" (
  echo No se encontro la carpeta de la aplicacion.
  echo Mueve Actualizar.cmd a la carpeta PoE2_Build_Manager y vuelve a abrirlo.
  pause
  exit /b 1
)
cd /d "%TARGET%"
echo Actualizando PoE II Build Manager en "%CD%"
tasklist /FI "IMAGENAME eq PoE2BuildManager.exe" | findstr /I /C:"PoE2BuildManager.exe" >nul
if not errorlevel 1 (
  echo Cierra la aplicacion antes de actualizar.
  pause
  exit /b 1
)
where git >nul 2>nul
if errorlevel 1 (
  echo Necesitas Git for Windows: https://git-scm.com/download/win
  pause
  exit /b 1
)
where py >nul 2>nul
if not errorlevel 1 (
  set "PY=py -3"
) else (
  set "PY=python"
)
%PY% -c "import tkinter" >nul 2>nul
if errorlevel 1 (
  echo Necesitas Python 3 con Tkinter.
  pause
  exit /b 1
)
set "STAGE=%TEMP%\PoE2Update-%RANDOM%-%RANDOM%"
if exist "%STAGE%" goto fail
git clone --depth 1 --single-branch --branch develop "https://github.com/AaronML04/PoE2-Build-Manager.git" "%STAGE%"
if errorlevel 1 goto fail
pushd "%STAGE%"
%PY% -m unittest -q
if errorlevel 1 (
  popd
  goto fail
)
popd
for %%F in (app.pyw manager.py test_manager.py app.ico Abrir.cmd Crear_EXE.cmd Restablecer.cmd reset_data.py README.md LEEME.md) do (
  if not exist "%STAGE%\%%F" goto fail
)
for %%F in (app.pyw manager.py test_manager.py app.ico Abrir.cmd Crear_EXE.cmd Restablecer.cmd reset_data.py README.md LEEME.md) do (
  copy /Y "%STAGE%\%%F" "%TARGET%%%F" >nul
  if errorlevel 1 goto fail
)
if /I not "%~f0"=="%TARGET%Actualizar.cmd" (
  copy /Y "%~f0" "%TARGET%Actualizar.cmd" >nul
  if errorlevel 1 goto fail
)
call "%TARGET%Crear_EXE.cmd" /quiet
if errorlevel 1 goto fail
git -C "%STAGE%" rev-parse HEAD > "%TARGET%.installed-revision"
rmdir /S /Q "%STAGE%"
echo.
echo Aplicacion actualizada correctamente.
echo Abre PoE2BuildManager.exe.
echo Para dejar tu biblioteca vacia, ejecuta Restablecer.cmd.
pause
exit /b 0
:fail
echo.
echo No se pudo completar la actualizacion. No se ha restablecido tu biblioteca.
echo Si Git solicita iniciar sesion, utiliza la cuenta AaronML04.
echo Revisa el error anterior. No borres la carpeta de datos.
pause
exit /b 1
