"""
Error Handling Module
Provides comprehensive error handling and user feedback
"""

import cv2
import numpy as np
from PIL import Image
from typing import Tuple, Dict, List
import logging

logger = logging.getLogger(__name__)

class ErrorHandler:
    """Handles various error scenarios and provides user-friendly feedback"""
    
    def __init__(self):
        self.min_image_size = (100, 100)
        self.max_image_size = (5000, 5000)
        self.min_text_length = 10
        
    def validate_image(self, image: Image.Image) -> Tuple[bool, List[str]]:
        """
        Validate uploaded image for common issues
        Returns: (is_valid, error_messages)
        """
        errors = []
        
        # Check image size
        if image.size[0] < self.min_image_size[0] or image.size[1] < self.min_image_size[1]:
            errors.append("Image too small - minimum 100x100 pixels required")
        
        if image.size[0] > self.max_image_size[0] or image.size[1] > self.max_image_size[1]:
            errors.append("Image too large - maximum 5000x5000 pixels allowed")
        
        # Check image mode
        if image.mode not in ['RGB', 'L', 'RGBA']:
            errors.append("Unsupported image format - please use JPG, PNG, or grayscale images")
        
        # Check for blank/corrupted images
        try:
            img_array = np.array(image)
            if np.all(img_array == img_array.flat[0]):  # All pixels have same value
                errors.append("Image appears to be blank or corrupted")
        except Exception as e:
            errors.append(f"Cannot process image: {str(e)}")
        
        return len(errors) == 0, errors

    def detect_image_quality_issues(self, image: Image.Image) -> List[str]:
        """
        Detect image quality issues that might affect verification
        Returns: list of quality warnings
        """
        warnings = []
        
        try:
            img_array = np.array(image)
            
            # Convert to grayscale for analysis
            if len(img_array.shape) == 3:
                gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            else:
                gray = img_array
            
            # Check for blurriness using Laplacian variance
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            if laplacian_var < 100:
                warnings.append("Image appears blurry - text may be difficult to read")
            
            # Check brightness
            mean_brightness = np.mean(gray)
            if mean_brightness < 50:
                warnings.append("Image is too dark - may affect text extraction")
            elif mean_brightness > 200:
                warnings.append("Image is too bright - may cause text extraction issues")
            
            # Check contrast
            contrast = np.std(gray)
            if contrast < 30:
                warnings.append("Low contrast detected - text may be hard to distinguish")
            
            # Check for document edges (basic edge detection)
            edges = cv2.Canny(gray, 50, 150)
            edge_density = np.sum(edges > 0) / (gray.shape[0] * gray.shape[1])
            if edge_density < 0.01:
                warnings.append("Document edges not clearly detected - ensure document is properly framed")
            
        except Exception as e:
            logger.warning(f"Error in image quality analysis: {e}")
        
        return warnings

    def validate_ocr_results(self, raw_text: str, extracted_data: Dict) -> Tuple[bool, List[str]]:
        """
        Validate OCR extraction results
        Returns: (is_valid, warnings)
        """
        warnings = []
        
        # Check if any text was extracted
        if not raw_text or len(raw_text.strip()) < self.min_text_length:
            warnings.append("Very little or no text extracted - image may be poor quality")
            return False, warnings
        
        # Check for common OCR errors
        if extracted_data.get("ID Number") == "Not found":
            warnings.append("Could not detect ID number - ensure it's clearly visible")
        
        if extracted_data.get("Name") == "Not found":
            warnings.append("Could not detect name - ensure it's clearly visible")
        
        # Check for garbage text (too many special characters)
        special_char_ratio = sum(not c.isalnum() and not c.isspace() for c in raw_text) / len(raw_text)
        if special_char_ratio > 0.3:
            warnings.append("Text extraction contains many errors - please upload a clearer image")
        
        return len(warnings) == 0, warnings

    def handle_processing_errors(self, error: Exception, context: str) -> str:
        """
        Convert technical errors to user-friendly messages
        """
        error_str = str(error).lower()
        
        if "memory" in error_str or "out of memory" in error_str:
            return "Image too large for processing - please try a smaller image"
        elif "cuda" in error_str or "gpu" in error_str:
            return "Processing error - system will use CPU processing"
        elif "file" in error_str or "path" in error_str:
            return "File access error - please try uploading again"
        elif "timeout" in error_str:
            return "Processing took too long - please try with a simpler image"
        elif "opencv" in error_str or "cv2" in error_str:
            return "Image processing error - please ensure image is not corrupted"
        elif "ocr" in error_str or "easyocr" in error_str:
            return "Text extraction failed - please ensure text is clearly visible"
        else:
            return f"Processing error in {context}: {str(error)}"

    def get_user_guidance(self, error_type: str) -> str:
        """
        Provide specific guidance for common issues
        """
        guidance = {
            "blurry": "Please ensure the document is in focus and not blurry",
            "dark": "Please improve lighting or use a brighter image",
            "bright": "Please reduce lighting or use a darker image",
            "low_contrast": "Please ensure good contrast between text and background",
            "no_text": "Please ensure text is clearly visible and not too small",
            "no_edges": "Please ensure the entire document is visible in the frame",
            "too_large": "Please resize the image to under 5000x5000 pixels",
            "too_small": "Please use a higher resolution image (at least 100x100 pixels)",
            "corrupted": "Please try uploading the image again or use a different file"
        }
        
        return guidance.get(error_type, "Please ensure the document is clear and properly framed")

    def create_error_response(self, error_type: str, technical_details: str = None) -> Dict:
        """
        Create structured error response for UI
        """
        return {
            'success': False,
            'error_type': error_type,
            'user_message': self.get_user_guidance(error_type),
            'technical_details': technical_details,
            'suggestions': self.get_fix_suggestions(error_type)
        }

    def get_fix_suggestions(self, error_type: str) -> List[str]:
        """
        Get specific fix suggestions for error types
        """
        suggestions = {
            "blurry": [
                "Hold camera steady when taking photo",
                "Use document scanner instead of photo",
                "Ensure good lighting to reduce motion blur"
            ],
            "dark": [
                "Increase lighting or use brighter environment",
                "Adjust camera exposure settings",
                "Use flash if available"
            ],
            "bright": [
                "Reduce lighting or move away from direct light",
                "Adjust camera exposure down",
                "Avoid shooting directly into light sources"
            ],
            "low_contrast": [
                "Ensure text is dark and background is light",
                "Use better lighting to improve contrast",
                "Avoid shadows on the document"
            ],
            "no_text": [
                "Ensure text is large enough to read",
                "Check that text is not smudged or faded",
                "Use higher resolution camera"
            ]
        }
        
        return suggestions.get(error_type, ["Please upload a clear, well-lit image of the document"])
