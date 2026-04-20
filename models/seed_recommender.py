from typing import List

class SeedRecommender:
    """AI-powered seed and fertilizer recommendations"""
    
    def __init__(self):
        # Crop suitability database
        self.crop_database = {
            "alluvial": {
                "ph_range": (6.5, 7.5),
                "best_crops": ["rice", "wheat", "sugarcane", "maize"],
                "good_crops": ["cotton", "soybean", "jute"]
            },
            "clay": {
                "ph_range": (6.0, 8.0),
                "best_crops": ["rice", "wheat", "lentils"],
                "good_crops": ["cotton", "sugarcane"]
            },
            "sandy": {
                "ph_range": (6.0, 7.0),
                "best_crops": ["groundnut", "millet", "cotton"],
                "good_crops": ["maize", " pulses"]
            },
            "loamy": {
                "ph_range": (6.0, 7.5),
                "best_crops": ["wheat", "rice", "cotton", "soybean", "vegetables"],
                "good_crops": ["sugarcane", "maize"]
            }
        }
        
        # Fertilizer recommendations based on nutrient deficiency
        self.fertilizer_database = {
            "nitrogen": {
                "deficient": ["Urea (46% N)", "Ammonium Sulphate (21% N)", "DAP (18% N)"],
                "sufficient": ["Light application of Urea"]
            },
            "phosphorus": {
                "deficient": ["Single Super Phosphate (SSP)", "DAP (46% P2O5)", "Rock Phosphate"],
                "sufficient": ["Light application of SSP"]
            },
            "potassium": {
                "deficient": ["Muriate of Potash (MOP)", "Sulphate of Potash (SOP)"],
                "sufficient": ["Light application of MOP"]
            }
        }
    
    def recommend(
        self,
        location: str,
        soil_type: str,
        soil_ph: float,
        nitrogen: float,
        phosphorus: float,
        potassium: float,
        season: str,
        crop_history: List[str]
    ) -> dict:
        """
        Generate seed and fertilizer recommendations
        """
        try:
            soil_lower = soil_type.lower()
            season_lower = season.lower()
            
            # Get soil data
            soil_data = self.crop_database.get(soil_lower, self.crop_database["loamy"])
            
            # Check pH suitability
            ph_suitable = soil_data["ph_range"][0] <= soil_ph <= soil_data["ph_range"][1]
            
            # Recommend crops
            recommended_crops = self._recommend_crops(
                soil_data=soil_data,
                ph_suitable=ph_suitable,
                season=season_lower,
                crop_history=crop_history
            )
            
            # Recommend fertilizers
            fertilizer_recommendation = self._recommend_fertilizers(
                nitrogen=nitrogen,
                phosphorus=phosphorus,
                potassium=potassium
            )
            
            # Generate detailed recommendations
            crop_details = self._get_crop_details(recommended_crops[:3])
            
            return {
                "location": location,
                "soil_analysis": {
                    "soil_type": soil_type,
                    "ph": soil_ph,
                    "ph_status": "Optimal" if ph_suitable else "Needs Adjustment",
                    "nitrogen_level": self._nutrient_level(nitrogen, "nitrogen"),
                    "phosphorus_level": self._nutrient_level(phosphorus, "phosphorus"),
                    "potassium_level": self._nutrient_level(potassium, "potassium")
                },
                "recommended_crops": recommended_crops[:5],
                "crop_details": crop_details,
                "fertilizer_recommendation": fertilizer_recommendation,
                "soil_amendments": self._recommend_soil_amendments(soil_ph, soil_lower),
                "seasonal_advice": self._seasonal_advice(season_lower, recommended_crops[0] if recommended_crops else None),
                "estimated_yield": self._estimate_yield(recommended_crops[0] if recommended_crops else None, soil_lower)
            }
        except Exception as e:
            raise Exception(f"Seed recommendation failed: {str(e)}")
    
    def _recommend_crops(
        self,
        soil_data: dict,
        ph_suitable: bool,
        season: str,
        crop_history: List[str]
    ) -> List[str]:
        """Recommend best crops based on soil and season"""
        recommended = []
        
        # Season-based filtering
        kharif_crops = ["rice", "cotton", "soybean", "maize", "groundnut", "millet"]
        rabi_crops = ["wheat", "lentils", "mustard", "barley", "chickpea"]
        zaid_crops = ["vegetables", "cucumber", "watermelon", "fodder"]
        
        seasonal_crops = {
            "kharif": kharif_crops,
            "rabi": rabi_crops,
            "zaid": zaid_crops,
            "summer": zaid_crops
        }.get(season, kharif_crops + rabi_crops)
        
        # Filter by soil suitability
        best_crops = soil_data["best_crops"]
        good_crops = soil_data["good_crops"]
        
        # Avoid crops grown recently (crop rotation)
        avoid_crops = [c.lower() for c in crop_history[-2:]]
        
        for crop in best_crops:
            if crop in seasonal_crops and crop not in avoid_crops:
                recommended.append(crop)
        
        for crop in good_crops:
            if crop in seasonal_crops and crop not in avoid_crops and len(recommended) < 5:
                recommended.append(crop)
        
        if not recommended:
            recommended = seasonal_crops[:3]
        
        return recommended
    
    def _recommend_fertilizers(
        self,
        nitrogen: float,
        phosphorus: float,
        potassium: float
    ) -> dict:
        """Recommend fertilizers based on soil test"""
        recommendations = {
            "nitrogen": {
                "level": self._nutrient_level(nitrogen, "nitrogen"),
                "fertilizers": [],
                "application_rate": ""
            },
            "phosphorus": {
                "level": self._nutrient_level(phosphorus, "phosphorus"),
                "fertilizers": [],
                "application_rate": ""
            },
            "potassium": {
                "level": self._nutrient_level(potassium, "potassium"),
                "fertilizers": [],
                "application_rate": ""
            }
        }
        
        # Nitrogen recommendation
        if nitrogen < 200:
            recommendations["nitrogen"]["fertilizers"] = self.fertilizer_database["nitrogen"]["deficient"]
            recommendations["nitrogen"]["application_rate"] = "120-150 kg/acre"
        else:
            recommendations["nitrogen"]["fertilizers"] = self.fertilizer_database["nitrogen"]["sufficient"]
            recommendations["nitrogen"]["application_rate"] = "60-80 kg/acre"
        
        # Phosphorus recommendation
        if phosphorus < 20:
            recommendations["phosphorus"]["fertilizers"] = self.fertilizer_database["phosphorus"]["deficient"]
            recommendations["phosphorus"]["application_rate"] = "50-60 kg/acre"
        else:
            recommendations["phosphorus"]["fertilizers"] = self.fertilizer_database["phosphorus"]["sufficient"]
            recommendations["phosphorus"]["application_rate"] = "25-30 kg/acre"
        
        # Potassium recommendation
        if potassium < 150:
            recommendations["potassium"]["fertilizers"] = self.fertilizer_database["potassium"]["deficient"]
            recommendations["potassium"]["application_rate"] = "40-50 kg/acre"
        else:
            recommendations["potassium"]["fertilizers"] = self.fertilizer_database["potassium"]["sufficient"]
            recommendations["potassium"]["application_rate"] = "20-30 kg/acre"
        
        return recommendations
    
    def _get_crop_details(self, crops: List[str]) -> List[dict]:
        """Get detailed information about recommended crops"""
        crop_info = {
            "rice": {"variety": "Pusa Basmati 1121", "duration": "120-150 days", "yield": "25-30 quintals/acre"},
            "wheat": {"variety": "HD-2967", "duration": "110-130 days", "yield": "20-25 quintals/acre"},
            "cotton": {"variety": "Bt Cotton RCH-2", "duration": "160-180 days", "yield": "15-20 quintals/acre"},
            "soybean": {"variety": "JS-335", "duration": "90-100 days", "yield": "10-12 quintals/acre"},
            "maize": {"variety": "HQPM-1", "duration": "90-100 days", "yield": "25-30 quintals/acre"},
        }
        
        details = []
        for crop in crops:
            if crop in crop_info:
                details.append({
                    "crop": crop,
                    "variety": crop_info[crop]["variety"],
                    "duration": crop_info[crop]["duration"],
                    "expected_yield": crop_info[crop]["yield"]
                })
        
        return details
    
    def _recommend_soil_amendments(self, ph: float, soil_type: str) -> List[str]:
        """Recommend soil amendments"""
        amendments = []
        
        if ph < 6.0:
            amendments.append("Apply lime (2-3 tons/acre) to increase pH")
        elif ph > 8.0:
            amendments.append("Apply gypsum or sulfur to decrease pH")
        
        if soil_type == "sandy":
            amendments.append("Add organic matter to improve water retention")
        elif soil_type == "clay":
            amendments.append("Add sand and organic matter to improve drainage")
        
        amendments.append("Add compost or farmyard manure (5-10 tons/acre)")
        
        return amendments
    
    def _seasonal_advice(self, season: str, crop: str) -> str:
        """Provide seasonal farming advice"""
        advice = {
            "kharif": f"Monsoon season - ideal for {crop or 'rice/cotton'}. Ensure proper drainage.",
            "rabi": f"Winter season - suitable for {crop or 'wheat/lentils'}. Plan irrigation schedule.",
            "zaid": f"Summer season - grow {crop or 'vegetables/melons'} with adequate irrigation.",
            "summer": f"Hot season - focus on drought-resistant crops and water conservation."
        }
        return advice.get(season, "Consult local agricultural office for best seasonal practices")
    
    def _estimate_yield(self, crop: str, soil_type: str) -> str:
        """Estimate potential yield"""
        yields = {
            "rice": "25-30 quintals/acre",
            "wheat": "20-25 quintals/acre",
            "cotton": "15-20 quintals/acre",
            "soybean": "10-12 quintals/acre",
        }
        return yields.get(crop, "Varies based on crop variety and management")
    
    def _nutrient_level(self, value: float, nutrient: str) -> str:
        """Classify nutrient level"""
        ranges = {
            "nitrogen": {"low": 200, "medium": 400},
            "phosphorus": {"low": 20, "medium": 40},
            "potassium": {"low": 150, "medium": 300}
        }
        
        if value < ranges[nutrient]["low"]:
            return "Low - Deficient"
        elif value < ranges[nutrient]["medium"]:
            return "Medium - Adequate"
        else:
            return "High - Sufficient"
