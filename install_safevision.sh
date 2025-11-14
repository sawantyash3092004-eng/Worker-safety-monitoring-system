#!/bin/bash

echo "========================================"
echo "SafeVision - Worker Safety Monitoring System"
echo "Installation Script (Linux/Mac)"
echo "========================================"
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed or not in PATH"
    echo "Please install Python 3.8+ from https://python.org"
    exit 1
fi

echo "Python found. Checking version..."
python3 --version

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "ERROR: pip3 is not available"
    echo "Please ensure pip3 is installed with Python"
    exit 1
fi

echo
echo "Creating virtual environment..."
python3 -m venv safevision_env

echo
echo "Activating virtual environment..."
source safevision_env/bin/activate

echo
echo "Upgrading pip..."
python -m pip install --upgrade pip

echo
echo "Installing required packages..."
echo "This may take several minutes depending on your internet connection..."
pip install -r requirements.txt

echo
echo "========================================"
echo "Installation completed successfully!"
echo "========================================"
echo
echo "To run SafeVision:"
echo "1. Run: ./run_safevision.sh"
echo "2. Or manually activate the environment and run:"
echo "   source safevision_env/bin/activate"
echo "   python app.py"
echo
echo "The application will be available at: http://localhost:5000"
echo
