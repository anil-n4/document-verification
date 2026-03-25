import easyocr
import re
import cv2
import numpy as np
import logging

# Initialize the EasyOCR reader (it will download models on first run if not present)
# Using gpu=False for better compatibility unless user has a configured CUDA environment
reader = easyocr.Reader(['en', 'hi'], gpu=False, verbose=False)

def extract_text(preprocessed_img):
    """
    Extract text using EasyOCR and parse Name and ID Number.
    """
    # EasyOCR readtext accepts raw numpy arrays.
    results = reader.readtext(preprocessed_img, detail=0)
    raw_text = "\n".join(results)

    extracted_data = {
        "Name": "Not found",
        "ID Number": "Not found"
    }

    if not results:
        return raw_text, extracted_data

    # Check for Aadhaar specifically (12-digit numbers split by spaces or newlines)
    # This handles cases where OCR outputs chunks like "1234\n5678  9012"
    aadhar_match = re.search(r'(?:^|[^\d])(\d{4})[\s:.,|_-]+(\d{4})[\s:.,|_-]+(\d{4})(?:[^\d]|$)', raw_text)
    if aadhar_match:
        extracted_data["ID Number"] = f"{aadhar_match.group(1)} {aadhar_match.group(2)} {aadhar_match.group(3)}"
    else:
        # Heuristic 1: Find ID Number
        # Look for common ID prefixes, or an 8-15 character alphanumeric string
        for line in results:
            line_clean = line.strip()
            
            # Check for explicit ID indicators
            match = re.search(r'(ID|No|Number|Document)[\s:.-]*([A-Z0-9]{5,15})', line_clean, re.IGNORECASE)
            if match:
                extracted_data["ID Number"] = match.group(2).upper()
                break
                
            # Fallback: find isolated alphanumeric sequence
            if len(line_clean) >= 8 and len(line_clean) <= 15 and line_clean.isalnum():
                # Check if it has at least one digit so it's an ID
                if any(c.isdigit() for c in line_clean):
                    extracted_data["ID Number"] = line_clean.upper()
                    break

    # Heuristic 2: Find Name
    # Look for Name keyword
    name_found = False
    for i, line in enumerate(results):
        line_clean = line.strip()
        match = re.search(r'(Name)[\s:.-]*([A-Za-z\s]+)', line_clean, re.IGNORECASE)
        if match:
            extracted_data["Name"] = match.group(2).strip().title()
            name_found = True
            break
    
    # Fallback to finding proper nouns (two capitalized words)
    if not name_found:
        for line in results:
            line_clean = line.strip()
            # Stop if we hit something that looks like an ID
            if line_clean == extracted_data["ID Number"]:
                continue
            
            # Pattern for First Last name (Supports full caps like ANIL SHARMA or Title Case like John Doe)
            if re.match(r'^[A-Z][a-zA-Z]*\s+[A-Z][a-zA-Z]*(\s+[A-Z][a-zA-Z]*)?$', line_clean):
                # Exclude common non-name UI text
                if line_clean.upper() not in ["GOVERMENT OF INDIA", "GOVERNMENT OF INDIA", "REPUBLIC OF INDIA"]:
                    extracted_data["Name"] = line_clean
                    break
                
    return raw_text, extracted_data
