@echo off
cd /d "%~dp0"
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo Starting Homework Assistant backend on http://localhost:5000
echo Make sure Ollama is running before sending messages.
python backend.py
pause
