@echo off
title Maketa
cd /d "%~dp0"
if not exist "server\launch.js" goto zipped
where node >nul 2>nul
if errorlevel 1 goto nonode
node "server\launch.js"
if errorlevel 1 pause
exit /b

:zipped
echo.
echo   Maketa is still inside the ZIP file.
echo   Right-click the ZIP, choose Extract All, then open Start Maketa from the new folder.
echo.
pause
exit /b 1

:nonode
echo.
echo   Maketa needs Node.js, which is free. The download page is opening now.
echo   Install it, then open Start Maketa again.
echo.
start "" "https://nodejs.org/en/download"
pause
exit /b 1
