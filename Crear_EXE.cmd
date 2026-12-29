@echo off
setlocal EnableExtensions
set "ROOT=%~dp0"
cd /d "%ROOT%"
set "WORK="
where py >nul 2>nul
if not errorlevel 1 (
  set "PY=py -3"
) else (
  set "PY=python"
)
%PY% -c "import tkinter" >nul 2>nul
if errorlevel 1 goto missing
set "CANDIDATE=%TEMP%\PoE2Compiler-%RANDOM%-%RANDOM%"
if exist "%CANDIDATE%" goto fail
mkdir "%CANDIDATE%" >nul 2>nul
if errorlevel 1 goto fail
set "WORK=%CANDIDATE%"
> "%WORK%\.poe2-build-manager-compiler" echo PoE2BuildManager
set "PIP_NO_CACHE_DIR=1"
set "PYINSTALLER_CONFIG_DIR=%WORK%\cache"
%PY% -m venv "%WORK%\venv"
if errorlevel 1 goto fail
"%WORK%\venv\Scripts\python.exe" -m pip install pyinstaller tkinterdnd2
if errorlevel 1 goto fail
"%WORK%\venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --windowed --collect-all tkinterdnd2 --icon "%ROOT%app.ico" --add-data "%ROOT%app.ico;." --name PoE2BuildManager --workpath "%WORK%\build" --specpath "%WORK%\spec" --distpath "%WORK%\dist" "%ROOT%app.pyw"
if errorlevel 1 goto fail
%PY% "%ROOT%manager.py" --install-exe "%WORK%\dist\PoE2BuildManager.exe" "%ROOT%PoE2BuildManager.exe"
if errorlevel 1 goto fail
call :cleanup
echo.
echo EXE creado correctamente: PoE2BuildManager.exe
echo Los archivos de compilacion temporales se han retirado.
if /I not "%~1"=="/quiet" pause
exit /b 0
:missing
echo Instala Python 3 con Tkinter desde https://www.python.org/downloads/windows/
if /I not "%~1"=="/quiet" pause
exit /b 1
:fail
call :cleanup
echo No se pudo crear el ejecutable. Revisa los errores anteriores.
if /I not "%~1"=="/quiet" pause
exit /b 1
:cleanup
if defined WORK if exist "%WORK%\.poe2-build-manager-compiler" rmdir /S /Q "%WORK%"
exit /b 0
