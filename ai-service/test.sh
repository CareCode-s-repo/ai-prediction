#!/bin/bash

echo "🧪 Testing DesaHub AI Service"
echo "================================"
echo ""

BASE_URL="http://localhost:8001"

echo "1. Testing Health Endpoint..."
curl -s "$BASE_URL/health" | python3 -m json.tool
echo ""
echo ""

echo "2. Testing Demand Forecast..."
curl -s -X POST "$BASE_URL/predict/demand" \
  -H "Content-Type: application/json" \
  -d @test_data/demand_request.json | python3 -m json.tool
echo ""
echo ""

echo "3. Testing Stock Depletion Alert..."
curl -s -X POST "$BASE_URL/predict/stock-depletion" \
  -H "Content-Type: application/json" \
  -d @test_data/stock_request.json | python3 -m json.tool
echo ""
echo ""

echo "✅ All tests completed!"
