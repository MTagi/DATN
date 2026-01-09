#!/bin/bash

# Quick Start Script for EduAI Backend
# This script will setup and run the backend system

set -e  # Exit on error

echo "🚀 EduAI Backend - Quick Start Script"
echo "======================================"
echo ""

# Step 1: Check database
echo "📊 Step 1: Checking database..."
if docker ps | grep -q "datn_clean_version-db-1"; then
    echo "✅ Database container is running"
else
    echo "❌ Database container is NOT running"
    echo "Starting database..."
    cd /home/mtagi/Thang/DATN/DATN_clean_version
    docker-compose up -d db
    echo "✅ Database started"
    sleep 3
fi
echo ""

# Step 2: Install dependencies
echo "📦 Step 2: Installing dependencies..."
pip install -q python-jose[cryptography] passlib[bcrypt] 2>/dev/null || echo "Dependencies already installed"
echo "✅ Dependencies ready"
echo ""

# Step 3: Seed data
echo "🌱 Step 3: Seeding initial data..."
cd /home/mtagi/Thang/DATN/DATN_clean_version/backend
python3 scripts/seed_data.py
echo ""

# Step 4: Start server
echo "🎉 Step 4: Starting server..."
echo ""
echo "Server will start at: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""
echo "======================================"
echo ""

# Run server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
