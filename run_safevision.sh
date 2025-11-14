#!/bin/bash

echo "========================================"
echo "SafeVision - Worker Safety Monitoring System"
echo "Starting Application..."
echo "========================================"
echo

# Check if virtual environment exists
if [ ! -d "safevision_env" ]; then
    echo "ERROR: Virtual environment not found!"
    echo "Please run './install_safevision.sh' first to install dependencies."
    echo
    exit 1
fi

# Check if app.py exists
if [ ! -f "app.py" ]; then
    echo "ERROR: app.py not found!"
    echo "Please ensure you are running this from the SafeVision directory."
    echo
    exit 1
fi

echo "Activating virtual environment..."
source safevision_env/bin/activate

echo
echo "Checking model file..."
if [ ! -f "YOLO-Weights/ppe.pt" ]; then
    echo "WARNING: Model file 'YOLO-Weights/ppe.pt' not found!"
    echo "The application may not work properly without the trained model."
    echo "Please ensure the model file is in the correct location."
    echo
fi

echo
echo "Starting SafeVision application..."
echo
echo "========================================"
echo "SafeVision Dashboard will open at:"
echo "http://localhost:5000"
echo "========================================"
echo
echo "Press Ctrl+C to stop the application"
echo

python app.py

echo
echo "Application stopped."
