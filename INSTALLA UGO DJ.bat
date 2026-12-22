@echo off
chcp 65001 >nul
pushd "%~dp0"
title Installa Ugo DJ
echo ============================================
echo   INSTALLO UGO DJ (una volta sola)
echo ============================================
echo.
echo %CD% | findstr /b "\\" >nul
if not errorlevel 1 (
  echo ATTENZIONE: stai lanciando da una cartella di RETE.
  echo Copia prima tutta la cartella "Ugo DJ" sul computer (es. sul Desktop) e lancia INSTALLA da li'.
  echo.
  popd
  pause
  exit /b
)
py -3.12 --version 2>nul
if errorlevel 1 (
  echo Manca Python 3.12. Scaricalo da https://www.python.org/downloads/ e rilancia questo file.
  popd
  pause
  exit /b
)
echo Scarico i programmi per l'audio (serve internet solo adesso, una volta)...
py -3.12 -m pip install --quiet --upgrade imageio-ffmpeg pygame edge-tts
echo.
echo Creo il collegamento sul Desktop...
py -3.12 "%~dp0crea_collegamento.py"
echo.
echo FATTO! Sul Desktop trovi "Ugo DJ". Doppio clic per avviarlo.
popd
pause
