"""
AI Document Verification - Python FastAPI Service
Handles OCR, ELA, and Decision Engine processing
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import uvicorn
import os
import io
import base64
import numpy as np
from PIL import Image
import cv2
import json

# Import modules
from modules.ocr_extraction import extract_text
from modules.forgery_detection import generate_ela
from modules.preprocessing import preprocess_image
from modules.decision_engine import DecisionEngine
from modules.validation import validate_id

# Global variables for lazy initialization
_ocr_reader = None
_decision_engine = None

def get_ocr_reader():
    global _ocr_reader
    if _ocr_reader is None:
        import easyocr
        _ocr_reader = easyocr.Reader(['en', 'hi'], gpu=False, verbose=False)
    return _ocr_reader

def get_decision_engine():
    global _decision_engine
    if _decision_engine is None:
        _decision_engine = DecisionEngine()
    return _decision_engine

app = FastAPI(
    title="AI Document Verification API",
    description="Python service for OCR, ELA, and document verification",
    version="1.0.0"
)

# Enable CORS for Node.js backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (adjust for production)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
os.makedirs("uploads", exist_ok=True)
os.makedirs("database", exist_ok=True)
os.makedirs("models", exist_ok=True)

# Ensure database exists
db_path = "database/database.csv"
if not os.path.exists(db_path):
    with open(db_path, "w") as f:
        f.write("ID,Name\n123456789,John Doe\n")


class AnalysisResponse(BaseModel):
    ocr_text: str
    ocr_confidence: float
    ela_score: float
    confidence_score: float
    decision: str
    extracted_data: Dict
    module_scores: Dict[str, float]
    explanations: List[str]
    risk_percentage: int
    requires_manual_review: bool
    heatmap_base64: Optional[str] = None
    processing_time_ms: float
    status_color: str
    status_icon: str
    dob: Optional[str] = None
    gender: Optional[str] = None


@app.get("/")
def root():
    return {"message": "AI Document Verification API", "status": "running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/process", response_model=AnalysisResponse)
async def process_document(file: UploadFile = File(...)):
    """
    Process uploaded document image and return analysis results
    """
    import time
    start_time = time.time()
    
    try:
        # Validate file type
        allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid file type. Allowed: {allowed_types}"
            )
        
        # Read image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert('RGB')
        
        # Convert to numpy array for processing
        img_array = np.array(image)
        if len(img_array.shape) == 3 and img_array.shape[2] == 3:
            img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        else:
            img_bgr = cv2.cvtColor(img_array, cv2.COLOR_GRAY2BGR)
        
        # Step 1: Preprocessing
        preprocessed, original_array = preprocess_image(image)
        
        # Step 2: ELA (Forgery Detection)
        ela_heatmap = generate_ela(img_bgr)
        
        # Encode heatmap to base64 for frontend display
        _, buffer = cv2.imencode('.png', ela_heatmap)
        heatmap_base64 = base64.b64encode(buffer).decode('utf-8')
        
        # Step 3: OCR Extraction (with lazy initialization)
        reader = get_ocr_reader()
        raw_text, extracted_data = extract_text(preprocessed, reader)
        
        # Step 4: Database Validation
        db_status = validate_id(extracted_data["ID Number"], extracted_data["Name"])
        
        # Step 5: Decision Engine Analysis (with lazy initialization)
        decision_engine = get_decision_engine()
        ocr_data = {
            'raw_text': raw_text,
            'extracted_data': extracted_data
        }
        
        result = decision_engine.make_decision(ocr_data, ela_heatmap, db_status)
        
        # Calculate ELA score (standard deviation of heatmap)
        ela_score = float(np.std(ela_heatmap))
        
        processing_time = (time.time() - start_time) * 1000
        
        return AnalysisResponse(
            ocr_text=raw_text,
            ocr_confidence=result.module_scores['ocr'],
            ela_score=ela_score,
            confidence_score=result.confidence,
            decision=result.status,
            extracted_data=extracted_data,
            module_scores=result.module_scores,
            explanations=result.explanations,
            risk_percentage=result.risk_percentage,
            requires_manual_review=result.requires_manual_review,
            heatmap_base64=heatmap_base64,
            processing_time_ms=processing_time,
            status_color=decision_engine.get_status_color(result.status),
            status_icon=decision_engine.get_status_icon(result.status),
            dob=extracted_data.get('DOB'),
            gender=extracted_data.get('Gender'),
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
