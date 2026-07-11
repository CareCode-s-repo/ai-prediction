from .base_predictor import BasePredictor
from typing import List, Dict
from datetime import datetime, timedelta
import pandas as pd


class StockPredictor(BasePredictor):
    def predict(self, historical_data: List[Dict], current_stock: float, 
                safety_threshold: float, forecast_months: int) -> Dict:
        df = self.prepare_dataframe(historical_data)
        
        self.train_model(df)
        
        forecast = self.generate_forecast(forecast_months)
        
        weekly_predictions = self.extract_weekly_predictions(forecast)
        
        trend = self.calculate_trend(forecast)
        confidence = self.calculate_confidence(forecast)
        
        all_forecast_values = [p['value'] for p in weekly_predictions['forecast']]
        average_value = sum(all_forecast_values) / len(all_forecast_values) if all_forecast_values else 0
        
        future_forecast = forecast[forecast['ds'] > datetime.now()]
        avg_daily_consumption = future_forecast['yhat'].head(30).mean()
        avg_daily_consumption = max(0, avg_daily_consumption)
        
        alert = self._generate_stock_alert(
            current_stock, 
            safety_threshold, 
            avg_daily_consumption
        )
        
        # Only return alert if level is WARNING or CRITICAL, otherwise return None
        if alert and alert.get('level') == 'SAFE':
            alert = None
        
        return {
            'alert': alert,
            'current_stock': current_stock,
            'safety_threshold': safety_threshold,
            'average_daily_consumption': round(avg_daily_consumption, 2)
        }
    
    def _generate_stock_alert(self, current_stock: float, safety_threshold: float, 
                             avg_daily_consumption: float) -> Dict:
        if avg_daily_consumption == 0:
            return {
                'level': 'SAFE',
                'days_until_critical': None,
                'depletion_date': None,
                'recommendation': 'Konsumsi produk sangat rendah. Monitor secara berkala.'
            }
        
        stock_buffer = current_stock - safety_threshold
        
        if stock_buffer <= 0:
            return {
                'level': 'CRITICAL',
                'days_until_critical': 0,
                'depletion_date': datetime.now().strftime('%Y-%m-%d'),
                'recommendation': f'URGENT: Stok sudah di bawah batas aman! Restock segera minimal {int(avg_daily_consumption * 60)} unit.'
            }
        
        days_until_critical = int(stock_buffer / avg_daily_consumption)
        depletion_date = (datetime.now() + timedelta(days=days_until_critical)).strftime('%Y-%m-%d')
        
        if days_until_critical < 7:
            level = 'CRITICAL'
            restock_qty = int(avg_daily_consumption * 60)
            recommendation = f'CRITICAL: Stok mencapai batas aman dalam {days_until_critical} hari ({depletion_date}). Restock {restock_qty} unit SEGERA!'
        elif days_until_critical < 30:
            level = 'WARNING'
            restock_qty = int(avg_daily_consumption * 60)
            recommendation = f'WARNING: Stok mencapai batas aman dalam {days_until_critical} hari ({depletion_date}). Rencanakan restock {restock_qty} unit dalam {days_until_critical - 7} hari.'
        else:
            level = 'SAFE'
            recommendation = f'Stok aman untuk {days_until_critical} hari. Restock berikutnya direkomendasikan sekitar {(datetime.now() + timedelta(days=days_until_critical - 14)).strftime("%d %B %Y")}.'
        
        return {
            'level': level,
            'days_until_critical': days_until_critical,
            'depletion_date': depletion_date,
            'recommendation': recommendation
        }
