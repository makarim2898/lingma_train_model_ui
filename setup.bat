@echo off
REM YOLO Training Studio - Windows Setup Script

echo.
echo =====================================
echo YOLO Training Studio - Setup Script
echo =====================================
echo.

REM Check if conda is installed
where conda >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Conda is not installed. Please install Miniconda/Anaconda first.
    exit /b 1
)
echo [OK] Conda found

REM Create conda environment
echo.
echo Creating conda environment...
call conda create -n yolo_training python=3.10 -y

if %ERRORLEVEL% neq 0 (
    echo [ERROR] Failed to create conda environment
    exit /b 1
)
echo [OK] Conda environment created

REM Activate environment
call conda activate yolo_training

REM Install Python dependencies
echo.
echo Installing Python dependencies...
cd backend
call pip install -r requirements.txt

if %ERRORLEVEL% neq 0 (
    echo [ERROR] Failed to install Python dependencies
    exit /b 1
)
echo [OK] Python dependencies installed
cd ..

REM Setup frontend
echo.
echo Installing Node.js dependencies...
cd frontend

where npm >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] npm is not installed. Please install Node.js first.
    exit /b 1
)

call npm install

if %ERRORLEVEL% neq 0 (
    echo [ERROR] Failed to install Node.js dependencies
    exit /b 1
)
echo [OK] Node.js dependencies installed
cd ..

echo.
echo =====================================
echo Setup Complete!
echo =====================================
echo.
echo Next steps:
echo 1. Update database credentials in backend\app.py if needed
echo 2. Start the backend: cd backend ^&^& conda activate yolo_training ^&^& python app.py
echo 3. Start the frontend: cd frontend ^&^& npm run dev
echo 4. Open http://localhost:3000 in your browser
echo.

pause
