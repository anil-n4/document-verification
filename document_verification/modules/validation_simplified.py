"""
Simplified Validation Module
Removes unreliable CNN and focuses on explainable statistical analysis
"""

import os
import pandas as pd
import numpy as np
import cv2
from typing import Tuple, Dict, List
import logging

logger = logging.getLogger(__name__)

class SimplifiedValidator:
    """Simplified validation using explainable statistical methods"""
    
    def __init__(self):
        self.ela_thresholds = {
            'genuine_max': 10.0,
            'suspicious_max': 25.0,
            'forged_min': 25.0
        }
        
        self.texture_thresholds = {
            'smooth_max': 30.0,
            'rough_min': 80.0
        }

    def validate_id(self, extracted_id: str, extracted_name: str, 
                   db_path: str = "database/database.csv") -> str:
        """
        Validates the extracted ID and Name against the local CSV database.
        Returns human-readable status message.
        """
        status = "Validation Failed"
        
        if not os.path.exists(db_path):
            return "Database not found"
            
        try:
            df = pd.read_csv(db_path)
            # Convert all to strings for comparison and handle NaNs
            df['ID'] = df['ID'].fillna('').astype(str).str.strip()
            df['Name'] = df['Name'].fillna('').astype(str).str.strip()
            
            # Check if ID exists (Ignore spaces for both CSV and Extracted)
            df['ID_clean'] = df['ID'].astype(str).str.replace(' ', '')
            extracted_id_clean_no_space = str(extracted_id).replace(' ', '')
            extracted_name_clean = str(extracted_name).strip()
            
            match = df[df['ID_clean'] == extracted_id_clean_no_space]
            
            if not match.empty:
                db_name = match.iloc[0]['Name']
                # Simple soft match for name
                if (db_name.lower() in extracted_name_clean.lower() or 
                    extracted_name_clean.lower() in db_name.lower() or 
                    extracted_name_clean == "Not found"):
                    status = "Database Verified"
                else:
                    status = "ID Found, Name Mismatch"
            else:
                status = "ID Not Found in Database"
                
        except Exception as e:
            status = f"Error reading DB: {e}"
            
        return status

    def analyze_forgery_explainable(self, ela_heatmap: np.ndarray) -> Tuple[str, int, List[str]]:
        """
        Analyze forgery using explainable statistical methods only
        Returns: (category, risk_score, explanations)
        """
        explanations = []
        
        # Calculate statistical features
        std_val = np.std(ela_heatmap)
        mean_val = np.mean(ela_heatmap)
        max_val = np.max(ela_heatmap)
        
        # Analyze texture patterns
        gray_ela = cv2.cvtColor(ela_heatmap, cv2.COLOR_BGR2GRAY) if len(ela_heatmap.shape) == 3 else ela_heatmap
        
        # Calculate local variance (texture roughness)
        kernel = np.ones((5,5), np.float32) / 25
        local_mean = cv2.filter2D(gray_ela.astype(np.float32), -1, kernel)
        local_variance = cv2.filter2D((gray_ela.astype(np.float32) - local_mean)**2, -1, kernel)
        avg_local_variance = np.mean(local_variance)
        
        # Edge density analysis
        edges = cv2.Canny(gray_ela, 50, 150)
        edge_density = np.sum(edges > 0) / (gray_ela.shape[0] * gray_ela.shape[1])
        
        # Decision logic with explanations
        risk_score = 0
        
        # Standard deviation analysis (primary indicator)
        if std_val > self.ela_thresholds['forged_min']:
            risk_score += 40
            explanations.append(f"High compression inconsistency detected (std: {std_val:.1f})")
        elif std_val > self.ela_thresholds['suspicious_max']:
            risk_score += 20
            explanations.append(f"Moderate compression inconsistency detected (std: {std_val:.1f})")
        else:
            explanations.append(f"Low compression inconsistency (std: {std_val:.1f})")
        
        # Maximum pixel difference analysis
        if max_val > 200:
            risk_score += 25
            explanations.append("Extreme pixel differences suggest manipulation")
        elif max_val > 100:
            risk_score += 10
            explanations.append("High pixel differences detected")
        
        # Texture analysis
        if avg_local_variance > self.texture_thresholds['rough_min']:
            risk_score += 20
            explanations.append("Uneven texture patterns indicate possible tampering")
        elif avg_local_variance < self.texture_thresholds['smooth_max']:
            risk_score += 5
            explanations.append("Unusually smooth texture detected")
        
        # Edge density analysis
        if edge_density > 0.15:
            risk_score += 15
            explanations.append("High edge density suggests digital alteration")
        elif edge_density < 0.02:
            risk_score += 10
            explanations.append("Low edge density may indicate image quality issues")
        
        # Cap risk score at 99
        risk_score = min(99, risk_score)
        
        # Determine category
        if risk_score >= 70:
            category = "Forged"
        elif risk_score >= 35:
            category = "Suspicious"
        else:
            category = "Genuine"
        
        return category, risk_score, explanations

    def get_quality_metrics(self, ela_heatmap: np.ndarray) -> Dict[str, float]:
        """
        Get detailed quality metrics for analysis
        """
        gray_ela = cv2.cvtColor(ela_heatmap, cv2.COLOR_BGR2GRAY) if len(ela_heatmap.shape) == 3 else ela_heatmap
        
        metrics = {
            'standard_deviation': float(np.std(gray_ela)),
            'mean_intensity': float(np.mean(gray_ela)),
            'max_intensity': float(np.max(gray_ela)),
            'min_intensity': float(np.min(gray_ela)),
            'median_intensity': float(np.median(gray_ela)),
            'percentile_95': float(np.percentile(gray_ela, 95)),
            'percentile_5': float(np.percentile(gray_ela, 5))
        }
        
        # Texture metrics
        kernel = np.ones((5,5), np.float32) / 25
        local_mean = cv2.filter2D(gray_ela.astype(np.float32), -1, kernel)
        local_variance = cv2.filter2D((gray_ela.astype(np.float32) - local_mean)**2, -1, kernel)
        
        metrics.update({
            'avg_local_variance': float(np.mean(local_variance)),
            'max_local_variance': float(np.max(local_variance)),
            'texture_uniformity': float(1 - (np.std(local_variance) / np.mean(local_variance))) if np.mean(local_variance) > 0 else 0
        })
        
        # Edge metrics
        edges = cv2.Canny(gray_ela, 50, 150)
        metrics['edge_density'] = float(np.sum(edges > 0) / (gray_ela.shape[0] * gray_ela.shape[1]))
        
        return metrics

    def generate_explainable_report(self, ela_heatmap: np.ndarray) -> Dict:
        """
        Generate comprehensive explainable analysis report
        """
        category, risk_score, explanations = self.analyze_forgery_explainable(ela_heatmap)
        metrics = self.get_quality_metrics(ela_heatmap)
        
        return {
            'category': category,
            'risk_score': risk_score,
            'explanations': explanations,
            'metrics': metrics,
            'analysis_type': 'explainable_statistical',
            'confidence': max(0.1, 1.0 - (risk_score / 100))  # Inverse relationship with risk
        }
