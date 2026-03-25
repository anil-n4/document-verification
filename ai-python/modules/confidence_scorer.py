"""
Confidence Scoring Module — calibrated for real-world Indian documents
(Aadhaar, PAN, Passport, DL) photographed or scanned on a mobile phone.

Key changes vs v1:
- ELA thresholds raised significantly: camera/scan JPEG rounding produces
  naturally high std-dev values (40-80) even on genuine documents.
- DB weight reduced; OCR + ELA given more influence.
- OCR scoring improved: bilingual (hi+en) cards still score well even if
  name/ID is partially missed.
- `should_be_inconclusive` only fires on truly contradictory signals.
"""

import numpy as np
import cv2
import re
from typing import Dict, Tuple, List
import logging

logger = logging.getLogger(__name__)


class ConfidenceScorer:
    """Calibrated confidence scorer for Indian government documents."""

    def __init__(self):
        self.ocr_thresholds = {
            'high_confidence':   0.80,
            'medium_confidence': 0.55,
            'low_confidence':    0.30,
        }

        # Real-world photographed / scanned JPEG documents have much higher
        # ELA std values than pristine digital files.
        # Genuine phone-photo: std ≈ 30-70
        # Suspicious (re-saved jpeg): std ≈ 70-100
        # Heavily manipulated: std > 100  AND  localized hot-spots
        self.ela_thresholds = {
            'genuine_max':    65.0,
            'suspicious_max': 100.0,
        }

        self.db_thresholds = {
            'exact_match':   1.0,
            'partial_match': 0.7,
            'no_match':      0.0,
        }

    # ------------------------------------------------------------------ #
    # OCR                                                                 #
    # ------------------------------------------------------------------ #
    def calculate_ocr_confidence(
        self, raw_text: str, extracted_data: Dict
    ) -> Tuple[float, List[str]]:
        confidence = 0.0
        explanations = []

        # Factor 1: text volume
        text_len = len(raw_text.strip())
        if text_len < 10:
            explanations.append("Very little text extracted — image may be blurry or too small")
        elif text_len < 60:
            confidence += 0.25
            explanations.append("Limited text extracted")
        elif text_len < 150:
            confidence += 0.35
            explanations.append("Moderate amount of text extracted")
        else:
            confidence += 0.40
            explanations.append("Good text volume extracted")

        # Factor 2: ID number
        id_num = extracted_data.get("ID Number", "Not found")
        if id_num != "Not found":
            # Check Aadhaar-style XXXX XXXX XXXX
            if re.match(r'^[\dX]{4} [\dX]{4} \d{4}$', id_num, re.IGNORECASE):
                confidence += 0.35
                explanations.append("Aadhaar-format ID number extracted successfully")
            elif re.match(r'^[A-Z]{5}\d{4}[A-Z]$', id_num):  # PAN
                confidence += 0.35
                explanations.append("PAN-format ID number extracted successfully")
            else:
                confidence += 0.20
                explanations.append("ID number detected (non-standard format)")
        else:
            confidence += 0.0
            explanations.append("ID number not detected — OCR may have missed it")

        # Factor 3: Name
        name = extracted_data.get("Name", "Not found")
        if name != "Not found":
            words = name.split()
            if len(words) >= 2 and all(w.replace(".", "").isalpha() for w in words):
                confidence += 0.25
                explanations.append(f"Name extracted: {name}")
            else:
                confidence += 0.10
                explanations.append("Partial name extracted")
        else:
            explanations.append("Name not detected — may be in Hindi/vernacular script")
            # Don't penalise — Aadhaar shows name in Devanagari on front
            confidence += 0.05

        return min(confidence, 1.0), explanations

    # ------------------------------------------------------------------ #
    # ELA                                                                 #
    # ------------------------------------------------------------------ #
    def calculate_ela_confidence(
        self, ela_heatmap: np.ndarray
    ) -> Tuple[float, List[str]]:
        explanations = []

        std_val  = float(np.std(ela_heatmap))
        mean_val = float(np.mean(ela_heatmap))
        max_val  = float(np.max(ela_heatmap))

        # Base confidence from std deviation
        if std_val <= self.ela_thresholds['genuine_max']:
            confidence = 0.85
            explanations.append(
                f"ELA std {std_val:.1f} — within normal range for scanned/photographed documents"
            )
        elif std_val <= self.ela_thresholds['suspicious_max']:
            confidence = 0.55
            explanations.append(
                f"ELA std {std_val:.1f} — slightly elevated; could be multi-generation JPEG save"
            )
        else:
            confidence = 0.30
            explanations.append(
                f"ELA std {std_val:.1f} — high; possible JPEG re-compression from editing"
            )

        # Check for *localised* hot-spots (strong sign of paste-in manipulation)
        # Convert to grayscale for hotspot detection
        if len(ela_heatmap.shape) == 3:
            gray_ela = cv2.cvtColor(ela_heatmap, cv2.COLOR_BGR2GRAY)
        else:
            gray_ela = ela_heatmap

        h, w = gray_ela.shape
        total_pixels = h * w
        # Pixels above 200 (very high ELA value)
        hot_pixels = int(np.sum(gray_ela > 200))
        hot_ratio  = hot_pixels / total_pixels

        if hot_ratio > 0.15:
            confidence -= 0.25
            explanations.append(
                f"Localised high-error regions detected ({hot_ratio*100:.1f}% of image) — "
                "suggests possible content pasting"
            )
        elif hot_ratio > 0.05:
            confidence -= 0.10
            explanations.append(
                f"Some elevated error regions ({hot_ratio*100:.1f}%) — monitor but not conclusive"
            )
        else:
            explanations.append("No suspicious localised forgery patterns found")

        return max(0.0, min(confidence, 1.0)), explanations

    # ------------------------------------------------------------------ #
    # Database                                                            #
    # ------------------------------------------------------------------ #
    def calculate_database_confidence(
        self, extracted_id: str, extracted_name: str, db_status: str
    ) -> Tuple[float, List[str]]:
        explanations = []

        if db_status == "Database Verified":
            confidence = 1.0
            explanations.append("ID and name verified against database records")
        elif db_status == "ID Found, Name Mismatch":
            confidence = 0.45
            explanations.append("ID found in DB but name does not match exactly")
        elif db_status == "ID Not Found in Database":
            # Not a fatal signal — DB is a sample CSV, not UIDAI's real registry
            confidence = 0.45
            explanations.append(
                "ID not in local sample database — this is expected for most real Aadhaar cards"
            )
        elif db_status == "Database not found":
            confidence = 0.40
            explanations.append("Local database unavailable — skipping DB check")
        else:
            confidence = 0.40
            explanations.append(f"DB check status: {db_status}")

        # Penalise only if extraction itself clearly failed
        if extracted_id == "Not found" and extracted_name == "Not found":
            confidence *= 0.70
            explanations.append("Neither ID nor name extracted — OCR quality issue")

        return confidence, explanations

    # ------------------------------------------------------------------ #
    # helpers                                                             #
    # ------------------------------------------------------------------ #
    def get_overall_confidence_level(self, confidence: float) -> str:
        if confidence >= 0.80:
            return "High"
        elif confidence >= 0.60:
            return "Medium"
        elif confidence >= 0.40:
            return "Low"
        return "Very Low"

    def should_be_inconclusive(
        self, ocr_conf: float, ela_conf: float, db_conf: float
    ) -> Tuple[bool, List[str]]:
        """
        Only mark Inconclusive on genuinely contradictory or empty signals.
        Normal real-world variance should NOT trigger this.
        """
        reasons = []

        # Truly empty OCR
        if ocr_conf < 0.15:
            reasons.append("OCR returned almost no readable text — image quality too poor")

        # Strong conflict: DB confirms, but image is heavily manipulated
        if db_conf > 0.90 and ela_conf < 0.20:
            reasons.append(
                "Database confirmed but image forensics suggest extreme manipulation"
            )

        return len(reasons) > 0, reasons
