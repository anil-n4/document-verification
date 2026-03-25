import requests
import os

# Test with a real image file
test_files = [
    "test_document.png",
    "test_document.jpg" 
]

for test_file in test_files:
    if os.path.exists(test_file):
        print(f"Testing with {test_file}...")
        
        # Read file as binary
        with open(test_file, 'rb') as f:
            file_data = f.read()
        
        # Try direct upload with proper headers
        try:
            response = requests.post(
                "http://localhost:3000/analyze",
                files={'file': (test_file, file_data, 'image/png')}
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text}")
        except Exception as e:
            print(f"Error: {e}")
        
        print("-" * 50)
    else:
        print(f"{test_file} not found")
