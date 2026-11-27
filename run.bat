@echo off
chcp 65001 >nul
if "%~1"=="" (
    python src\confxml.py --input examples\web_server.conf
) else (
    python src\confxml.py %*
)
