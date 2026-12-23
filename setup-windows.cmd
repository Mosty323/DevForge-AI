@echo off
setlocal
echo DevForge AI - optional Windows prerequisites
where winget >nul 2>nul || (echo Install App Installer from Microsoft Store first. & exit /b 1)
echo Installs what is missing: Git, Python, Node.js LTS and Blender.
echo Winget may ask for package agreements or administrator approval.
choice /C YN /M "Install missing Windows prerequisites"
if errorlevel 2 exit /b 0
rem winget fails for programs that are already up to date, so check each one first.
git --version >nul 2>nul || winget install --id Git.Git --exact --source winget || exit /b 1
py -3 --version >nul 2>nul || python --version >nul 2>nul || winget install --id Python.Python.3.13 --exact --source winget || exit /b 1
node --version >nul 2>nul || winget install --id OpenJS.NodeJS.LTS --exact --source winget || exit /b 1
winget list --id BlenderFoundation.Blender >nul 2>nul || winget install --id BlenderFoundation.Blender --exact --source winget || exit /b 1
echo If Codex and Claude Code are missing, install them with their official instructions in README.md.
echo Open a new terminal so PATH is refreshed, then start devforge.cmd.
pause
