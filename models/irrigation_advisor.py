from datetime import datetime, timedelta
from typing import List

class IrrigationAdvisor:
    """Smart irrigation recommendations based on crop, weather, and soil data"""
    
    def __init__(self):
        # Crop water requirements (liters per day per acre)
        self.crop_water_needs = {
            "wheat": {"min": 450, "max": 650, "critical_stages": ["germination", "tillering", "flowering"]},
            "rice": {"min": 700, "max": 1200, "critical_stages": ["transplanting", "panicle_initiation", "flowering"]},
            "corn": {"min": 500, "max": 800, "critical_stages": ["knee_high", "tasseling", "grain_fill"]},
            "cotton": {"min": 550, "max": 900, "critical_stages": ["square_formation", "boll_formation"]},
            "tomato": {"min": 400, "max": 700, "critical_stages": ["flowering", "fruit_development"]},
            "sugarcane": {"min": 1000, "max": 1500, "critical_stages": ["tillering", "grand_growth"]},
            "soybean": {"min": 450, "max": 700, "critical_stages": ["flowering", "pod_fill"]},
        }
    
    def recommend(
        self,
        crop_type: str,
        soil_moisture: float,  # percentage
        temperature: float,    # Celsius
        humidity: float,       # percentage
        rainfall: float,       # mm (last 24 hours)
        field_size: float      # acres
    ) -> dict:
        """
        Generate irrigation schedule recommendation
        """
        try:
            crop_lower = crop_type.lower()
            
            # Get crop water requirements
            crop_data = self.crop_water_needs.get(crop_lower, {
                "min": 500,
                "max": 750,
                "critical_stages": ["general"]
            })
            
            # Calculate base water need
            base_water_need = (crop_data["min"] + crop_data["max"]) / 2
            
            # Adjust for weather conditions
            weather_adjustment = self._calculate_weather_adjustment(
                temperature, humidity, rainfall, soil_moisture
            )
            
            # Calculate actual water requirement
            daily_water_need = base_water_need * weather_adjustment * field_size
            
            # Account for recent rainfall
            rainfall_contribution = rainfall * 10000 * 0.7  # 70% effective rainfall
            net_water_need = max(0, daily_water_need - rainfall_contribution)
            
            # Generate irrigation schedule
            schedule = self._generate_schedule(
                net_water_need=net_water_need,
                soil_moisture=soil_moisture,
                field_size=field_size
            )
            
            # Recommend irrigation method
            method = self._recommend_method(crop_lower, soil_moisture, field_size)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                crop=crop_lower,
                soil_moisture=soil_moisture,
                method=method,
                schedule=schedule
            )
            
            # Calculate water savings
            water_savings = self._calculate_savings(method, field_size)
            
            return {
                "crop": crop_type,
                "field_size_acres": field_size,
                "daily_water_need_liters": round(net_water_need, 2),
                "weather_adjustment_factor": round(weather_adjustment, 2),
                "irrigation_method": method,
                "schedule": schedule,
                "soil_moisture_status": self._moisture_status(soil_moisture),
                "recommendations": recommendations,
                "water_savings": water_savings,
                "next_irrigation": schedule[0]["time"] if schedule else "Not needed today",
                "is_optimal": soil_moisture > 40 and rainfall > 5
            }
        except Exception as e:
            raise Exception(f"Irrigation recommendation failed: {str(e)}")
    
    def _calculate_weather_adjustment(
        self,
        temperature: float,
        humidity: float,
        rainfall: float,
        soil_moisture: float
    ) -> float:
        """Calculate adjustment factor based on weather"""
        adjustment = 1.0
        
        # Temperature adjustment
        if temperature > 35:
            adjustment += 0.3
        elif temperature > 30:
            adjustment += 0.15
        elif temperature < 15:
            adjustment -= 0.2
        
        # Humidity adjustment
        if humidity < 30:
            adjustment += 0.2
        elif humidity > 80:
            adjustment -= 0.15
        
        # Soil moisture adjustment
        if soil_moisture < 20:
            adjustment += 0.4
        elif soil_moisture < 40:
            adjustment += 0.2
        elif soil_moisture > 70:
            adjustment -= 0.3
        
        return max(0.5, adjustment)
    
    def _generate_schedule(
        self,
        net_water_need: float,
        soil_moisture: float,
        field_size: float
    ) -> List[dict]:
        """Generate irrigation time schedule"""
        schedule = []
        
        if net_water_need <= 0:
            return schedule
        
        # Determine number of sessions based on water need
        if net_water_need > 10000:
            sessions = 2
        else:
            sessions = 1
        
        water_per_session = net_water_need / sessions
        
        if sessions == 1:
            schedule.append({
                "time": "06:00 AM",
                "duration_minutes": self._calculate_duration(water_per_session, field_size),
                "water_liters": round(water_per_session, 2),
                "method": "Full irrigation"
            })
        else:
            schedule.append({
                "time": "06:00 AM",
                "duration_minutes": self._calculate_duration(water_per_session, field_size),
                "water_liters": round(water_per_session, 2),
                "method": "Morning irrigation"
            })
            schedule.append({
                "time": "04:00 PM",
                "duration_minutes": self._calculate_duration(water_per_session, field_size),
                "water_liters": round(water_per_session, 2),
                "method": "Evening irrigation"
            })
        
        return schedule
    
    def _calculate_duration(self, water_liters: float, field_size: float) -> int:
        """Calculate irrigation duration in minutes"""
        # Assume flow rate of 10 liters per minute per acre
        flow_rate = 10 * field_size
        return max(15, int(water_liters / flow_rate))
    
    def _recommend_method(
        self,
        crop: str,
        soil_moisture: float,
        field_size: float
    ) -> str:
        """Recommend best irrigation method"""
        if field_size > 10:
            return "Drip irrigation (most efficient for large fields)"
        elif crop in ["tomato", "cotton", "sugarcane"]:
            return "Drip irrigation (recommended for this crop)"
        elif soil_moisture < 30:
            return "Sprinkler irrigation (quick moisture recovery)"
        else:
            return "Flood irrigation (traditional method)"
    
    def _generate_recommendations(
        self,
        crop: str,
        soil_moisture: float,
        method: str,
        schedule: List[dict]
    ) -> List[str]:
        """Generate irrigation recommendations"""
        recommendations = []
        
        if soil_moisture < 30:
            recommendations.append("Soil is very dry - irrigate immediately")
        elif soil_moisture > 70:
            recommendations.append("Soil moisture is good - can delay irrigation")
        
        if "drip" in method.lower():
            recommendations.append("Check drip lines for clogs regularly")
            recommendations.append("Use fertilizer through drip system (fertigation)")
        
        recommendations.append("Irrigate early morning or late evening to reduce evaporation")
        recommendations.append("Monitor soil moisture regularly")
        recommendations.append("Mulch around plants to retain moisture")
        
        return recommendations
    
    def _calculate_savings(self, method: str, field_size: float) -> dict:
        """Calculate potential water savings with recommended method"""
        if "drip" in method.lower():
            savings_percent = 40
        elif "sprinkler" in method.lower():
            savings_percent = 20
        else:
            savings_percent = 0
        
        return {
            "method": method,
            "water_savings_percent": savings_percent,
            "estimated_annual_savings_liters": round(savings_percent * field_size * 100000 / 100, 2)
        }
    
    def _moisture_status(self, moisture: float) -> str:
        """Get moisture status description"""
        if moisture < 20:
            return "Critical - Very Dry"
        elif moisture < 40:
            return "Low - Needs Irrigation"
        elif moisture < 60:
            return "Optimal"
        elif moisture < 80:
            return "Good"
        else:
            return "High - Reduce Irrigation"
