from fastapi import UploadFile
import numpy as np
from PIL import Image
import io
import os

class DiseaseDetector:
    """Crop disease detection using TensorFlow Lite or mock AI"""
    
    def __init__(self):
        # In production, load TFLite model
        # self.interpreter = tf.lite.Interpreter(model_path="models/disease_model.tflite")
        self.disease_database = {
            "wheat_leaf_rust": {
                "name": "Wheat Leaf Rust",
                "treatment": "Apply fungicide (Propiconazole 25% EC @ 1ml/liter)",
                "prevention": "Use resistant varieties, avoid overhead irrigation",
                "pesticides": ["Propiconazole", "Tebuconazole", "Mancozeb"],
                "severity_levels": ["Low", "Medium", "High"]
            },
            "rice_blast": {
                "name": "Rice Blast",
                "treatment": "Apply Tricyclazole 75% WP @ 0.6g/liter",
                "prevention": "Balanced fertilization, proper water management",
                "pesticides": ["Tricyclazole", "Isoprothiolane", "Kasugamycin"],
                "severity_levels": ["Low", "Medium", "High", "Critical"]
            },
            "tomato_blight": {
                "name": "Tomato Late Blight",
                "treatment": "Apply Metalaxyl + Mancozeb @ 2g/liter",
                "prevention": "Crop rotation, avoid overhead watering",
                "pesticides": ["Metalaxyl", "Chlorothalonil", "Copper oxychloride"],
                "severity_levels": ["Low", "Medium", "High"]
            },
            "cotton_bollworm": {
                "name": "Cotton Bollworm",
                "treatment": "Apply Spinosad 45% SC @ 0.3ml/liter",
                "prevention": "Use pheromone traps, Bt cotton varieties",
                "pesticides": ["Spinosad", "Emamectin benzoate", "Chlorantraniliprole"],
                "severity_levels": ["Low", "Medium", "High", "Critical"]
            },
            "healthy": {
                "name": "Healthy Plant",
                "treatment": "No treatment needed",
                "prevention": "Continue good agricultural practices",
                "pesticides": [],
                "severity_levels": ["None"]
            }
        }
    
    async def predict(self, image: UploadFile) -> dict:
        """
        Predict disease from image
        In production: Use TFLite model for inference
        For now: Mock AI prediction with realistic data
        """
        try:
            # Read and process image
            contents = await image.read()
            image_pil = Image.open(io.BytesIO(contents))
            image_array = np.array(image_pil)
            
            # TODO: Implement TFLite inference
            # Preprocess image for model
            # img_resized = image_pil.resize((224, 224))
            # img_array = np.array(img_resized) / 255.0
            # input_data = np.expand_dims(img_array, axis=0).astype(np.float32)
            
            # Run inference
            # self.interpreter.set_tensor(input_details[0]['index'], input_data)
            # self.interpreter.invoke()
            # predictions = self.interpreter.get_tensor(output_details[0]['index'])
            
            # Mock prediction (replace with actual model)
            import random
            diseases = list(self.disease_database.keys())
            predicted_disease = random.choice(diseases)
            confidence = random.uniform(0.75, 0.98)
            
            disease_info = self.disease_database[predicted_disease]
            severity = random.choice(disease_info["severity_levels"])
            
            return {
                "disease": disease_info["name"],
                "disease_key": predicted_disease,
                "confidence": round(confidence, 2),
                "severity": severity,
                "treatment": disease_info["treatment"],
                "prevention": disease_info["prevention"],
                "pesticides": disease_info["pesticides"],
                "image_analyzed": True,
                "recommendations": self._generate_recommendations(predicted_disease, severity)
            }
        except Exception as e:
            raise Exception(f"Disease detection failed: {str(e)}")
    
    def _generate_recommendations(self, disease: str, severity: str) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        if disease == "healthy":
            recommendations.append("Your plant looks healthy!")
            recommendations.append("Continue regular monitoring")
            recommendations.append("Maintain proper irrigation and fertilization")
        else:
            recommendations.append(f"Apply recommended treatment immediately")
            recommendations.append("Remove affected plant parts")
            recommendations.append("Monitor nearby plants for symptoms")
            recommendations.append("Consult local agricultural expert if problem persists")
            
            if severity in ["High", "Critical"]:
                recommendations.append("URGENT: Severe infection detected - take immediate action")
        
        return recommendations
