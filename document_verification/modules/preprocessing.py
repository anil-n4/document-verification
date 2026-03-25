import cv2
import numpy as np
from PIL import Image

def preprocess_image(image: Image.Image):
    """
    Preprocess document image for OCR and analysis.
    - convert to grayscale
    - resize image
    - apply noise reduction
    - enhance contrast
    """
    # Convert PIL to OpenCV format
    img_array = np.array(image)
    if len(img_array.shape) == 3 and img_array.shape[2] == 3:
        img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)

    # 1. Convert to grayscale
    gray = cv2.cvtColor(img_array, cv2.COLOR_BGR2GRAY)

    # 2. Resize image (example: max width 1200 while maintaining aspect ratio)
    max_width = 1200
    height, width = gray.shape
    if width > max_width:
        scale = max_width / width
        new_width = int(width * scale)
        new_height = int(height * scale)
        gray = cv2.resize(gray, (new_width, new_height))

    # 3. Apply noise reduction
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # 4. Enhance contrast using CLAHE
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(blurred)

    return enhanced, img_array
