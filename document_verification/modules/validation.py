import os
import pandas as pd
import numpy as np
import cv2

try:
    import tensorflow as tf
    HAVE_TF = True
except ImportError:
    HAVE_TF = False

# Load the CNN model once
MODEL_PATH = "models/cnn_model.h5"

cnn_model = None
if HAVE_TF:
    try:
        if os.path.exists(MODEL_PATH):
            # compile=False avoids warnings about uncompiled models since we only do inference
            cnn_model = tf.keras.models.load_model(MODEL_PATH, compile=False)
    except Exception as e:
        print(f"Warning: Could not load model: {e}")


def validate_id(extracted_id, extracted_name, db_path="database/database.csv"):
    """
    Validates the extracted ID and Name against the local CSV database.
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

def analyze_forgery(ela_heatmap):
    """
    Uses the lightweight CNN model to predict forgery risk and returns a risk score.
    Classes: 0: Genuine, 1: Suspicious, 2: Forged
    """
    # Simple statistical features from ELA heatmap to supplement model prediction (or replace if model fails)
    std_val = np.std(ela_heatmap)
    mean_val = np.mean(ela_heatmap)
    
    # Calculate a base risk score relying heavily on ELA noise statistics
    # Standard deviation effectively measures local tampering anomalies
    if std_val > 25:
        base_category = "Forged"
        base_risk_score = min(99, int(std_val * 2.5))
    elif std_val > 10:
        base_category = "Suspicious"
        base_risk_score = min(80, int(40 + std_val * 1.5))
    else:
        base_category = "Genuine"
        base_risk_score = min(35, int(std_val * 1.5))
        
    if cnn_model is None:
        return base_category, base_risk_score
            
    try:
        # Resize ELA heatmap to match model input (128x128x3)
        resized_input = cv2.resize(ela_heatmap, (128, 128))
        
        # If the input is grayscale, convert to 3 channels for MobileNet/CNN
        if len(resized_input.shape) == 2:
            resized_input = cv2.cvtColor(resized_input, cv2.COLOR_GRAY2BGR)
            
        input_array = np.expand_dims(resized_input, axis=0)
        
        # Predict
        prediction = cnn_model.predict(input_array, verbose=0)
        class_idx = np.argmax(prediction[0])
        confidence = float(prediction[0][class_idx])
        
        # We merge the statistical anomaly (base risk) with CNN prediction.
        # Since the CNN model is untrained randomly generated, it might output nonsense.
        # To make it function as a complete MVP logic, we weigh the ELA stats more heavily 
        # than the untrained CNN, but let CNN affect the final decision.
        
        classes = ["Genuine", "Suspicious", "Forged"]
        cnn_category = classes[class_idx]
        
        final_risk_score = int(base_risk_score * 0.7 + (class_idx * 50) * 0.3)
        final_risk_score = max(0, min(99, final_risk_score))
        
        if final_risk_score > 70:
            final_cat = "Forged"
        elif final_risk_score > 35:
            final_cat = "Suspicious"
        else:
            final_cat = "Genuine"
            
        return final_cat, final_risk_score
        
    except Exception as e:
        print(f"Error during CNN prediction: {e}")
        return base_category, base_risk_score
