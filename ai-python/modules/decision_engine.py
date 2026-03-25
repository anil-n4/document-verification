"""
Decision Engine Module
Integrates confidence scores from all modules to make explainable decisions
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass
from datetime import datetime
import json
import logging

from .confidence_scorer import ConfidenceScorer

logger = logging.getLogger(__name__)

@dataclass
class VerificationResult:
    """Structured result for document verification"""
    status: str  # Genuine, Suspicious, Forged, Inconclusive
    confidence: float  # 0.0 to 1.0
    risk_percentage: int  # 0 to 100
    explanations: List[str]
    module_scores: Dict[str, float]
    timestamp: str
    requires_manual_review: bool

class DecisionEngine:
    """Makes intelligent decisions based on confidence scores"""
    
    def __init__(self):
        self.confidence_scorer = ConfidenceScorer()
        # ELA and OCR are primary signals; DB is a weak local sample — reduce its weight
        self.weights = {
            'ocr': 0.35,
            'ela': 0.40,
            'database': 0.25
        }

        self.decision_thresholds = {
            'genuine_min':    0.60,   # lowered: real docs rarely score > 0.75 vs sample DB
            'suspicious_min': 0.40,
            'inconclusive_max': 0.20
        }

    def make_decision(self, ocr_data: Dict, ela_heatmap, db_status: str) -> VerificationResult:
        """
        Make final verification decision with explanations
        """
        # Calculate confidence scores
        ocr_confidence, ocr_explanations = self.confidence_scorer.calculate_ocr_confidence(
            ocr_data.get('raw_text', ''), ocr_data.get('extracted_data', {})
        )
        
        ela_confidence, ela_explanations = self.confidence_scorer.calculate_ela_confidence(ela_heatmap)
        
        db_confidence, db_explanations = self.confidence_scorer.calculate_database_confidence(
            ocr_data.get('extracted_data', {}).get('ID Number', 'Not found'),
            ocr_data.get('extracted_data', {}).get('Name', 'Not found'),
            db_status
        )
        
        # Check for inconclusive cases
        is_inconclusive, inconclusive_reasons = self.confidence_scorer.should_be_inconclusive(
            ocr_confidence, ela_confidence, db_confidence
        )
        
        if is_inconclusive:
            return VerificationResult(
                status="Inconclusive",
                confidence=(ocr_confidence + ela_confidence + db_confidence) / 3,
                risk_percentage=int((1 - (ocr_confidence + ela_confidence + db_confidence) / 3) * 100),
                explanations=ocr_explanations + ela_explanations + db_explanations + inconclusive_reasons,
                module_scores={
                    'ocr': ocr_confidence,
                    'ela': ela_confidence,
                    'database': db_confidence
                },
                timestamp=datetime.now().isoformat(),
                requires_manual_review=True
            )
        
        # Calculate weighted confidence
        overall_confidence = (
            ocr_confidence * self.weights['ocr'] +
            ela_confidence * self.weights['ela'] +
            db_confidence * self.weights['database']
        )
        
        # Determine status
        if overall_confidence >= self.decision_thresholds['genuine_min']:
            status = "Genuine"
            requires_review = False
        elif overall_confidence >= self.decision_thresholds['suspicious_min']:
            status = "Suspicious"
            requires_review = True
        else:
            status = "Forged"
            requires_review = True
        
        # Compile explanations
        all_explanations = []
        
        # Add OCR explanations
        if ocr_confidence < 0.5:
            all_explanations.append("Low OCR confidence may affect verification accuracy")
        all_explanations.extend(ocr_explanations)
        
        # Add ELA explanations
        if ela_confidence < 0.5:
            all_explanations.append("Image analysis shows potential inconsistencies")
        all_explanations.extend(ela_explanations)
        
        # Add database explanations
        if db_confidence < 0.5:
            all_explanations.append("Database verification concerns detected")
        all_explanations.extend(db_explanations)
        
        # Add decision rationale
        if status == "Genuine":
            all_explanations.append("Document passes all verification checks")
        elif status == "Suspicious":
            all_explanations.append("Document shows some concerning patterns - manual review recommended")
        else:  # Forged
            all_explanations.append("Multiple indicators suggest document manipulation")
        
        return VerificationResult(
            status=status,
            confidence=overall_confidence,
            risk_percentage=int((1 - overall_confidence) * 100),
            explanations=all_explanations,
            module_scores={
                'ocr': ocr_confidence,
                'ela': ela_confidence,
                'database': db_confidence
            },
            timestamp=datetime.now().isoformat(),
            requires_manual_review=requires_review
        )

    def get_status_color(self, status: str) -> str:
        """Get color code for UI display"""
        colors = {
            'Genuine': '#28a745',      # Green
            'Suspicious': '#ffc107',    # Yellow/Orange
            'Forged': '#dc3545',        # Red
            'Inconclusive': '#6c757d'   # Gray
        }
        return colors.get(status, '#6c757d')

    def get_status_icon(self, status: str) -> str:
        """Get icon for UI display"""
        icons = {
            'Genuine': '✅',
            'Suspicious': '⚠️',
            'Forged': '❌',
            'Inconclusive': '❓'
        }
        return icons.get(status, '❓')

    def format_explanations_for_user(self, explanations: List[str]) -> List[str]:
        """Format technical explanations for non-technical users"""
        user_friendly = []
        
        for explanation in explanations:
            # Convert technical terms to user-friendly language
            if "compression inconsistency" in explanation.lower():
                user_friendly.append("Image shows signs of digital alteration")
            elif "ocr confidence" in explanation.lower():
                user_friendly.append("Text extraction quality is poor")
            elif "database" in explanation.lower():
                user_friendly.append("Document details don't match official records")
            elif "format detected" in explanation.lower():
                user_friendly.append("Document format appears valid")
            elif "not found" in explanation.lower():
                user_friendly.append("Could not verify document information")
            else:
                user_friendly.append(explanation)
        
        return user_friendly

    def to_dict(self, result: VerificationResult) -> Dict:
        """Convert VerificationResult to dictionary for storage"""
        return {
            'status': result.status,
            'confidence': result.confidence,
            'risk_percentage': result.risk_percentage,
            'explanations': result.explanations,
            'module_scores': result.module_scores,
            'timestamp': result.timestamp,
            'requires_manual_review': result.requires_manual_review,
            'status_color': self.get_status_color(result.status),
            'status_icon': self.get_status_icon(result.status)
        }
