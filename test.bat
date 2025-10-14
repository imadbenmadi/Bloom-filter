@echo off
REM Quick test script for Windows
REM This script runs a quick test of the Bloom Filter system

echo ========================================
echo Bloom Filter Spam Detector - Quick Test
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo [1/3] Checking Python installation...
python --version
echo.

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo [2/3] Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo [2/3] Virtual environment not found, using system Python
)
echo.

REM Check if dependencies are installed
echo [3/3] Checking dependencies...
python -c "import bitarray; import mmh3; import faker; import fastapi" 2>nul
if errorlevel 1 (
    echo.
    echo Dependencies not found! Installing...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)
echo All dependencies are installed!
echo.

echo ========================================
echo Running Quick Start Tests
echo ========================================
echo.

python quick_start.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo Tests completed with errors
    echo ========================================
) else (
    echo.
    echo ========================================
    echo All tests passed successfully!
    echo ========================================
)

echo.
pause
