@echo off
setlocal
cd /d "%~dp0"
echo DevForge AI - optional Windows prerequisites
where winget >nul 2>nul || (echo Install App Installer from Microsoft Store first. & exit /b 1)
echo This will offer Git, Python 3.12, Node.js LTS and Blender.
echo Winget may ask for package agreements or administrator approval.
choice /C YN /M "Install Windows prerequisites"
if errorlevel 2 exit /b 0
winget install --id Git.Git --exact --source winget
if errorlevel 1 exit /b 1
winget install --id Python.Python.3.12 --exact --source winget
if errorlevel 1 exit /b 1
winget install --id OpenJS.NodeJS.LTS --exact --source winget
if errorlevel 1 exit /b 1
winget install --id BlenderFoundation.Blender --exact --source winget
if errorlevel 1 exit /b 1
echo If Codex and Claude Code are missing, install them using their official instructions in README.md.
echo Open a new terminal so PATH is refreshed, then run install.cmd --apply.
pause
