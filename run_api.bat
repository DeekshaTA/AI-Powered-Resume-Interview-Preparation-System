@echo off
REM AI POC - Run Flask API Backend

if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate
pip install -r requirements.txt >nul

echo Starting Flask API on http://localhost:5000
python api.py
