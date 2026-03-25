#!/usr/bin/env python3
"""
Test script to verify the AI Document Verification System
"""

import requests
import json
import os

def test_health_endpoints():
    """Test health endpoints of both services"""
    print("Testing health endpoints...")
    
    # Test Python service
    try:
        response = requests.get("http://localhost:8000")
        print(f"✅ Python Service: {response.json()}")
    except Exception as e:
        print(f"❌ Python Service Error: {e}")
    
    # Test Node.js backend
    try:
        response = requests.get("http://localhost:3000/health")
        print(f"✅ Node.js Backend: {response.json()}")
    except Exception as e:
        print(f"❌ Node.js Backend Error: {e}")

def test_document_analysis():
    """Test document analysis with a sample image"""
    print("\nTesting document analysis...")
    
    # Create a simple test image if not exists
    test_image_path = "test_document.png"
    if not os.path.exists(test_image_path):
        from PIL import Image, ImageDraw, ImageFont
        import numpy as np
        
        # Create a simple test document
        img = Image.new('RGB', (800, 600), color='white')
        draw = ImageDraw.Draw(img)
        
        # Draw some text
        try:
            # Try to use a default font
            draw.text((50, 50), "GOVERNMENT OF INDIA", fill='black')
            draw.text((50, 100), "IDENTITY CARD", fill='black')
            draw.text((50, 200), "Name: John Doe", fill='black')
            draw.text((50, 250), "ID: 123456789", fill='black')
        except:
            # If font fails, just create a simple image
            pass
        
        img.save(test_image_path, "PNG")
        print(f"Created test image: {test_image_path}")
    
    # Test the analysis
    try:
        with open(test_image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post("http://localhost:3000/analyze", files=files)
            
        if response.status_code == 200:
            result = response.json()
            print("✅ Document Analysis Successful!")
            print(f"Decision: {result['data']['decision']}")
            print(f"Confidence: {result['data']['confidence_score']:.2f}")
            print(f"Processing Time: {result['data']['processing_time_ms']:.0f}ms")
        else:
            print(f"❌ Analysis failed: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Analysis Error: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("AI Document Verification System - Test")
    print("=" * 60)
    
    test_health_endpoints()
    test_document_analysis()
    
    print("\n" + "=" * 60)
    print("Test completed!")
    print("=" * 60)
