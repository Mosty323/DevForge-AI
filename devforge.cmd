@echo off
setlocal
where py >nul 2>nul
if errorlevel 1 (
  python "%~dp0devforge" %*
) else (
  py -3 "%~dp0devforge" %*
)
set "code=%errorlevel%"
if "%~1"=="" pause
exit /b %code%
