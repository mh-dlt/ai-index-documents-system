@echo off
cd /d "%~dp0"
set PYTHONPATH=src;..
set ENVIRONMENT=dev
call ..\.venv\Scripts\activate.bat
python -m faststream run src.main:app
pause
