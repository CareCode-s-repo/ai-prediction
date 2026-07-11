# DesaHub AI Service - Setup Complete ✅

## 📦 Project Structure

```
code-project/
├── ai-service/                          # AI Forecasting Service (Python FastAPI)
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                      # FastAPI application
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── base_predictor.py        # Base Prophet model logic
│   │   │   ├── demand_predictor.py      # Demand forecasting
│   │   │   ├── stock_predictor.py       # Stock depletion & alerts
│   │   │   └── revenue_predictor.py     # Revenue forecasting
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   └── forecast_schemas.py      # Pydantic request/response models
│   │   └── utils/
│   │       └── __init__.py
│   ├── test_data/
│   │   ├── demand_request.json          # Sample demand forecast request
│   │   └── stock_request.json           # Sample stock alert request
│   ├── venv/                            # Python virtual environment (installed)
│   ├── .env.example                     # Environment variables template
│   ├── .gitignore
│   ├── Dockerfile                       # Docker container config
│   ├── README.md                        # Complete documentation
│   ├── requirements.txt                 # Python dependencies
│   ├── run.sh                          # Start script (chmod +x)
│   └── test.sh                         # API test script (chmod +x)
├── docker-compose.yml                   # Docker compose for all services
└── project_brief/                       # Planning documents
    ├── database_mapping_table.md
    └── planing-feature.md
```

## ✅ What's Been Built

### 1. Virtual Environment Setup
- ✅ Python 3.14.6 virtual environment created
- ✅ All dependencies installed:
  - fastapi 0.139.0
  - uvicorn 0.51.0
  - prophet 1.1.5 (Facebook's time-series forecasting)
  - pandas 3.0.3
  - numpy, pydantic, httpx
- ✅ No syntax errors in code

### 2. AI Service Features
- ✅ **Demand Forecasting**: Prediksi permintaan 1-12 bulan ke depan
- ✅ **Stock Depletion Alert**: Prediksi kapan stok habis + sistem alert 3-level (SAFE/WARNING/CRITICAL)
- ✅ **Revenue Forecasting**: Prediksi tren pendapatan masa depan
- ✅ **Health Check**: Monitoring endpoint

### 3. API Endpoints
```
GET  /                          # Service info
GET  /health                    # Health check
POST /predict/demand            # Demand forecasting
POST /predict/stock-depletion   # Stock alert forecasting
POST /predict/revenue           # Revenue forecasting
```

### 4. Model Capabilities
- **Algorithm**: Prophet (Facebook) - production-ready time-series forecasting
- **Seasonality Detection**: Daily, weekly, yearly
- **Confidence Intervals**: Upper/lower bounds untuk predictions
- **Trend Analysis**: Increasing/decreasing/stable classification
- **Alert System**: 3-level (SAFE/WARNING/CRITICAL) dengan rekomendasi aksi

### 5. Documentation
- ✅ Comprehensive README with API examples
- ✅ Swagger UI auto-generated at `/docs`
- ✅ Sample test data provided
- ✅ Test script untuk verifikasi

## 🚀 How to Run

### Option 1: Direct Run (Development)

```bash
cd ai-service

# Start the service
./run.sh

# Service akan berjalan di:
# - API: http://localhost:8001
# - Docs: http://localhost:8001/docs
```

### Option 2: Docker (Production)

```bash
# From project root
docker-compose up -d

# Service akan berjalan di:
# - API: http://localhost:8001
```

### Option 3: Manual

```bash
cd ai-service
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

## 🧪 Testing the Service

### 1. Start the service
```bash
cd ai-service
./run.sh
```

### 2. In another terminal, run tests
```bash
cd ai-service
chmod +x test.sh
./test.sh
```

### 3. Or test manually with curl

**Health Check:**
```bash
curl http://localhost:8001/health
```

**Demand Forecast:**
```bash
curl -X POST http://localhost:8001/predict/demand \
  -H "Content-Type: application/json" \
  -d @test_data/demand_request.json
```

**Stock Depletion:**
```bash
curl -X POST http://localhost:8001/predict/stock-depletion \
  -H "Content-Type: application/json" \
  -d @test_data/stock_request.json
```

## 📊 Sample Request/Response

### Stock Depletion Request
```json
{
  "historical_data": [
    {"date": "2025-07-10", "quantity": 5.0},
    {"date": "2025-07-15", "quantity": 8.0},
    ...
  ],
  "current_stock": 200.0,
  "safety_threshold": 120.0,
  "forecast_months": 3
}
```

### Stock Depletion Response
```json
{
  "predictions": [
    {
      "date": "2026-08-10",
      "value": 7.8,
      "lower_bound": 5.2,
      "upper_bound": 10.4
    }
  ],
  "confidence": 0.85,
  "trend": "stable",
  "alert": {
    "level": "WARNING",
    "days_until_critical": 67,
    "depletion_date": "2026-09-15",
    "recommendation": "WARNING: Stok mencapai batas aman dalam 67 hari. Rencanakan restock 312 unit dalam 60 hari."
  },
  "current_stock": 200.0,
  "safety_threshold": 120.0,
  "average_daily_consumption": 7.5
}
```

## 🔗 Integration with Backend

Backend FastAPI perlu memanggil AI service via HTTP:

```python
import httpx

AI_SERVICE_URL = "http://localhost:8001"  # atau http://ai-service:8000 di Docker

async def get_stock_forecast(historical_data, current_stock, safety_threshold):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{AI_SERVICE_URL}/predict/stock-depletion",
            json={
                "historical_data": historical_data,
                "current_stock": current_stock,
                "safety_threshold": safety_threshold,
                "forecast_months": 3
            },
            timeout=30.0  # Prophet training bisa 2-3 detik
        )
        return response.json()
