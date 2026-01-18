import asyncio
import os
import requests
from google.generativeai import GenerativeAI

class VisionService:
    def __init__(self):
        self.overshoot_key = os.getenv("OVERSHOOT_API_KEY")
        self.google_key = os.getenv("GOOGLE_API_KEY")
        
        # Initialize Gemini as fallback
        if self.google_key:
            self.genai = GenerativeAI(api_key=self.google_key)
            self.model = self.genai.get_generative_model('gemini-2.0-flash')

    async def analyze_frame(self, frame_data):
        """
        Analyzes a video frame using Overshoot API (if available) or Gemini as fallback.
        frame_data: base64 encoded image
        """
        # Try Overshoot first if API key is available
        if self.overshoot_key and self.overshoot_key != "ovs_e1043b02b22ab9df7a1a85ed117c72f0":
            try:
                response = await self._call_overshoot(frame_data)
                return response
            except Exception as e:
                print(f"Overshoot API failed: {e}, falling back to Gemini")
        
        # Fallback to Gemini Vision
        return await self._call_gemini(frame_data)

    async def _call_overshoot(self, frame_data):
        """Call Overshoot API for vision analysis"""
        url = "https://api.overshoot.ai/v1/analyze"
        headers = {
            "Authorization": f"Bearer {self.overshoot_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "image": frame_data,
            "features": ["objects", "faces", "scene_description"]
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=5)
        response.raise_for_status()
        return response.json()

    async def _call_gemini(self, frame_data):
        """Fallback to Gemini Vision API"""
        if not self.google_key:
            return {
                "description": "Vision API not configured",
                "objects": [],
                "faces_detected": False
            }
        
        # Remove base64 prefix if present
        if ',' in frame_data:
            frame_data = frame_data.split(',')[1]
        
        image_part = {
            "inline_data": {
                "mime_type": "image/jpeg",
                "data": frame_data
            }
        }
        
        prompt = "Analyze this image for a blind user. List: 1) Objects visible 2) People and their expressions 3) Potential hazards. Be concise."
        
        result = await asyncio.to_thread(
            self.model.generate_content,
            [prompt, image_part]
        )
        
        text = result.text
        
        return {
            "description": text,
            "objects": self._extract_objects(text),
            "faces_detected": "person" in text.lower() or "face" in text.lower()
        }
    
    def _extract_objects(self, text):
        """Simple object extraction from description"""
        common_objects = ["person", "chair", "table", "door", "window", "phone", "laptop", "car"]
        found = [obj for obj in common_objects if obj in text.lower()]
        return found[:5]  # Return top 5

vision_service = VisionService()
