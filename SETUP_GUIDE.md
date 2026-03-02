# YOLO Training Studio - Setup Guide

## Prerequisites Installation

### 1. Install Python 3.10+
Download from: https://www.python.org/downloads/

During installation, check "Add Python to PATH"

### 2. Install Node.js 18+
Download from: https://nodejs.org/

### 3. Install PostgreSQL 14+
Download from: https://www.postgresql.org/download/

During installation, remember your postgres password (default: postgres)

### 4. Install Miniconda (Recommended for ML)
Download from: https://docs.conda.io/en/latest/miniconda.html

## Quick Setup (Without Conda)

### Step 1: Setup Database

```bash
# Open pgAdmin or psql command line

# Create database
psql -U postgres -c "CREATE DATABASE yolo_training;"

# Apply schema
psql -U postgres -d yolo_training -f database/schema.sql
```

Or manually run the SQL in `database/schema.sql` in pgAdmin

### Step 2: Install Python Dependencies

```bash
cd backend
pip install flask==3.0.0
pip install flask-cors==4.0.0
pip install flask-socketio==5.3.6
pip install psycopg2-binary==2.9.9
pip install ultralytics==8.0.200
pip install pyyaml==6.0.1
pip install python-engineio==4.8.1
```

### Step 3: Frontend is Already Running!

Frontend is running at http://localhost:3000

### Step 4: Start Backend

```bash
cd backend
python app.py
```

Backend will start at http://localhost:5000

## With Conda (If Installed)

```bash
# Create environment
conda create -n yolo_training python=3.10 -y
conda activate yolo_training

# Install dependencies
cd backend
pip install -r requirements.txt

# Start backend
python app.py
```

## Verify Installation

1. Frontend: Open http://localhost:3000
2. Backend: Check http://localhost:5000/api/health
3. Database: Ensure PostgreSQL is running on port 5432

## Common Issues

### PostgreSQL Connection Error
- Make sure PostgreSQL service is running
- Update credentials in `backend/app.py` DB_CONFIG
- Default: postgres/postgres on localhost:5432

### Port Already in Use
- Backend: Change port in `backend/app.py` line ~800
- Frontend: Change port in `frontend/vite.config.ts`

### Module Not Found
```bash
cd backend
pip install -r requirements.txt
```

## Current Status

✅ Frontend: Running at http://localhost:3000
⏳ Backend: Needs to be started
⏳ Database: Needs PostgreSQL setup
