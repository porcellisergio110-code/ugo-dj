@echo off
chcp 65001 >nul
pushd "%~dp0"
title Ugo DJ
py -3.12 UgoDJ.py
if errorlevel 1 pause
popd
