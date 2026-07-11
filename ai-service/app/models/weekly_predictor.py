import numpy as np
from typing import List

class WeeklyPredictor:
    def predict(self, actual_values: List[float]) -> List[float]:
        # Filter values that are not 0.0 or less to build the forecast model
        clean_values = [v for v in actual_values if v > 0]
        
        # If no valid data, fallback to zeros
        if not clean_values:
            return [0.0] * 8
            
        # We need exactly 4 steps ahead (weeks 5, 6, 7, 8)
        forecast_values = []
        needed = 4
        
        if len(clean_values) == 1:
            val = clean_values[0]
            forecast_values = [val] * needed
        elif len(clean_values) == 2:
            diff = clean_values[1] - clean_values[0]
            last_val = clean_values[1]
            for i in range(1, needed + 1):
                pred = last_val + diff * i
                forecast_values.append(max(0.0, float(pred)))
        else:
            x = np.arange(len(clean_values))
            y = np.array(clean_values)
            slope, intercept = np.polyfit(x, y, 1)
            last_idx = len(clean_values) - 1
            for i in range(1, needed + 1):
                pred = slope * (last_idx + i) + intercept
                forecast_values.append(max(0.0, float(pred)))
                
        # Construct the output array:
        # [Actual_1, Actual_2, Actual_3, Actual_4, Forecast_1, Forecast_2, Forecast_3, Forecast_4]
        # Keep weeks 1-4 EXACTLY as sent in the request (including 0.0 values if any)
        actual_part = list(actual_values[:4])
        # Ensure it has exactly 4 elements
        while len(actual_part) < 4:
            actual_part.append(0.0)
            
        result = actual_part + forecast_values
        
        return [round(v, 2) for v in result[:8]]
