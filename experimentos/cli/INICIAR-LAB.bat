@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
title LA HIJA - ESQUIZOAI / LABORATORIO CPU
where python >nul 2>&1
if not errorlevel 1 (
  python -c "import sys,psutil,prompt_toolkit; assert sys.version_info >= (3,11)" >nul 2>&1
  if not errorlevel 1 (
    python -B laboratorio.py %*
    goto final
  )
)
where py >nul 2>&1
if not errorlevel 1 (
  py -3 -c "import sys,psutil,prompt_toolkit; assert sys.version_info >= (3,11)" >nul 2>&1
  if not errorlevel 1 (
    py -3 -B laboratorio.py %*
    goto final
  )
)
where python >nul 2>&1
if not errorlevel 1 (
  python -c "import sys,psutil; assert sys.version_info >= (3,11)" >nul 2>&1
  if not errorlevel 1 (
    python -B laboratorio.py %*
    goto final
  )
)
where py >nul 2>&1
if not errorlevel 1 (
  py -3 -c "import sys,psutil; assert sys.version_info >= (3,11)" >nul 2>&1
  if not errorlevel 1 (
    py -3 -B laboratorio.py %*
    goto final
  )
)
echo Falta Python 3.11+ con psutil en el interprete disponible.
echo Usa tu entorno Python del Lab o instala psutil manualmente:
echo   py -3 -m pip install psutil
echo No se ha descargado ni ejecutado ningun modelo.
:final
pause
endlocal
