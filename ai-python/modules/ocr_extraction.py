import re
import cv2
import numpy as np
import logging
import unicodedata

logger = logging.getLogger(__name__)

def _is_likely_hindi(text: str) -> bool:
    """Check if a string contains mostly Devanagari characters."""
    devanagari = sum(1 for c in text if '\u0900' <= c <= '\u097F')
    return devanagari > len(text) * 0.4

def _clean_line(text: str) -> str:
    """Remove non-printable chars, collapse spaces."""
    text = ''.join(c if c.isprintable() else ' ' for c in text)
    return ' '.join(text.split()).strip()

def extract_text(preprocessed_img, reader=None):
    """
    Extract text using EasyOCR for both English and Hindi (Aadhaar-optimised).
    Returns: (raw_text, extracted_data)
    """
    import easyocr
    if reader is None:
        reader = easyocr.Reader(['en', 'hi'], gpu=False, verbose=False)

    # readtext with detail=1 gives (bbox, text, confidence)
    results_detail = reader.readtext(preprocessed_img, detail=1, paragraph=False)

    # Separate high-confidence results and build raw text
    all_lines   = []
    en_lines    = []  # English / digit lines only

    for (_, text, conf) in results_detail:
        clean = _clean_line(text)
        if not clean:
            continue
        all_lines.append(clean)
        # Keep lines that are predominantly ASCII (English / digits)
        ascii_ratio = sum(1 for c in clean if ord(c) < 128) / max(len(clean), 1)
        if ascii_ratio > 0.6:
            en_lines.append(clean)

    raw_text = "\n".join(all_lines)

    extracted_data = {
        "Name":      "Not found",
        "ID Number": "Not found",
        "DOB":       "Not found",
        "Gender":    "Not found",
    }

    if not all_lines:
        return raw_text, extracted_data

    # ------------------------------------------------------------------ #
    # 1. Aadhaar Number  — 12 digits in groups of 4 (may be split across  #
    #    multiple OCR tokens or merged, may use X/x masking on first 8)   #
    # ------------------------------------------------------------------ #
    # Join all English lines into one search string
    en_blob = " ".join(en_lines)
    all_blob = " ".join(all_lines)

    # Pattern A: XXXX XXXX XXXX  (digits or X for masked)
    aadhaar_pat = re.compile(
        r'(?<!\d)'
        r'([0-9X]{4})[^0-9X]{0,3}([0-9X]{4})[^0-9X]{0,3}([0-9]{4})'
        r'(?!\d)',
        re.IGNORECASE
    )
    m = aadhaar_pat.search(en_blob) or aadhaar_pat.search(all_blob)
    if m:
        extracted_data["ID Number"] = f"{m.group(1)} {m.group(2)} {m.group(3)}"

    # Pattern B: continuous 12-digit string
    if extracted_data["ID Number"] == "Not found":
        m12 = re.search(r'(?<!\d)(\d{12})(?!\d)', en_blob)
        if m12:
            d = m12.group(1)
            extracted_data["ID Number"] = f"{d[:4]} {d[4:8]} {d[8:]}"

    # ------------------------------------------------------------------ #
    # 2. Date of Birth  — DD/MM/YYYY  or  DD-MM-YYYY  or  YYYY           #
    # ------------------------------------------------------------------ #
    dob_pat = re.compile(
        r'(?:DOB|D\.O\.B|Date of Birth|Birth)[:\s]*'
        r'(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{4}|\d{4})',
        re.IGNORECASE
    )
    dm = dob_pat.search(all_blob)
    if not dm:
        # bare date pattern
        dm = re.search(r'(\d{1,2}[/\-]\d{1,2}[/\-]\d{4})', en_blob)
    if dm:
        extracted_data["DOB"] = dm.group(1) if dm.lastindex == 1 else dm.group(0)

    # ------------------------------------------------------------------ #
    # 3. Gender                                                           #
    # ------------------------------------------------------------------ #
    gen_pat = re.compile(r'\b(Male|Female|MALE|FEMALE|M|F)\b')
    gm = gen_pat.search(all_blob)
    if gm:
        g = gm.group(1).upper()
        extracted_data["Gender"] = "Male" if g in ("MALE", "M") else "Female"

    # ------------------------------------------------------------------ #
    # 4. Name — most tricky  (Aadhaar shows name in English on line after #
    #    "Government of India" header, or next to the photo)              #
    # ------------------------------------------------------------------ #
    # Blacklist of non-name English lines
    BLACKLIST = {
        "GOVERNMENT OF INDIA", "GOVT OF INDIA", "UNIQUE IDENTIFICATION",
        "UIDAI", "AUTHORITY OF INDIA", "AADHAAR", "AADHAR",
        "DOB", "DATE OF BIRTH", "MALE", "FEMALE", "YEAR OF BIRTH",
        "VID", "DOWNLOAD", "ENROLMENT", "MOBILE",
    }

    name_keyword_pat = re.compile(
        r'(?:^|\n)([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+){1,3})\s*$',
        re.MULTILINE
    )

    # Try keyword-based first
    name_pat = re.compile(r'(?:Name|नाम)[:\s]+([A-Za-z\s]{4,40})', re.IGNORECASE)
    nm = name_pat.search(all_blob)
    if nm:
        cand = nm.group(1).strip().title()
        if cand.upper() not in BLACKLIST:
            extracted_data["Name"] = cand

    # Fallback: look for proper-noun lines in English
    if extracted_data["Name"] == "Not found":
        for line in en_lines:
            line_up = line.upper().strip()
            if line_up in BLACKLIST:
                continue
            # 2-4 capitalized words, only letters
            if re.match(r'^[A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){1,3}$', line.strip()):
                extracted_data["Name"] = line.strip().title()
                break

    # ------------------------------------------------------------------ #
    # 5. Filter raw_text — show English lines first, then transliterated  #
    # ------------------------------------------------------------------ #
    en_raw  = "\n".join(en_lines) if en_lines else ""
    hi_raw  = "\n".join(l for l in all_lines if l not in en_lines)
    display_raw = en_raw
    if hi_raw:
        display_raw += "\n--- (Devanagari) ---\n" + hi_raw

    return display_raw if display_raw.strip() else raw_text, extracted_data
