#!/bin/bash

cd "$(dirname "$0")"

source venv/bin/activate

echo "🚀 Starting DesaHub AI Forecasting Service..."
echo "📊 Service will be available at: http://localhost:8001"
echo "📖 API Documentation at: http://localhost:8001/docs"
echo ""

uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
