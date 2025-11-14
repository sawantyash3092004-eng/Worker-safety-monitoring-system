@echo off
echo ========================================
echo SafeVision - Worker Safety Monitoring System
echo Starting Application...
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "safevision_env" (
    echo ERROR: Virtual environment not found!
    echo Please run 'install_safevision.bat' first to install dependencies.
    echo.
    pause
    exit /b 1
)

REM Check if app.py exists
if not exist "app.py" (
    echo ERROR: app.py not found!
    echo Please ensure you are running this from the SafeVision directory.
    echo.
    pause
    exit /b 1
)

echo Activating virtual environment...
call safevision_env\Scripts\activate.bat

echo.
echo Checking model file...
if not exist "YOLO-Weights\ppe.pt" (
    echo WARNING: Model file 'YOLO-Weights\ppe.pt' not found!
    echo The application may not work properly without the trained model.
    echo Please ensure the model file is in the correct location.
    echo.
)

echo.
echo Starting SafeVision application...
echo.
echo ========================================
echo SafeVision Dashboard will open at:
echo http://localhost:5000
echo ========================================
echo.
echo Press Ctrl+C to stop the application
echo.

python app.py

echo.
echo Application stopped.
pause
