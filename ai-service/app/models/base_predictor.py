from prophet import Prophet
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import numpy as np


class BasePredictor:
    def __init__(self):
        self.model = None
    
    def prepare_dataframe(self, historical_data: List[Dict]) -> pd.DataFrame:
        df = pd.DataFrame([
            {'ds': pd.to_datetime(item['date']), 'y': float(item['quantity'])}
            for item in historical_data
        ])
        df = df.sort_values('ds').reset_index(drop=True)
        
        if df['y'].min() < 0:
            df['y'] = df['y'].clip(lower=0)
        
        return df
    
    def train_model(self, df: pd.DataFrame, **kwargs) -> Prophet:
        self.model = Prophet(
            daily_seasonality=True,
            weekly_seasonality=True,
            yearly_seasonality=True if len(df) >= 365 else False,
            seasonality_mode='multiplicative',
            changepoint_prior_scale=0.05,
            **kwargs
        )
        
        self.model.fit(df)
        return self.model
    
    def generate_forecast(self, forecast_months: int) -> pd.DataFrame:
        if self.model is None:
            raise ValueError("Model not trained. Call train_model first.")
        
        future_days = forecast_months * 30
        future = self.model.make_future_dataframe(periods=future_days, freq='D')
        forecast = self.model.predict(future)
        
        return forecast
    
    def calculate_trend(self, forecast: pd.DataFrame) -> str:
        recent_trend = forecast['trend'].tail(30).mean()
        past_trend = forecast['trend'].head(30).mean()
        
        change_percent = ((recent_trend - past_trend) / past_trend) * 100 if past_trend != 0 else 0
        
        if change_percent > 5:
            return "increasing"
        elif change_percent < -5:
            return "decreasing"
        else:
            return "stable"
    
    def calculate_confidence(self, forecast: pd.DataFrame) -> float:
        future_forecast = forecast.tail(30)
        
        uncertainty = (future_forecast['yhat_upper'] - future_forecast['yhat_lower']).mean()
        mean_value = future_forecast['yhat'].mean()
        
        if mean_value == 0:
            return 0.5
        
        confidence = 1 - (uncertainty / (2 * abs(mean_value)))
        confidence = max(0.0, min(1.0, confidence))
        
        return round(confidence, 2)
    
    def extract_monthly_predictions(self, forecast: pd.DataFrame, forecast_months: int) -> List[Dict]:
        today = datetime.now()
        predictions = []
        
        for i in range(1, forecast_months + 1):
            target_date = today + timedelta(days=30 * i)
            
            closest_forecast = forecast[forecast['ds'] >= target_date].iloc[0] if len(forecast[forecast['ds'] >= target_date]) > 0 else forecast.iloc[-1]
            
            predictions.append({
                'date': target_date.strftime('%Y-%m-%d'),
                'value': max(0, round(closest_forecast['yhat'], 2)),
                'lower_bound': max(0, round(closest_forecast['yhat_lower'], 2)),
                'upper_bound': max(0, round(closest_forecast['yhat_upper'], 2))
            })
        
        return predictions
    
    def extract_weekly_predictions(self, forecast: pd.DataFrame, weeks_back: int = 4, weeks_forward: int = 4) -> Dict:
        """
        Extract weekly predictions for historical and forecast data
        Returns 4 weeks historical + 4 weeks forecast by default
        """
        today = datetime.now()
        
        # Historical: 4 weeks before today
        historical = []
        for i in range(weeks_back, 0, -1):
            week_start = today - timedelta(weeks=i)
            week_end = week_start + timedelta(weeks=1)
            
            # Get data for this week from forecast DataFrame
            week_data = forecast[
                (forecast['ds'] >= week_start) & 
                (forecast['ds'] < week_end)
            ]
            
            if len(week_data) > 0:
                historical.append({
                    'week': week_start.strftime('%Y-%m-%d'),
                    'value': max(0, round(week_data['yhat'].mean(), 2)),
                    'lower_bound': max(0, round(week_data['yhat_lower'].mean(), 2)),
                    'upper_bound': max(0, round(week_data['yhat_upper'].mean(), 2))
                })
        
        # Forecast: 4 weeks after today
        forecast_data = []
        for i in range(1, weeks_forward + 1):
            week_start = today + timedelta(weeks=i)
            week_end = week_start + timedelta(weeks=1)
            
            week_data = forecast[
                (forecast['ds'] >= week_start) & 
                (forecast['ds'] < week_end)
            ]
            
            if len(week_data) > 0:
                forecast_data.append({
                    'week': week_start.strftime('%Y-%m-%d'),
                    'value': max(0, round(week_data['yhat'].mean(), 2)),
                    'lower_bound': max(0, round(week_data['yhat_lower'].mean(), 2)),
                    'upper_bound': max(0, round(week_data['yhat_upper'].mean(), 2))
                })
        
        return {
            'historical': historical,
            'forecast': forecast_data
        }