```

## 📈 Data Requirements

- **Minimum**: 7 data points (akan jalan tapi akurasi rendah)
- **Recommended**: 30+ data points (1 bulan) untuk trend yang baik
- **Optimal**: 365+ data points (1 tahun) untuk seasonality detection

Dari API yang sudah ada (`http://10.159.95.46:8000/transactions/sales`), kamu punya **287 records spanning 1 year** - ini PERFECT untuk Prophet!

## 🎯 Next Steps

### 1. Test AI Service Locally
```bash
cd ai-service
./run.sh
# Visit http://localhost:8001/docs
# Try the interactive API documentation
```

### 2. Create Backend Forecast Endpoints
Buat 3 endpoint baru di backend FastAPI (10.159.95.46:8000):
- `GET /forecast/demand?coop_no=COP-001&product_id=PRD-01-001&period=3`
- `GET /forecast/stock-alert?coop_no=COP-001&product_id=PRD-01-001&period=3`
- `GET /forecast/revenue?coop_no=COP-001&product_id=PRD-01-001&period=3`

Endpoint ini akan:
1. Query `transaction_sales` dari database
2. Format data
3. Call AI service
4. Return hasil ke frontend

### 3. Frontend Integration (Next.js)
```typescript
// app/analytics/page.tsx
useEffect(() => {
  const loadForecasts = async () => {
    const products = await fetch('/api/products?coop_no=COP-001');
    
    const forecasts = await Promise.all(
      products.map(p => 
        fetch(`/api/forecast/demand?product_id=${p.id}&period=3`)
      )
    );
    
    setForecastData(forecasts);
  };
  
  loadForecasts();
}, []);
```

## 📝 Environment Setup Summary

**Python Environment:**
- Python: 3.14.6
- Virtual env: ✅ Created at `ai-service/venv/`
- Dependencies: ✅ All installed (Prophet included)
- Syntax check: ✅ All files valid

**Service Status:**
- Ready to run: ✅ Yes
- Port: 8001 (configurable)
- Documentation: http://localhost:8001/docs
- Docker support: ✅ Yes

## 🐛 Troubleshooting

### Service won't start?
```bash
# Check if port is already in use
lsof -i :8001

# Check Python version
python3 --version  # Should be 3.11+

# Reinstall dependencies
cd ai-service
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Prophet training too slow?
- Reduce historical data size (use last 6 months instead of 12)
- Use fewer data points (aggregate daily → weekly)
- Add caching in backend

### Memory issues?
- Prophet uses ~200-300MB per request
- Use worker processes with limited memory
- Consider caching predictions

## 📚 Resources

- **Prophet Docs**: https://facebook.github.io/prophet/
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Project README**: `ai-service/README.md`

---

**Status**: ✅ AI Service setup complete and ready to run!

**Created**: 2026-07-10
**Service**: DesaHub AI Forecasting Service v1.0.0
