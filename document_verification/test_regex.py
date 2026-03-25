import re

raw_text = """भारत सरकार
Goverment of India
ANIL SHARMA
DOB
25/10/2004
Male
3871
8082  9388
मेरा आधार,
मेरी  पहचान   ."""

print("Testing exact regex on Aadhaar text:")
aadhar_match1 = re.search(r'(?<!\d)(\d{4})\s+(\d{4})\s+(\d{4})(?!\d)', raw_text)
print("Original Regex:", aadhar_match1.groups() if aadhar_match1 else None)

# With more flexible separators
aadhar_match2 = re.search(r'(?:^|[^\d])(\d{4})[\s:.,|_-]+(\d{4})[\s:.,|_-]+(\d{4})(?:[^\d]|$)', raw_text)
print("Flexible Regex:", aadhar_match2.groups() if aadhar_match2 else None)

# Name Extraction Testing
name = "Not found"
for line in raw_text.split('\n'):
    line_clean = line.strip()
    match = re.search(r'(Name)[\s:.-]*([A-Za-z\s]+)', line_clean, re.IGNORECASE)
    if match:
        name = match.group(2).strip().title()
        break
if name == "Not found":
    for line in raw_text.split('\n'):
        line_clean = line.strip()
        # Full caps name or Title Case
        if re.match(r'^[A-Z][a-zA-Z]*\s+[A-Z][a-zA-Z]*(\s+[A-Z][a-zA-Z]*)?$', line_clean):
            # Exclude common non-name terms
            if line_clean.upper() not in ["GOVERMENT OF INDIA", "GOVERNMENT OF INDIA"]:
                name = line_clean
                break
print("Extracted Name:", name)
