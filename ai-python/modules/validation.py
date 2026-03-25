import os
import pandas as pd
import numpy as np
import cv2

# Database path
db_path = "database/database.csv"

def validate_id(extracted_id, extracted_name, database_path=None):
    """
    Validates the extracted ID and Name against the local CSV database.
    """
    if database_path is None:
        database_path = db_path
    
    status = "Validation Failed"
    
    if not os.path.exists(database_path):
        return "Database not found"
        
    try:
        df = pd.read_csv(database_path)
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
