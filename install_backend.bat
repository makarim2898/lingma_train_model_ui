@echo off
echo =====================================
echo YOLO Training - Backend Setup
echo =====================================
echo.

cd backend

echo Installing Python packages...
pip install flask==3.0.0 flask-cors==4.0.0 flask-socketio==5.3.6 psycopg2-binary==2.9.9 ultralytics==8.0.200 pyyaml==6.0.1 python-engineio==4.8.1

if %ERRORLEVEL% neq 0 (
    echo [ERROR] Failed to install packages
    exit /b 1
)

echo.
echo [OK] Backend packages installed!
echo.
echo Next steps:
echo 1. Install PostgreSQL from https://www.postgresql.org/download/
echo 2. Create database: psql -U postgres -c "CREATE DATABASE yolo_training;"
echo 3. Run schema: psql -U postgres -d yolo_training -f ..\database\schema.sql
echo 4. Start backend: python app.py
echo.

pause
