@echo off
setlocal
cd /d "%~dp0"
echo Cierra PoE2BuildManager.exe y Path of Exile 2 antes de continuar.
tasklist /FI "IMAGENAME eq PoE2BuildManager.exe" | findstr /I /C:"PoE2BuildManager.exe" >nul
if not errorlevel 1 (
  echo Cierra el gestor antes de restablecer.
  pause
  exit /b 1
)
where py >nul 2>nul
if not errorlevel 1 (
  py -3 reset_data.py
) else (
  python reset_data.py
)
pause
