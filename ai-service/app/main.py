from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from dotenv import load_dotenv
import logging

load_dotenv()

from app.schemas.forecast_schemas import (
    ForecastRequest,
    StockDepletionRequest,
    ForecastResponse,
    StockDepletionResponse,
    HealthResponse,
    WeeklyForecastRequest,
    WeeklyForecastResponse,
    RecommendationRequest,
    RecommendationResponse
)
from app.models.demand_predictor import DemandPredictor
from app.models.stock_predictor import StockPredictor
from app.models.revenue_predictor import RevenuePredictor
from app.models.weekly_predictor import WeeklyPredictor
from app.models.insights_generator import InsightsGenerator
from app.models.recommendation_generator import RecommendationGenerator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="DesaHub AI Forecasting Service",
    description="AI service untuk prediksi demand, stock depletion, dan revenue forecasting menggunakan Prophet",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

demand_predictor = DemandPredictor()
stock_predictor = StockPredictor()
revenue_predictor = RevenuePredictor()
weekly_predictor = WeeklyPredictor()


@app.get("/", tags=["General"])
async def root():
    return {
        "service": "DesaHub AI Forecasting Service",
        "version": "1.0.0",
        "status": "running",
        "endpoints": [
            "/predict/demand",
            "/predict/stock-depletion",
            "/predict/revenue",
            "/health"
        ]
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )


@app.post("/predict/demand", response_model=ForecastResponse, tags=["Forecasting"])
async def predict_demand(request: ForecastRequest):
    try:
        logger.info(f"Received demand prediction request with {len(request.historical_data)} data points for {request.forecast_months} months")
        
        if len(request.historical_data) < 7:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Minimal 7 data points dibutuhkan untuk prediksi. Sediakan lebih banyak historical data."
            )
        
        historical_data = [
            {'date': item.date, 'quantity': item.quantity}
            for item in request.historical_data
        ]
        
        result = demand_predictor.predict(
            historical_data=historical_data,
            forecast_months=request.forecast_months
        )
        
        logger.info(f"Demand prediction completed. Trend: {result['trend']}, Confidence: {result['confidence']}")
        
        return ForecastResponse(**result)
        
    except ValueError as e:
        logger.error(f"Validation error in demand prediction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error in demand prediction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


@app.post("/predict/stock-depletion", response_model=StockDepletionResponse, tags=["Forecasting"])
async def predict_stock_depletion(request: StockDepletionRequest):
    try:
        logger.info(f"Received stock depletion request with {len(request.historical_data)} data points, current_stock={request.current_stock}, safety_threshold={request.safety_threshold}")
        
        if len(request.historical_data) < 7:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Minimal 7 data points dibutuhkan untuk prediksi. Sediakan lebih banyak historical data."
            )
        
        if request.current_stock < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current stock tidak boleh negatif."
            )
        
        if request.safety_threshold < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Safety threshold tidak boleh negatif."
            )
        
        historical_data = [
            {'date': item.date, 'quantity': item.quantity}
            for item in request.historical_data
        ]
        
        result = stock_predictor.predict(
            historical_data=historical_data,
            current_stock=request.current_stock,
            safety_threshold=request.safety_threshold,
            forecast_months=request.forecast_months
        )
        
        alert_info = result.get('alert')
        alert_level = alert_info.get('level') if alert_info else "None (SAFE)"
        alert_days = alert_info.get('days_until_critical') if alert_info else "N/A"
        logger.info(f"Stock depletion prediction completed. Alert level: {alert_level}, Days until critical: {alert_days}")
        
        return StockDepletionResponse(**result)
        
    except ValueError as e:
        logger.error(f"Validation error in stock depletion prediction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error in stock depletion prediction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


@app.post("/predict/revenue", response_model=ForecastResponse, tags=["Forecasting"])
async def predict_revenue(request: ForecastRequest):
    try:
        logger.info(f"Received revenue prediction request with {len(request.historical_data)} data points for {request.forecast_months} months")
        
        if len(request.historical_data) < 7:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Minimal 7 data points dibutuhkan untuk prediksi. Sediakan lebih banyak historical data."
            )
        
        historical_data = [
            {'date': item.date, 'quantity': item.quantity}
            for item in request.historical_data
        ]
        
        result = revenue_predictor.predict(
            historical_data=historical_data,
            forecast_months=request.forecast_months
        )
        
        logger.info(f"Revenue prediction completed. Trend: {result['trend']}, Confidence: {result['confidence']}")
        
        return ForecastResponse(**result)
        
    except ValueError as e:
        logger.error(f"Validation error in revenue prediction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error in revenue prediction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


@app.post("/predict/weekly-forecast", response_model=WeeklyForecastResponse, tags=["Forecasting"])
async def predict_weekly_forecast(request: WeeklyForecastRequest):
    try:
        logger.info(f"Received weekly forecast request for coop_no {request.coop_no}")
        
        predicted_demand = weekly_predictor.predict(request.actual_demand)
        predicted_revenue = weekly_predictor.predict(request.actual_revenue)
        
        insights = InsightsGenerator.generate(predicted_demand, predicted_revenue)
        
        # Round revenue to integer as requested in example: "predicted_revenue": [8200000, 11300000, ...]
        predicted_revenue_int = [int(round(r)) for r in predicted_revenue]
        
        return WeeklyForecastResponse(
            predicted_demand=predicted_demand,
            predicted_revenue=predicted_revenue_int,
            insights=insights
        )
    except Exception as e:
        logger.error(f"Error in weekly forecast prediction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Weekly forecast failed: {str(e)}"
        )


@app.post("/predict/product-recommendations", response_model=RecommendationResponse, tags=["Recommendations"])
async def predict_product_recommendations(request: RecommendationRequest):
    try:
        logger.info(f"Received product recommendation request for coop_no {request.coop_no}")
        
        result = RecommendationGenerator.generate(
            coop_no=request.coop_no,
            coop_name=request.coop_name,
            products=request.products,
            available_targets=request.available_targets
        )
        
        return RecommendationResponse(**result)
    except Exception as e:
        logger.error(f"Error in product recommendation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Product recommendation failed: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
