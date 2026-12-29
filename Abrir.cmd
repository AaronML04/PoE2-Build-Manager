@echo off
cd /d "%~dp0"
if exist "PoE2BuildManager.exe" (
  start "" "%~dp0PoE2BuildManager.exe"
  exit /b
)
where py >nul 2>nul
if not errorlevel 1 (
  py -3 -c "import tkinter" >nul 2>nul
  if not errorlevel 1 (
    start "" pyw -3 "%~dp0app.pyw"
    exit /b
  )
)
where python >nul 2>nul
if not errorlevel 1 (
  python -c "import tkinter" >nul 2>nul
  if not errorlevel 1 (
    start "" pythonw "%~dp0app.pyw"
    exit /b
  )
)
echo No se ha encontrado Python 3 con Tkinter.
echo Instala Python desde https://www.python.org/downloads/windows/
echo Marca "Add Python to PATH" durante la instalacion.
pause
