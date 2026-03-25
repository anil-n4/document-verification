import cv2
import numpy as np
import os

def generate_ela(img_array, quality=90):
    """
    Error Level Analysis (ELA)
    Saves the image at a specific JPEG compression quality, then
    compares it to the original image to detect discrepancies.
    Returns the ELA heatmap as a numpy array.
    """
    temp_filename = "temp_ela.jpg"
    
    # Save the image at the given quality
    cv2.imwrite(temp_filename, img_array, [cv2.IMWRITE_JPEG_QUALITY, quality])
    
    # Read the compressed image
    compressed_img = cv2.imread(temp_filename)
    
    # Clean up the temp file
    if os.path.exists(temp_filename):
        try:
            os.remove(temp_filename)
        except Exception:
            pass
        
    # Resize compressed_img if dimensions changed (rare, mostly safety)
    if img_array.shape != compressed_img.shape:
        compressed_img = cv2.resize(compressed_img, (img_array.shape[1], img_array.shape[0]))

    # Calculate difference between original and compressed
    diff = cv2.absdiff(img_array, compressed_img)
    
    # Convert to grayscale to create a single-channel heatmap
    gray_diff = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    
    # Enhance the difference
    max_diff = np.max(gray_diff)
    if max_diff == 0:
        max_diff = 1
    
    # Scale to 0-255
    ela_heatmap = (gray_diff / max_diff) * 255.0
    ela_heatmap = np.uint8(ela_heatmap)
    
    # Apply a colormap for better visualization in UI
    colored_heatmap = cv2.applyColorMap(ela_heatmap, cv2.COLORMAP_HOT)
    
    return colored_heatmap
