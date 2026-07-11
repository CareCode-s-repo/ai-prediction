# Quick Start Guide - AI Service

## ✅ Setup Complete!

Virtual environment sudah dibuat dengan semua dependencies terinstall.

## 🚀 Cara Menjalankan AI Service

### Step 1: Buka terminal di project root

```bash
cd /mnt/Data/kuliah/project/hackathon/code-project/ai-service
```

### Step 2: Jalankan service

```bash
./run.sh
```

Atau manual:
```bash
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

### Step 3: Akses API Documentation

Buka browser:
- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc
- **Health Check**: http://localhost:8001/health

## 🧪 Test AI Service

### Terminal 1: Start service
```bash
cd ai-service
./run.sh
```

### Terminal 2: Test endpoints
```bash
cd ai-service

# Test health
curl http://localhost:8001/health

# Test demand forecast
curl -X POST http://localhost:8001/predict/demand \
  -H "Content-Type: application/json" \
  -d @test_data/demand_request.json

# Test stock depletion
curl -X POST http://localhost:8001/predict/stock-depletion \
  -H "Content-Type: application/json" \
  -d @test_data/stock_request.json
```

Atau gunakan test script:
```bash
./test.sh
```

## 📊 Cara Integrasi dengan Backend

### 1. Install httpx di backend
```bash
pip install httpx
```

### 2. Buat AI client di backend

**File: `backend/services/ai_service_client.py`**
```python
import httpx
from typing import List, Dict

AI_SERVICE_URL = "http://localhost:8001"  # Ganti dengan URL AI service

async def get_demand_forecast(
    historical_data: List[Dict],
    forecast_months: int = 3
) -> Dict:
    """
    Call AI service untuk prediksi demand
    
    historical_data format:
    [
        {"date": "2025-07-10", "quantity": 45.0},
        {"date": "2025-07-11", "quantity": 52.0},
        ...
    ]
    """
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{AI_SERVICE_URL}/predict/demand",
            json={
                "historical_data": historical_data,
                "forecast_months": forecast_months
            }
        )
        response.raise_for_status()
        return response.json()


async def get_stock_alert(
    historical_data: List[Dict],
    current_stock: float,
    safety_threshold: float,
    forecast_months: int = 3
) -> Dict:
    """Call AI service untuk stock depletion alert"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{AI_SERVICE_URL}/predict/stock-depletion",
            json={
                "historical_data": historical_data,
                "current_stock": current_stock,
                "safety_threshold": safety_threshold,
                "forecast_months": forecast_months
            }
        )
        response.raise_for_status()
        return response.json()


async def get_revenue_forecast(
    historical_data: List[Dict],
    forecast_months: int = 3
) -> Dict:
    """Call AI service untuk revenue forecast"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{AI_SERVICE_URL}/predict/revenue",
            json={
                "historical_data": historical_data,
                "forecast_months": forecast_months
            }
        )
        response.raise_for_status()
        return response.json()
```

### 3. Buat forecast endpoints di backend

**File: `backend/routes/forecast.py`**
```python
from fastapi import APIRouter, HTTPException, Query
from services.ai_service_client import (
    get_demand_forecast,
    get_stock_alert,
    get_revenue_forecast
)
from services.database import get_db_connection

router = APIRouter(prefix="/forecast", tags=["Forecasting"])


