@echo off
REM AI POC - Quick Run Script for Windows

echo Activating virtual environment...
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate

echo Installing/updating dependencies...
pip install -r requirements.txt -q

echo.
echo ========================================
echo   AI Resume & Interview POC
echo ========================================
echo.
echo Starting Streamlit application...
echo Open browser to: http://localhost:8501
echo.
echo Press Ctrl+C to stop the server
echo.

streamlit run main.py

pause
