from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import os
from dotenv import load_dotenv

from models.disease_detector import DiseaseDetector
from models.price_predictor import PricePredictor
from models.irrigation_advisor import IrrigationAdvisor
from models.seed_recommender import SeedRecommender
from services.openai_service import OpenAIService

load_dotenv()

app = FastAPI(
    title="AgriConnect ML Backend",
    description="Machine Learning services for agricultural intelligence",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ML Models
disease_detector = DiseaseDetector()
price_predictor = PricePredictor()
irrigation_advisor = IrrigationAdvisor()
seed_recommender = SeedRecommender()
openai_service = OpenAIService()

# Request/Response Models
class IrrigationRequest(BaseModel):
    crop_type: str
    soil_moisture: float
    temperature: float
    humidity: float
    rainfall: float
    field_size: float  # acres

class SeedRecommendationRequest(BaseModel):
    location: str
    soil_type: str
    soil_ph: float
    nitrogen: float
    phosphorus: float
    potassium: float
    season: str
    crop_history: List[str]

class ChatRequest(BaseModel):
    message: str
    language: str = "en"
    context: Optional[str] = None

class PricePredictionRequest(BaseModel):
    crop: str
    current_price: float
    location: Optional[str] = None
    days_ahead: int = 30

# Health Check
@app.get("/")
async def root():
    return {
        "status": "healthy",
        "service": "AgriConnect ML Backend",
        "version": "1.0.0"
    }

# Disease Detection Endpoint
@app.post("/api/v1/disease/detect")
async def detect_disease(image: UploadFile = File(...)):
    """Detect crop disease from image"""
    try:
        if not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        result = await disease_detector.predict(image)
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Price Prediction Endpoint
@app.post("/api/v1/predict/price")
async def predict_price(request: PricePredictionRequest):
    """Predict future crop prices"""
    try:
        prediction = price_predictor.predict(
            crop=request.crop,
            current_price=request.current_price,
            days_ahead=request.days_ahead,
            location=request.location
        )
        return {
            "success": True,
            "data": prediction
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Irrigation Recommendation Endpoint
@app.post("/api/v1/irrigation/recommend")
async def recommend_irrigation(request: IrrigationRequest):
    """Get irrigation schedule recommendation"""
    try:
        recommendation = irrigation_advisor.recommend(
            crop_type=request.crop_type,
            soil_moisture=request.soil_moisture,
            temperature=request.temperature,
            humidity=request.humidity,
            rainfall=request.rainfall,
            field_size=request.field_size
        )
        return {
            "success": True,
            "data": recommendation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Seed & Fertilizer Recommendation Endpoint
@app.post("/api/v1/seeds/recommend")
async def recommend_seeds(request: SeedRecommendationRequest):
    """Get seed and fertilizer recommendations"""
    try:
        recommendation = seed_recommender.recommend(
            location=request.location,
            soil_type=request.soil_type,
            soil_ph=request.soil_ph,
            nitrogen=request.nitrogen,
            phosphorus=request.phosphorus,
            potassium=request.potassium,
            season=request.season,
            crop_history=request.crop_history
        )
        return {
            "success": True,
            "data": recommendation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# AI Chatbot Endpoint
@app.post("/api/v1/chat")
async def chat_with_ai(request: ChatRequest):
    """Chat with AI farming assistant"""
    try:
        response = await openai_service.chat(
            message=request.message,
            language=request.language,
            context=request.context
        )
        return {
            "success": True,
            "data": response
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
