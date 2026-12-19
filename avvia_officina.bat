@echo off
chcp 65001 >nul
title Officina del Romanzo
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 officina_server.py
) else (
  python officina_server.py
)
if errorlevel 1 pause
