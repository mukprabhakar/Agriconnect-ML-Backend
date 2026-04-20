import os
import openai
from typing import Optional

class OpenAIService:
    """AI farming assistant using OpenAI GPT"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if self.api_key:
            openai.api_key = self.api_key
        
        # Agricultural knowledge context
        self.system_context = """You are an expert agricultural assistant helping Indian farmers. 
Provide practical, science-based advice on:
- Crop management and best practices
- Disease and pest control
- Irrigation and water management
- Soil health and fertilizers
- Market prices and selling strategies
- Government schemes and subsidies
- Weather-related farming decisions

Respond in simple, clear language that farmers can understand.
Be specific with recommendations (quantities, timings, products).
Always prioritize organic and sustainable practices when possible."""
        
        # Language prompts
        self.language_prompts = {
            "hi": "Respond in Hindi (हिंदी)",
            "pa": "Respond in Punjabi (ਪੰਜਾਬੀ)",
            "mr": "Respond in Marathi (मराठी)",
            "te": "Respond in Telugu (తెలుగు)",
            "ta": "Respond in Tamil (தமிழ்)",
            "en": "Respond in English"
        }
    
    async def chat(
        self,
        message: str,
        language: str = "en",
        context: Optional[str] = None
    ) -> dict:
        """
        Chat with AI farming assistant
        """
        try:
            if not self.api_key:
                # Fallback to mock responses
                return self._mock_response(message, language)
            
            # Build system prompt
            system_prompt = self.system_context
            if language in self.language_prompts:
                system_prompt += f"\n\n{self.language_prompts[language]}"
            
            if context:
                system_prompt += f"\n\nContext: {context}"
            
            # Call OpenAI API
            response = await openai.ChatCompletion.acreate(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            ai_response = response.choices[0].message.content.strip()
            
            # Generate follow-up suggestions
            suggestions = self._generate_suggestions(message)
            
            return {
                "response": ai_response,
                "language": language,
                "suggestions": suggestions,
                "timestamp": str(__import__('datetime').datetime.now())
            }
        except Exception as e:
            # Fallback to mock response on error
            return self._mock_response(message, language)
    
    def _mock_response(self, message: str, language: str) -> dict:
        """Generate mock responses when API is unavailable"""
        message_lower = message.lower()
        
        responses = {
            "en": {
                "disease": "Based on your description, this could be a fungal infection. Apply fungicide like Mancozeb @ 2g/liter. Remove affected leaves and ensure proper spacing between plants for air circulation.",
                "irrigation": "For your crop, I recommend drip irrigation. Water early morning (6-8 AM) or late evening (4-6 PM) to reduce evaporation. Check soil moisture before watering - if soil is moist 2 inches below surface, you can delay irrigation.",
                "fertilizer": "Apply NPK fertilizer in ratio 120:60:40 kg/acre. Split nitrogen application: 50% at sowing, 25% at tillering, 25% at flowering. Add organic compost 5 tons/acre before sowing.",
                "price": "Current market trends show prices are stable. If you can store your produce, wait 2-3 weeks for better prices. Check nearby mandis for price variations.",
                "weather": "Based on the forecast, protect your crops from heavy rainfall. Ensure proper drainage in fields. Delay fertilizer application if rain is expected.",
                "default": "I'd recommend consulting with your local agricultural extension office for specific advice. In general, focus on soil health, proper irrigation timing, and integrated pest management for best results."
            },
            "hi": {
                "default": "आपकी फसल के लिए सिफारिश: उचित सिंचाई समय बनाए रखें, जैविक उवर्रक का उपयोग करें, और नियमित रूप से फसल की निगरानी करें। अधिक जानकारी के लिए स्थानीय कृषि कार्यालय से संपर्क करें।"
            }
        }
        
        # Find best matching response
        lang_responses = responses.get(language, responses["en"])
        
        if "disease" in message_lower or "pest" in message_lower:
            response = lang_responses.get("disease", lang_responses["default"])
        elif "irrigation" in message_lower or "water" in message_lower:
            response = lang_responses.get("irrigation", lang_responses["default"])
        elif "fertilizer" in message_lower or "urea" in message_lower:
            response = lang_responses.get("fertilizer", lang_responses["default"])
        elif "price" in message_lower or "mandi" in message_lower:
            response = lang_responses.get("price", lang_responses["default"])
        elif "weather" in message_lower or "rain" in message_lower:
            response = lang_responses.get("weather", lang_responses["default"])
        else:
            response = lang_responses.get("default", responses["en"]["default"])
        
        return {
            "response": response,
            "language": language,
            "suggestions": self._generate_suggestions(message),
            "timestamp": str(__import__('datetime').datetime.now()),
            "is_mock": True
        }
    
    def _generate_suggestions(self, message: str) -> list:
        """Generate follow-up question suggestions"""
        message_lower = message.lower()
        
        if "disease" in message_lower:
            return [
                "What organic treatments can I use?",
                "How to prevent this in future?",
                "Which pesticides are most effective?"
            ]
        elif "irrigation" in message_lower:
            return [
                "Best time to irrigate?",
                "How to save water?",
                "Drip vs flood irrigation?"
            ]
        elif "price" in message_lower:
            return [
                "Which mandi has best prices?",
                "When should I sell?",
                "How to get MSP?"
            ]
        else:
            return [
                "Tell me about crop rotation",
                "What government schemes are available?",
                "How to improve soil health?"
            ]
