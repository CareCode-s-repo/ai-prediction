from .base_predictor import BasePredictor
from typing import List, Dict


class RevenuePredictor(BasePredictor):
    def predict(self, historical_data: List[Dict], forecast_months: int) -> Dict:
        df = self.prepare_dataframe(historical_data)
        
        self.train_model(df)
        
        forecast = self.generate_forecast(forecast_months)
        
        weekly_predictions = self.extract_weekly_predictions(forecast)
        
        trend = self.calculate_trend(forecast)
        confidence = self.calculate_confidence(forecast)
        
        all_forecast_values = [p['value'] for p in weekly_predictions['forecast']]
        average_value = sum(all_forecast_values) / len(all_forecast_values) if all_forecast_values else 0
        
        return {
            'historical': weekly_predictions['historical'],
            'forecast': weekly_predictions['forecast'],
            'confidence': confidence,
            'trend': trend,
            'average_value': round(average_value, 2)
        }
