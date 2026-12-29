@echo off
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
  set "PY=py -3"
) else (
  set "PY=python"
)
%PY% -c "import tkinter" >nul 2>nul
if errorlevel 1 goto missing
%PY% -m venv ".buildenv"
if errorlevel 1 goto fail
".buildenv\Scripts\python.exe" -m pip install pyinstaller tkinterdnd2
if errorlevel 1 goto fail
".buildenv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --windowed --collect-all tkinterdnd2 --icon "app.ico" --add-data "app.ico;." --name PoE2BuildManager --distpath "." app.pyw
if errorlevel 1 goto fail
echo.
echo EXE creado correctamente: PoE2BuildManager.exe
echo Puedes abrirlo sin instalar Python en otro PC Windows compatible.
if /I not "%~1"=="/quiet" pause
exit /b 0
:missing
echo Instala Python 3 con Tkinter desde https://www.python.org/downloads/windows/
if /I not "%~1"=="/quiet" pause
exit /b 1
:fail
echo No se pudo crear el ejecutable. Revisa los errores anteriores.
if /I not "%~1"=="/quiet" pause
exit /b 1
