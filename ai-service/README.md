# DesaHub AI Forecasting Service

AI microservice untuk prediksi time-series menggunakan Prophet untuk Digital Cooperatives Platform.

## Features

- 📈 **Demand Forecasting**: Prediksi permintaan produk 1-12 bulan ke depan
- ⚠️ **Stock Depletion Alert**: Prediksi kapan stok akan habis dengan alert system
- 💰 **Revenue Forecasting**: Prediksi tren pendapatan masa depan

## Tech Stack

- **FastAPI**: Modern Python web framework
- **Prophet**: Facebook's time-series forecasting library
- **Pandas**: Data manipulation
- **Uvicorn**: ASGI server

## Setup

### 1. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# atau
venv\Scripts\activate  # Windows
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Service

```bash
# Menggunakan script
chmod +x run.sh
./run.sh

# Atau manual
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

Service akan berjalan di: **http://localhost:8001**

API Docs (Swagger): **http://localhost:8001/docs**

## API Endpoints

### Health Check
```
GET /health
```

### Demand Forecast
```
POST /predict/demand
```

**Request Body:**
```json
{
  "historical_data": [
    {"date": "2025-07-10", "quantity": 45.0},
    {"date": "2025-07-11", "quantity": 52.0}
  ],
  "forecast_months": 3,
  "product_name": "Beras Premium 5kg"
}
```

**Response:**
```json
{
  "predictions": [
    {
      "date": "2026-08-10",
      "value": 420.5,
      "lower_bound": 380.2,
      "upper_bound": 460.8
    }
  ],
  "confidence": 0.85,
  "trend": "increasing",
  "average_value": 410.3
}
```

### Stock Depletion Alert
```
POST /predict/stock-depletion
```

**Request Body:**
```json
{
  "historical_data": [
    {"date": "2025-07-10", "quantity": 5.0},
    {"date": "2025-07-11", "quantity": 8.0}
  ],
  "current_stock": 200.0,
  "safety_threshold": 120.0,
  "forecast_months": 3
}
```

**Response:**
```json
{
  "predictions": [...],
  "confidence": 0.85,
  "trend": "stable",
  "average_value": 5.2,
  "alert": {
    "level": "WARNING",
    "days_until_critical": 67,
    "depletion_date": "2026-09-15",
    "recommendation": "WARNING: Stok mencapai batas aman dalam 67 hari (2026-09-15). Rencanakan restock 312 unit dalam 60 hari."
  },
  "current_stock": 200.0,
  "safety_threshold": 120.0,
  "average_daily_consumption": 5.2
}
```

### Revenue Forecast
```
POST /predict/revenue
```

Same request/response format as Demand Forecast (quantity represents revenue).

## Alert Levels

| Level | Condition | Action |
|-------|-----------|--------|
| **CRITICAL** | < 7 days until threshold | Restock immediately |
| **WARNING** | 7-30 days until threshold | Plan restock soon |
| **SAFE** | > 30 days until threshold | Monitor regularly |

## Data Requirements

- **Minimum**: 7 data points
- **Recommended**: 30+ data points (1 month)
- **Optimal**: 365+ data points (1 year) for seasonality detection

## Model Details

### Prophet Configuration

- **Daily Seasonality**: Enabled
- **Weekly Seasonality**: Enabled
- **Yearly Seasonality**: Auto (enabled if ≥365 days data)
- **Seasonality Mode**: Multiplicative
- **Changepoint Prior Scale**: 0.05 (conservative)

### Confidence Calculation

Confidence score (0-1) based on:
- Uncertainty band width (yhat_upper - yhat_lower)
- Relative to predicted values
- Higher confidence = narrower uncertainty bands

## Integration with Backend

Backend should call this service via HTTP:

```python
import httpx

async def get_demand_forecast(coop_no: str, product_id: str):
    # 1. Query historical data from database
    historical_data = await db.query(...)
    
    # 2. Call AI service
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://ai-service:8001/predict/demand",
            json={
                "historical_data": historical_data,
                "forecast_months": 3
            }
        )
    
    return response.json()
```

## Docker Deployment

```bash
docker build -t desahub-ai-service .
docker run -p 8001:8000 desahub-ai-service
```

## Environment Variables

Create `.env` file:

```bash
MODEL_CACHE_DIR=/app/models
LOG_LEVEL=INFO
HOST=0.0.0.0
PORT=8001
```

## Testing

```bash
# Test health endpoint
curl http://localhost:8001/health

# Test demand forecast
curl -X POST http://localhost:8001/predict/demand \
  -H "Content-Type: application/json" \
  -d @test_data/demand_request.json
```

## Performance

- **Training Time**: ~2-3 seconds per product (287 data points)
- **Memory Usage**: ~200-300MB per worker
- **Concurrent Requests**: Supports multiple via Uvicorn workers

## Troubleshooting

### Prophet Installation Issues

If Prophet fails to install:

```bash
# Install build dependencies (Ubuntu/Debian)
sudo apt-get install python3-dev build-essential

# Or use conda
conda install -c conda-forge prophet
```

### Memory Issues

For limited memory environments, reduce forecast period or historical data size.

## Development

```bash
# Format code
black app/

# Type checking
mypy app/

# Run tests
pytest tests/
```

## License

Internal use for DesaHub Digital Cooperatives Platform.
