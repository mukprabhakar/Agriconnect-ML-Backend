import numpy as np
from datetime import datetime, timedelta
from typing import Optional, List

class PricePredictor:
    """Crop price prediction using time-series forecasting"""
    
    def __init__(self):
        # Historical price data (mock - in production, use real database)
        self.price_database = {
            "wheat": {"base_price": 2275, "volatility": 0.08, "trend": "upward"},
            "rice": {"base_price": 2100, "volatility": 0.06, "trend": "stable"},
            "corn": {"base_price": 1850, "volatility": 0.10, "trend": "upward"},
            "cotton": {"base_price": 6500, "volatility": 0.12, "trend": "downward"},
            "soybean": {"base_price": 4200, "volatility": 0.09, "trend": "stable"},
            "tomato": {"base_price": 1500, "volatility": 0.20, "trend": "volatile"},
            "potato": {"base_price": 1200, "volatility": 0.15, "trend": "stable"},
            "onion": {"base_price": 1800, "volatility": 0.25, "trend": "volatile"},
        }
    
    def predict(
        self,
        crop: str,
        current_price: float,
        days_ahead: int = 30,
        location: Optional[str] = None
    ) -> dict:
        """
        Predict future crop prices using time-series analysis
        """
        try:
            crop_lower = crop.lower()
            
            # Get crop data or use defaults
            crop_data = self.price_database.get(crop_lower, {
                "base_price": current_price,
                "volatility": 0.10,
                "trend": "stable"
            })
            
            # Generate price predictions for next N days
            predictions = self._generate_predictions(
                current_price=current_price,
                volatility=crop_data["volatility"],
                trend=crop_data["trend"],
                days=days_ahead
            )
            
            # Calculate statistics
            predicted_prices = [p["price"] for p in predictions]
            min_price = min(predicted_prices)
            max_price = max(predicted_prices)
            avg_price = np.mean(predicted_prices)
            
            # Find best day to sell
            best_day = max(predictions, key=lambda x: x["price"])
            
            # Determine trend
            trend = self._calculate_trend(predictions)
            
            # Generate suggestion
            suggestion = self._generate_suggestion(
                crop=crop,
                current_price=current_price,
                predicted_avg=avg_price,
                trend=trend,
                days_ahead=days_ahead
            )
            
            return {
                "crop": crop,
                "current_price": current_price,
                "predictions": predictions,
                "statistics": {
                    "min_price": round(min_price, 2),
                    "max_price": round(max_price, 2),
                    "avg_price": round(avg_price, 2),
                    "price_change_percent": round(((avg_price - current_price) / current_price) * 100, 2)
                },
                "trend": trend,
                "best_day_to_sell": {
                    "date": best_day["date"],
                    "price": best_day["price"],
                    "days_from_now": best_day["days_ahead"]
                },
                "confidence": self._calculate_confidence(days_ahead, trend),
                "suggestion": suggestion,
                "location_factor": location if location else "General market"
            }
        except Exception as e:
            raise Exception(f"Price prediction failed: {str(e)}")
    
    def _generate_predictions(
        self,
        current_price: float,
        volatility: float,
        trend: str,
        days: int
    ) -> List[dict]:
        """Generate daily price predictions"""
        np.random.seed(42)  # For reproducibility
        
        predictions = []
        price = current_price
        
        # Trend factor
        trend_factor = {
            "upward": 0.001,
            "downward": -0.001,
            "stable": 0.0,
            "volatile": 0.0
        }.get(trend, 0.0)
        
        for day in range(1, days + 1):
            # Random walk with trend
            daily_change = np.random.normal(trend_factor, volatility / np.sqrt(365))
            price = price * (1 + daily_change)
            
            # Add seasonal patterns (weekly)
            weekly_factor = 1 + 0.02 * np.sin(2 * np.pi * day / 7)
            adjusted_price = price * weekly_factor
            
            predictions.append({
                "date": (datetime.now() + timedelta(days=day)).strftime("%Y-%m-%d"),
                "price": round(adjusted_price, 2),
                "days_ahead": day
            })
        
        return predictions
    
    def _calculate_trend(self, predictions: List[dict]) -> str:
        """Calculate overall trend from predictions"""
        if len(predictions) < 2:
            return "stable"
        
        first_half = np.mean([p["price"] for p in predictions[:len(predictions)//2]])
        second_half = np.mean([p["price"] for p in predictions[len(predictions)//2:]])
        
        change_percent = ((second_half - first_half) / first_half) * 100
        
        if change_percent > 2:
            return "rising"
        elif change_percent < -2:
            return "falling"
        else:
            return "stable"
    
    def _calculate_confidence(self, days_ahead: int, trend: str) -> float:
        """Calculate prediction confidence"""
        # Confidence decreases with time
        time_factor = max(0.5, 1 - (days_ahead / 365))
        
        # Trend affects confidence
        trend_confidence = {
            "stable": 1.0,
            "rising": 0.85,
            "falling": 0.85,
            "volatile": 0.65
        }.get(trend, 0.8)
        
        return round(time_factor * trend_confidence, 2)
    
    def _generate_suggestion(
        self,
        crop: str,
        current_price: float,
        predicted_avg: float,
        trend: str,
        days_ahead: int
    ) -> str:
        """Generate actionable selling suggestion"""
        change_percent = ((predicted_avg - current_price) / current_price) * 100
        
        if trend == "rising" and change_percent > 5:
            return f"Prices expected to rise by {change_percent:.1f}% in {days_ahead} days. Consider holding your stock for better returns."
        elif trend == "falling" and change_percent < -5:
            return f"Prices may drop by {abs(change_percent):.1f}% soon. Consider selling now to avoid losses."
        elif trend == "stable":
            return f"Prices expected to remain stable. Sell when you need cash or have storage constraints."
        else:
            return f"Monitor market trends closely. Consider selling in tranches to minimize risk."
