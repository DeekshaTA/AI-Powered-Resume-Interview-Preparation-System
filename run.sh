#!/bin/bash
# AI POC - Quick Run Script for macOS/Linux

echo "Activating virtual environment..."
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

echo "Installing/updating dependencies..."
pip install -r requirements.txt -q

echo ""
echo "========================================"
echo "   AI Resume & Interview POC"
echo "========================================"
echo ""
echo "Starting Streamlit application..."
echo "Open browser to: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

streamlit run main.py
