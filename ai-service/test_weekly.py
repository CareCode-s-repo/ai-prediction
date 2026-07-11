#!/usr/bin/env python3
"""
Quick test script to verify AI service weekly predictions
Run this after starting the AI service with ./run.sh
"""

import requests
import json
from datetime import datetime, timedelta

AI_SERVICE_URL = "http://localhost:8001"

def generate_test_data(days_back=90):
    """Generate realistic test data for past N days"""
    data = []
    today = datetime.now()
    
    for i in range(days_back, 0, -1):
        date = today - timedelta(days=i)
        quantity = 50 + (i % 30)
        data.append({
            "date": date.strftime("%Y-%m-%d"),
            "quantity": quantity
        })
    
    return data

def test_demand_forecast():
    print("\n🧪 Testing Demand Forecast (Weekly)...")
    print("=" * 50)
    
    payload = {
        "historical_data": generate_test_data(90),
        "forecast_months": 1,
        "product_name": "Test Product"
    }
    
    response = requests.post(
        f"{AI_SERVICE_URL}/predict/demand",
        json=payload,
        timeout=30
    )
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Demand forecast successful!")
        print(f"   Historical weeks: {len(result.get('historical', []))}")
        print(f"   Forecast weeks: {len(result.get('forecast', []))}")
        print(f"   Confidence: {result.get('confidence', 0):.2f}")
        print(f"   Trend: {result.get('trend', 'N/A')}")
        
        if result.get('historical'):
            print(f"\n   Sample historical week: {result['historical'][0]}")
        if result.get('forecast'):
            print(f"   Sample forecast week: {result['forecast'][0]}")
        
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return False

def test_stock_alert():
    print("\n🧪 Testing Stock Alert...")
    print("=" * 50)
    
    payload = {
        "historical_data": generate_test_data(90),
        "current_stock": 200.0,
        "safety_threshold": 120.0,
        "forecast_months": 1
    }
    
    response = requests.post(
        f"{AI_SERVICE_URL}/predict/stock-depletion",
        json=payload,
        timeout=30
    )
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Stock alert successful!")
        
        alert = result.get('alert')
        if alert:
            print(f"   Alert Level: {alert.get('level', 'N/A')}")
            print(f"   Days until critical: {alert.get('days_until_critical', 'N/A')}")
            print(f"   Recommendation: {alert.get('recommendation', 'N/A')[:80]}...")
        else:
            print("   Alert Level: SAFE (null)")
        
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return False

def test_revenue_forecast():
    print("\n🧪 Testing Revenue Forecast (Weekly)...")
    print("=" * 50)
    
    test_data = generate_test_data(90)
    for item in test_data:
        item['quantity'] = item['quantity'] * 15000
    
    payload = {
        "historical_data": test_data,
        "forecast_months": 1
    }
    
    response = requests.post(
        f"{AI_SERVICE_URL}/predict/revenue",
        json=payload,
        timeout=30
    )
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Revenue forecast successful!")
        print(f"   Historical weeks: {len(result.get('historical', []))}")
        print(f"   Forecast weeks: {len(result.get('forecast', []))}")
        print(f"   Average revenue: Rp {result.get('average_value', 0):,.0f}")
        
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return False

def test_weekly_forecast():
    print("\n🧪 Testing Custom Weekly Forecast...")
    print("=" * 50)
    
    payload = {
        "coop_no": "COOP001",
        "actual_demand": [120.0, 165.0, 0.0, 0.0],
        "actual_revenue": [8200000.0, 11300000.0, 0.0, 0.0]
    }
    
    response = requests.post(
        f"{AI_SERVICE_URL}/predict/weekly-forecast",
        json=payload,
        timeout=30
    )
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Custom weekly forecast successful!")
        print(f"   Predicted Demand (8): {result.get('predicted_demand')}")
        print(f"   Predicted Revenue (8): {result.get('predicted_revenue')}")
        print(f"   Insights:")
        print(f"     Demand Title: {result.get('insights', {}).get('demand_title')}")
        print(f"     Revenue Title: {result.get('insights', {}).get('revenue_title')}")
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return False


def main():
    print("\n" + "=" * 50)
    print("🚀 AI Service Weekly Format Test")
    print("=" * 50)
    
    print(f"\n📍 Testing endpoint: {AI_SERVICE_URL}")
    
    try:
        health = requests.get(f"{AI_SERVICE_URL}/health", timeout=5)
        if health.status_code == 200:
            print("✅ AI Service is running")
        else:
            print("❌ AI Service health check failed")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to AI Service")
        print("   Make sure to start it with: cd ai-service && ./run.sh")
        return
    
    results = []
    results.append(test_demand_forecast())
    results.append(test_stock_alert())
    results.append(test_revenue_forecast())
    results.append(test_weekly_forecast())
    
    print("\n" + "=" * 50)
    print("📊 Test Summary")
    print("=" * 50)
    passed = sum(results)
    total = len(results)
    print(f"   Passed: {passed}/{total}")
    
    if passed == total:
        print("   ✅ All tests passed!")
    else:
        print("   ⚠️  Some tests failed")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()
