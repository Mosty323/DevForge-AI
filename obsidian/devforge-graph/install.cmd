@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python 3 fehlt. Installiere Python 3.9 oder neuer, dann starte diese Datei erneut.
    pause
    exit /b 1
  )
  python install.py %*
) else (
  py -3 install.py %*
)
set "result=%errorlevel%"
pause
exit /b %result%
