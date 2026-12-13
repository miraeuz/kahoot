@echo off
cd /d "%~dp0"
where node >nul 2>&1 || (echo Node.js 22 required & pause & exit /b 1)
where python >nul 2>&1 || (echo Python 3 required & pause & exit /b 1)
set PYTHON=python
start "" http://localhost:5173/#host
node server.mjs
pause
