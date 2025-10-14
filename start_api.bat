@echo off
REM Start the API server
echo ========================================
echo Starting Bloom Filter API Server
echo ========================================
echo.
echo Server will start on http://localhost:8000
echo.
echo API Documentation:
echo   - Swagger UI: http://localhost:8000/docs
echo   - ReDoc: http://localhost:8000/redoc
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

REM Activate virtual environment if it exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

REM Start the API
python api.py

pause
