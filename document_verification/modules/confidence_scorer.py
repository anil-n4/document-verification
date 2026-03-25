"""
Confidence Scoring Module
Provides confidence scores and explanations for OCR, ELA, and database validation
"""

import numpy as np
import cv2
import re
from typing import Dict, Tuple, List
import logging

logger = logging.getLogger(__name__)

class ConfidenceScorer:
    """Calculates confidence scores and provides explainable results"""
    
    def __init__(self):
        self.ocr_thresholds = {
            'high_confidence': 0.85,
            'medium_confidence': 0.65,
            'low_confidence': 0.40
        }
        
        self.ela_thresholds = {
            'genuine_max': 10.0,
            'suspicious_max': 25.0,
            'forged_min': 25.0
        }
        
        self.db_thresholds = {
            'exact_match': 1.0,
            'partial_match': 0.7,
            'no_match': 0.0
        }

    def calculate_ocr_confidence(self, raw_text: str, extracted_data: Dict) -> Tuple[float, List[str]]:
        """
        Calculate OCR confidence with explainable factors
        Returns: (confidence_score, explanation_list)
        """
        confidence = 0.0
        explanations = []
        
        # Factor 1: Text extraction quality
        if not raw_text or len(raw_text.strip()) < 10:
            confidence += 0.0
            explanations.append("Very little or no text extracted")
        elif len(raw_text) < 50:
            confidence += 0.3
            explanations.append("Limited text extracted - possible poor image quality")
        else:
            confidence += 0.4
            explanations.append("Adequate text extracted")
        
        # Factor 2: ID Number detection
        if extracted_data.get("ID Number") != "Not found":
            id_pattern = r'^[A-Z0-9]{8,15}$|^\d{4}\s\d{4}\s\d{4}$'
            if re.match(id_pattern, extracted_data["ID Number"].replace(" ", "")):
                confidence += 0.3
                explanations.append("Valid ID number format detected")
            else:
                confidence += 0.1
                explanations.append("ID number found but format is unusual")
        else:
            explanations.append("No ID number detected")
        
        # Factor 3: Name detection
        if extracted_data.get("Name") != "Not found":
            name_words = extracted_data["Name"].split()
            if len(name_words) >= 2 and all(word.isalpha() for word in name_words):
                confidence += 0.3
                explanations.append("Valid name format detected")
            else:
                confidence += 0.1
                explanations.append("Name found but format is questionable")
        else:
            explanations.append("No name detected")
        
        return min(confidence, 1.0), explanations

    def calculate_ela_confidence(self, ela_heatmap: np.ndarray) -> Tuple[float, List[str]]:
        """
        Calculate ELA confidence with explainable factors
        Returns: (confidence_score, explanation_list)
        """
        explanations = []
        
        # Calculate statistical features
        std_val = np.std(ela_heatmap)
        mean_val = np.mean(ela_heatmap)
        max_val = np.max(ela_heatmap)
        
        # Determine confidence based on standard deviation
        if std_val <= self.ela_thresholds['genuine_max']:
            confidence = 0.9
            explanations.append(f"Low compression inconsistency detected (std: {std_val:.1f})")
        elif std_val <= self.ela_thresholds['suspicious_max']:
            confidence = 0.6
            explanations.append(f"Moderate compression inconsistency detected (std: {std_val:.1f})")
        else:
            confidence = 0.3
            explanations.append(f"High compression inconsistency detected (std: {std_val:.1f})")
        
        # Additional factor: Maximum pixel difference
        if max_val > 200:
            confidence -= 0.2
            explanations.append("Extreme pixel differences suggest manipulation")
        elif max_val > 100:
            confidence -= 0.1
            explanations.append("High pixel differences detected")
        
        # Additional factor: Mean intensity
        if mean_val > 50:
            confidence -= 0.1
            explanations.append("Elevated average error level across image")
        
        return max(0.0, min(confidence, 1.0)), explanations

    def calculate_database_confidence(self, extracted_id: str, extracted_name: str, 
                                   db_status: str) -> Tuple[float, List[str]]:
        """
        Calculate database validation confidence with explanations
        Returns: (confidence_score, explanation_list)
        """
        explanations = []
        
        if db_status == "Database Verified":
            confidence = 1.0
            explanations.append("ID and name match database records exactly")
        elif db_status == "ID Found, Name Mismatch":
            confidence = 0.4
            explanations.append("ID found in database but name does not match")
        elif db_status == "ID Not Found in Database":
            confidence = 0.1
            explanations.append("ID not found in database")
        elif db_status == "Database not found":
            confidence = 0.0
            explanations.append("Database unavailable - cannot verify")
        else:
            confidence = 0.2
            explanations.append(f"Database validation error: {db_status}")
        
        # Additional factor: Data quality
        if extracted_id == "Not found" or extracted_name == "Not found":
            confidence *= 0.5
            explanations.append("Incomplete extraction limits database verification")
        
        return confidence, explanations

    def get_overall_confidence_level(self, confidence: float) -> str:
        """Convert confidence score to human-readable level"""
        if confidence >= 0.8:
            return "High"
        elif confidence >= 0.6:
            return "Medium"
        elif confidence >= 0.4:
            return "Low"
        else:
            return "Very Low"

    def should_be_inconclusive(self, ocr_conf: float, ela_conf: float, db_conf: float) -> Tuple[bool, List[str]]:
        """
        Determine if verification should be marked as inconclusive
        Returns: (is_inconclusive, reason_list)
        """
        reasons = []
        
        # Check OCR confidence
        if ocr_conf < self.ocr_thresholds['low_confidence']:
            reasons.append("OCR confidence too low for reliable verification")
        
        # Check for conflicting signals
        if db_conf > 0.8 and ela_conf < 0.4:
            reasons.append("Database verified but image analysis shows inconsistencies")
        elif db_conf < 0.3 and ela_conf > 0.8:
            reasons.append("Image appears authentic but database verification failed")
        
        # Check overall confidence
        overall_conf = (ocr_conf + ela_conf + db_conf) / 3
        if overall_conf < 0.4:
            reasons.append("Overall confidence too low for definitive decision")
        
        return len(reasons) > 0, reasons
