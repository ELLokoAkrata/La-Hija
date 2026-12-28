@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 goto :py
python "%~dp0hija_local.py" iniciar --sin-system
goto :fin
:py
where py >nul 2>nul
if errorlevel 1 goto :falta
py -3 "%~dp0hija_local.py" iniciar --sin-system
goto :fin
:falta
echo Instala Python 3.11+ de https://www.python.org/downloads/windows/
set "rc=2"
goto :pausa
:fin
set "rc=%ERRORLEVEL%"
:pausa
pause
exit /b %rc%
