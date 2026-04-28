@echo off
REM Clockify Auto Logger - Windows Batch Script
echo ====================================
echo CLOCKIFY AUTO LOGGER
echo ====================================
echo.

REM Check if venv exists
if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found. Creating it now...
    python -m venv venv
    if errorlevel 1 (
        echo Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully!
    echo.
)

REM Activate venv and run script
call venv\Scripts\activate.bat
python clockify_auto_log.py

REM Keep window open if there was an error
if errorlevel 1 (
    echo.
    echo Script encountered an error.
    pause
)
