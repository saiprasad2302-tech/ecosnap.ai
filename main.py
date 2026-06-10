from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
import json
import os

app = FastAPI(title="EcoSnap AI API")

# Configure CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

class EcoAnalysisResponse(BaseModel):
    object_detected: str
    carbon_footprint_kg: float
    water_footprint_liters: float
    energy_consumption: str
    eco_score: int
    explanation: str
    sustainable_alternative: str
    estimated_savings: str

@app.post("/api/scan", response_model=EcoAnalysisResponse)
async def scan_object(file: UploadFile = File(...)):
    try:
        # Read image bytes
        image_bytes = await file.read()
        
        # Initialize Gemini Vision model
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = (
            "Analyze this image, identify the object, and return its environmental impact stats "
            "as a valid raw JSON object. Match fields: object_detected, carbon_footprint_kg, "
            "water_footprint_liters, energy_consumption, eco_score, explanation, "
            "sustainable_alternative, estimated_savings. No markdown wrap."
        )
        
        # Call Gemini Vision API
        response = model.generate_content([
            prompt,
            {"mime_type": file.content_type, "data": image_bytes}
        ])
        
        # Clean & parse JSON response
        cleaned_text = response.text.strip().replace("```json", "").replace("```", "")
        data = json.loads(cleaned_text)
        
        # TODO: Insert record into PostgreSQL and update user's gamification points here!
        
        return data

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI analysis failed: {str(e)}")