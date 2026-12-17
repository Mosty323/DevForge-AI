@echo off
setlocal
where py >nul 2>nul
if errorlevel 1 (
  python "%~dp0memory\devforge_memory.py" %*
) else (
  py -3 "%~dp0memory\devforge_memory.py" %*
)
