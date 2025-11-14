@echo off
echo ========================================
echo SafeVision - Worker Safety Monitoring System
echo Installation Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Python found. Checking version...
python --version

REM Check if pip is available
pip --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: pip is not available
    echo Please ensure pip is installed with Python
    pause
    exit /b 1
)

echo.
echo Creating virtual environment...
python -m venv safevision_env

echo.
echo Activating virtual environment...
call safevision_env\Scripts\activate.bat

echo.
echo Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Installing required packages...
echo This may take several minutes depending on your internet connection...
pip install -r requirements.txt

echo.
echo ========================================
echo Installation completed successfully!
echo ========================================
echo.
echo To run SafeVision:
echo 1. Double-click 'run_safevision.bat'
echo 2. Or manually activate the environment and run:
echo    safevision_env\Scripts\activate.bat
echo    python app.py
echo.
echo The application will be available at: http://localhost:5000
echo.
pause
