from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class HistoricalDataPoint(BaseModel):
    date: str = Field(..., description="Date in YYYY-MM-DD format")
    quantity: float = Field(..., description="Quantity sold or stocked")


class ForecastRequest(BaseModel):
    historical_data: List[HistoricalDataPoint] = Field(..., description="Historical sales/stock data")
    forecast_months: int = Field(3, ge=1, le=12, description="Number of months to forecast (1-12)")
    product_name: Optional[str] = Field(None, description="Product name for context")


class StockDepletionRequest(ForecastRequest):
    current_stock: float = Field(..., description="Current stock quantity")
    safety_threshold: float = Field(..., description="Minimum safe stock level")


class WeeklyDataPoint(BaseModel):
    week: str = Field(..., description="Week start date in YYYY-MM-DD format")
    value: float = Field(..., description="Predicted or historical value")
    lower_bound: Optional[float] = Field(None, description="Lower confidence bound")
    upper_bound: Optional[float] = Field(None, description="Upper confidence bound")


class StockAlert(BaseModel):
    level: str = Field(..., description="Alert level: SAFE, WARNING, CRITICAL")
    days_until_critical: Optional[int] = Field(None, description="Days until stock reaches safety threshold")
    depletion_date: Optional[str] = Field(None, description="Estimated date when stock becomes critical")
    recommendation: str = Field(..., description="Action recommendation")


class ForecastResponse(BaseModel):
    historical: List[WeeklyDataPoint] = Field(..., description="Historical data (4 weeks)")
    forecast: List[WeeklyDataPoint] = Field(..., description="Forecast predictions (4 weeks)")
    confidence: float = Field(..., description="Model confidence score (0-1)")
    trend: str = Field(..., description="Overall trend: increasing, decreasing, stable")
    average_value: float = Field(..., description="Average predicted value")


class StockDepletionResponse(BaseModel):
    alert: Optional[StockAlert] = Field(None, description="Stock alert information (WARNING or CRITICAL only, null if SAFE)")
    current_stock: float = Field(..., description="Current stock level")
    safety_threshold: float = Field(..., description="Safety stock threshold")
    average_daily_consumption: float = Field(..., description="Average daily consumption rate")


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str = "1.0.0"


class WeeklyForecastRequest(BaseModel):
    coop_no: str = Field(..., description="Cooperative number")
    actual_demand: List[float] = Field(..., description="Actual demand values (4 weeks)")
    actual_revenue: List[float] = Field(..., description="Actual revenue values (4 weeks)")


class InsightsResponse(BaseModel):
    demand_title: str
    demand_analysis: str
    demand_recommendation: str
    revenue_title: str
    revenue_analysis: str
    revenue_recommendation: str


class WeeklyForecastResponse(BaseModel):
    predicted_demand: List[float] = Field(..., description="Actual demand with predicted demand (8 values)")
    predicted_revenue: List[float] = Field(..., description="Actual revenue with predicted revenue (8 values)")
    insights: InsightsResponse


class TargetCoop(BaseModel):
    coop_no: str
    coop_name: str


class ProductStatus(BaseModel):
    product_id: str
    product_name: str
    current_qty: float
    safety_threshold: float


class RecommendationRequest(BaseModel):
    coop_no: str
    coop_name: Optional[str] = None
    available_targets: List[TargetCoop] = Field(default=[], description="Available target cooperatives for product requests")
    products: List[ProductStatus]


class InsightDetail(BaseModel):
    title: str
    analysis_text: str
    recommendation_text: str


class RecommendationItem(BaseModel):
    product_id: str
    product_name: str
    timeframe: str
    target_coop_no: str
    target_coop_name: str
    insights: InsightDetail


class RecommendationResponse(BaseModel):
    status: str = "success"
    coop_no: str
    coop_name: Optional[str] = None
    recommendations: List[RecommendationItem]


