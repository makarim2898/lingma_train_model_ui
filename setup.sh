#!/bin/bash

# YOLO Training Studio - Setup Script
# This script sets up the complete environment for the application

echo "🚀 YOLO Training Studio - Setup Script"
echo "======================================"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if conda is installed
if ! command -v conda &> /dev/null; then
    echo -e "${RED}❌ Conda is not installed. Please install Miniconda/Anaconda first.${NC}"
    exit 1
fi

echo -e "${BLUE}✓ Conda found${NC}"

# Create conda environment
echo -e "${YELLOW}Creating conda environment...${NC}"
conda create -n yolo_training python=3.10 -y

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to create conda environment${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Conda environment created${NC}"

# Activate environment
source $(conda info --base)/etc/profile.d/conda.sh
conda activate yolo_training

# Install Python dependencies
echo -e "${YELLOW}Installing Python dependencies...${NC}"
cd backend
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to install Python dependencies${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python dependencies installed${NC}"
cd ..

# Setup PostgreSQL database
echo -e "${YELLOW}Setting up PostgreSQL database...${NC}"

# Check if psql is available
if command -v psql &> /dev/null; then
    # Create database
    psql -U postgres -c "CREATE DATABASE yolo_training;" 2>/dev/null
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Database created${NC}"
        
        # Run schema
        psql -U postgres -d yolo_training -f database/schema.sql
        
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✓ Database schema applied${NC}"
        else
            echo -e "${YELLOW}⚠ Could not apply schema. Apply manually.${NC}"
        fi
    else
        echo -e "${YELLOW}⚠ Database may already exist or needs manual creation${NC}"
    fi
else
    echo -e "${YELLOW}⚠ psql not found. Please run database/schema.sql manually${NC}"
fi

# Setup frontend
echo -e "${YELLOW}Installing Node.js dependencies...${NC}"
cd frontend

if ! command -v npm &> /dev/null; then
    echo -e "${RED}❌ npm is not installed. Please install Node.js first.${NC}"
    exit 1
fi

npm install

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to install Node.js dependencies${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Node.js dependencies installed${NC}"
cd ..

echo ""
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Update database credentials in backend/app.py if needed"
echo "2. Start the backend: cd backend && conda activate yolo_training && python app.py"
echo "3. Start the frontend: cd frontend && npm run dev"
echo "4. Open http://localhost:3000 in your browser"
echo ""