@router.get("/demand")
async def forecast_demand(
    coop_no: str = Query(...),
    product_id: str = Query(...),
    period: int = Query(3, ge=1, le=12)
):
    """
    Endpoint untuk demand forecasting
    Auto-load ketika halaman analytics dibuka
    """
    try:
        # 1. Query historical sales dari database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = """
            SELECT DATE(trx_date) as date, SUM(quantity) as quantity
            FROM transaction_sales
            WHERE coop_no = %s 
              AND product_id = %s 
              AND trx_type = 'OUT'
              AND trx_date >= NOW() - INTERVAL '12 MONTHS'
            GROUP BY DATE(trx_date)
            ORDER BY date ASC
        """
        
        cursor.execute(query, (coop_no, product_id))
        results = cursor.fetchall()
        
        if len(results) < 7:
            raise HTTPException(
                status_code=400,
                detail="Insufficient historical data. Minimum 7 days required."
            )
        
        # 2. Format data untuk AI service
        historical_data = [
            {"date": str(row[0]), "quantity": float(row[1])}
            for row in results
        ]
        
        # 3. Call AI service
        forecast_result = await get_demand_forecast(
            historical_data=historical_data,
            forecast_months=period
        )
        
        # 4. Get product info
        cursor.execute(
            "SELECT product_name FROM product_base WHERE product_id = %s",
            (product_id,)
        )
        product_name = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        
        # 5. Return formatted response
        return {
            "status": "success",
            "product_id": product_id,
            "product_name": product_name,
            "forecast": forecast_result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stock-alert")
async def forecast_stock_alert(
    coop_no: str = Query(...),
    product_id: str = Query(...),
    period: int = Query(3, ge=1, le=12)
):
    """Stock depletion alert forecasting"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Query historical sales
        query = """
            SELECT DATE(trx_date) as date, SUM(quantity) as quantity
            FROM transaction_sales
            WHERE coop_no = %s 
              AND product_id = %s 
              AND trx_type = 'OUT'
              AND trx_date >= NOW() - INTERVAL '12 MONTHS'
            GROUP BY DATE(trx_date)
            ORDER BY date ASC
        """
        cursor.execute(query, (coop_no, product_id))
        results = cursor.fetchall()
        
        if len(results) < 7:
            raise HTTPException(
                status_code=400,
                detail="Insufficient historical data"
            )
        
        historical_data = [
            {"date": str(row[0]), "quantity": float(row[1])}
            for row in results
        ]
        
        # Get current stock info
        cursor.execute(
            """SELECT product_name, product_qty, safety_stock_threshold
               FROM product_base WHERE product_id = %s""",
            (product_id,)
        )
        product_info = cursor.fetchone()
        product_name = product_info[0]
        current_stock = float(product_info[1])
        safety_threshold = float(product_info[2])
        
        cursor.close()
        conn.close()
        
        # Call AI service
        forecast_result = await get_stock_alert(
            historical_data=historical_data,
            current_stock=current_stock,
            safety_threshold=safety_threshold,
            forecast_months=period
        )
        
        return {
            "status": "success",
            "product_id": product_id,
            "product_name": product_name,
            "forecast": forecast_result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/revenue")
async def forecast_revenue(
    coop_no: str = Query(...),
    product_id: str = Query(...),
    period: int = Query(3, ge=1, le=12)
):
    """Revenue forecasting"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Query historical revenue
        query = """
            SELECT DATE(trx_date) as date, SUM(total_price) as revenue
            FROM transaction_sales
            WHERE coop_no = %s 
              AND product_id = %s 
              AND trx_type = 'OUT'
              AND trx_date >= NOW() - INTERVAL '12 MONTHS'
            GROUP BY DATE(trx_date)
            ORDER BY date ASC
        """
        cursor.execute(query, (coop_no, product_id))
        results = cursor.fetchall()
        
        if len(results) < 7:
            raise HTTPException(
                status_code=400,
                detail="Insufficient historical data"
            )
        
        historical_data = [
            {"date": str(row[0]), "quantity": float(row[1])}  # quantity = revenue
            for row in results
        ]
        
        cursor.execute(
            "SELECT product_name FROM product_base WHERE product_id = %s",
            (product_id,)
        )
        product_name = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        
        # Call AI service
        forecast_result = await get_revenue_forecast(
            historical_data=historical_data,
            forecast_months=period
        )
        
        return {
            "status": "success",
            "product_id": product_id,
            "product_name": product_name,
            "forecast": forecast_result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### 4. Register router di backend main app

**File: `backend/main.py`**
```python
from routes import forecast

app.include_router(forecast.router)
```

## 🎨 Frontend Integration (Next.js)

**File: `app/analytics/page.tsx`**
```typescript
'use client';

import { useEffect, useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts';

export default function AnalyticsPage() {
  const [forecasts, setForecasts] = useState({});
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    loadData();
  }, []);
  
  const loadData = async () => {
    setLoading(true);
    
    const coopNo = 'COP-001'; // dari session
    const products = ['PRD-01-001', 'PRD-01-002', 'PRD-01-003']; // dari API
    
    try {
      // Load semua forecasts untuk semua produk
      const results = await Promise.all(
        products.map(async (productId) => {
          const [demand, stockAlert, revenue] = await Promise.all([
            fetch(`/api/forecast/demand?coop_no=${coopNo}&product_id=${productId}&period=3`).then(r => r.json()),
            fetch(`/api/forecast/stock-alert?coop_no=${coopNo}&product_id=${productId}&period=3`).then(r => r.json()),
            fetch(`/api/forecast/revenue?coop_no=${coopNo}&product_id=${productId}&period=3`).then(r => r.json())
          ]);
          
          return {
            productId,
            demand,
            stockAlert,
            revenue
          };
        })
      );
      
      setForecasts(results);
    } catch (error) {
      console.error('Failed to load forecasts:', error);
    } finally {
      setLoading(false);
    }
  };
  
  if (loading) return <div>Loading forecasts...</div>;
  
  return (
    <div>
      <h1>Analytics & Forecasting Dashboard</h1>
      
      {forecasts.map(f => (
        <div key={f.productId}>
          <h2>{f.demand.product_name}</h2>
          
          {/* Stock Alert */}
          {f.stockAlert.forecast.alert.level !== 'SAFE' && (
            <div className={`alert alert-${f.stockAlert.forecast.alert.level.toLowerCase()}`}>
              <strong>{f.stockAlert.forecast.alert.level}</strong>
              <p>{f.stockAlert.forecast.alert.recommendation}</p>
            </div>
          )}
          
          {/* Demand Chart */}
          <LineChart width={600} height={300} data={f.demand.forecast.predictions}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="value" stroke="#8884d8" name="Predicted Demand" />
          </LineChart>
        </div>
      ))}
    </div>
  );
}
```

## 📝 Checklist

- [x] Virtual environment created
- [x] Dependencies installed (Prophet, FastAPI, etc.)
- [x] AI service code completed
- [x] Test data created
- [x] Documentation written
- [x] Docker support added
- [ ] **TODO: Start AI service**
- [ ] **TODO: Test endpoints**
- [ ] **TODO: Create backend forecast routes**
- [ ] **TODO: Integrate with frontend**

## 🎯 Next Actions

1. **Start AI service** dan test di browser
2. **Buat backend forecast endpoints** (copy code di atas)
3. **Update frontend** untuk call endpoints baru
4. **Deploy** both services

## 📞 Support

Kalau ada error atau pertanyaan:
- Check logs: service akan print detailed logs
- Test dengan Swagger UI: http://localhost:8001/docs
- Lihat README.md untuk troubleshooting
