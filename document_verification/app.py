import streamlit as st
import cv2
import numpy as np
import os
import time
import uuid
import json
from PIL import Image
import pandas as pd

# Import our enhanced custom modules
import importlib
from modules import ocr_extraction
importlib.reload(ocr_extraction)
from modules.preprocessing import preprocess_image
from modules.ocr_extraction import extract_text
from modules.forgery_detection import generate_ela
from modules.validation import validate_id
from modules.decision_engine import DecisionEngine, VerificationResult
from modules.error_handler import ErrorHandler
from modules.audit_logger import AuditLogger
from modules.confidence_scorer import ConfidenceScorer

# Initial Setup
st.set_page_config(
    page_title="AI Document Verification System", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize enhanced modules
@st.cache_resource
def initialize_system():
    """Initialize system components"""
    return {
        'decision_engine': DecisionEngine(),
        'error_handler': ErrorHandler(),
        'audit_logger': AuditLogger()
    }

system = initialize_system()

# Session management
if 'session_id' not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())[:8]
if 'verification_history' not in st.session_state:
    st.session_state.verification_history = []

st.title("🛡️ AI Document Verification System")
st.markdown("**Industry-Ready Document Authentication & Validation Platform**")
st.markdown("Upload a document image to verify its authenticity with confidence scoring and explainable results.")

# Sidebar with system status and history
with st.sidebar:
    st.header("System Status")
    st.success("✅ All Systems Operational")
    
    st.subheader("Session Info")
    st.write(f"Session ID: `{st.session_state.session_id}`")
    
    if st.session_state.verification_history:
        st.subheader("Recent Verifications")
        for i, result in enumerate(st.session_state.verification_history[-3:]):
            status_icon = system['decision_engine'].get_status_icon(result['status'])
            st.write(f"{status_icon} {result['status']} ({result['confidence']:.0%})")
    
    if st.button("Clear History"):
        st.session_state.verification_history = []
        st.rerun()

# Ensure required folders exist
os.makedirs("sample_docs", exist_ok=True)
os.makedirs("models", exist_ok=True)
os.makedirs("database", exist_ok=True)

# Generate dummy DB if doesn't exist just in case
if not os.path.exists("database/database.csv"):
    with open("database/database.csv", "w") as f:
        f.write("ID,Name\n123456789,John Doe\n")

# Generate CNN if missing just in case
if not os.path.exists("models/cnn_model.h5"):
    try:
        from generate_model import create_and_save_model
        create_and_save_model()
    except Exception as e:
        st.warning(f"Could not automatically generate CNN model: {e}")

# Main uploader
uploaded_file = st.file_uploader("Upload Document (JPG, PNG, PDF)", type=["jpg", "jpeg", "png", "pdf"])

if uploaded_file is not None:
    try:
        # Load image
        # Note: PDF handling would typically require pdf2image. 
        # For simplicity in this script we try to open it as an image directly since PIL sometimes fails on PDF.
        # Streamlit file uploader returns varied formats.
        # Convert to RGB to drop any 4th Alpha channel (transparency)
        image = Image.open(uploaded_file).convert('RGB')
        
        # Create two columns for visual display
        col1, col2 = st.columns(2)
        
        # We need numpy arrays for processing
        img_array = np.array(image)
        if len(img_array.shape) == 3 and img_array.shape[2] == 3:
            img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        else:
            img_bgr = cv2.cvtColor(img_array, cv2.COLOR_GRAY2BGR)
            
        with col1:
            st.subheader("Original Document")
            st.image(image, use_column_width=True)
            
        with st.spinner('🔍 Analyzing Document...'):
            start_time = time.time()
            
            # Step 1: Image validation and quality check
            is_valid, validation_errors = system['error_handler'].validate_image(image)
            if not is_valid:
                for error in validation_errors:
                    st.error(error)
                st.stop()
            
            # Check image quality
            quality_warnings = system['error_handler'].detect_image_quality_issues(image)
            if quality_warnings:
                with st.warning("Image Quality Warnings:"):
                    for warning in quality_warnings:
                        st.write(f"• {warning}")
            
            # Step 2: Preprocessing
            preprocessed, original_array = preprocess_image(image)
            
            # Step 3: Forgery Detection (ELA)
            ela_heatmap = generate_ela(img_bgr)
            
            # Now display the ELA heatmap in the second column
            with col2:
                st.subheader("Forgery Analysis Heatmap")
                st.image(ela_heatmap, use_column_width=True, channels="BGR" if len(ela_heatmap.shape)==3 else "GRAY")
            
            # Step 4: OCR Extraction
            raw_text, extracted_data = extract_text(preprocessed)
            
            # Validate OCR results
            ocr_valid, ocr_warnings = system['error_handler'].validate_ocr_results(raw_text, extracted_data)
            if not ocr_valid:
                with st.warning("OCR Extraction Issues:"):
                    for warning in ocr_warnings:
                        st.write(f"• {warning}")
            
            # Step 5: Database Validation
            db_status = validate_id(extracted_data["ID Number"], extracted_data["Name"])
            
            # Step 6: Decision Engine Analysis
            ocr_data = {
                'raw_text': raw_text,
                'extracted_data': extracted_data
            }
            
            result = system['decision_engine'].make_decision(ocr_data, ela_heatmap, db_status)
            processing_time = time.time() - start_time
            
            # Step 7: Log results
            system['audit_logger'].log_verification_result(
                system['decision_engine'].to_dict(result),
                st.session_state.session_id,
                extracted_data,
                processing_time
            )
            
            # Add to session history
            st.session_state.verification_history.append(system['decision_engine'].to_dict(result))
            
        # --- Enhanced Results Dashboard ---
        st.markdown("---")
        
        # Main Status Display
        status_color = system['decision_engine'].get_status_color(result.status)
        status_icon = system['decision_engine'].get_status_icon(result.status)
        
        st.markdown(f"### {status_icon} Verification Status: {result.status}")
        
        # Create status indicator with color
        st.markdown(f"""
        <div style="
            background-color: {status_color};
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            margin-bottom: 20px;
        ">
            <h2 style="margin: 0; color: white;">{result.status}</h2>
            <p style="margin: 5px 0; color: white;">Confidence: {result.confidence:.0%} | Risk Level: {result.risk_percentage}%</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Metrics Row
        metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
        
        with metric_col1:
            st.metric(
                label="📄 Extracted Name", 
                value=extracted_data["Name"],
                delta="Valid" if extracted_data["Name"] != "Not found" else "Not Found"
            )
        
        with metric_col2:
            st.metric(
                label="🆔 Extracted ID", 
                value=extracted_data["ID Number"],
                delta="Valid" if extracted_data["ID Number"] != "Not found" else "Not Found"
            )
        
        with metric_col3:
            st.metric(
                label="⚡ Processing Time", 
                value=f"{processing_time:.2f}s",
                delta=None
            )
        
        with metric_col4:
            st.metric(
                label="📊 Overall Confidence", 
                value=f"{result.confidence:.0%}",
                delta="High" if result.confidence > 0.7 else "Medium" if result.confidence > 0.4 else "Low"
            )
        
        # Module Confidence Breakdown
        st.subheader("🔍 Module Analysis")
        conf_col1, conf_col2, conf_col3 = st.columns(3)
        
        with conf_col1:
            st.metric(
                label="OCR Confidence",
                value=f"{result.module_scores['ocr']:.0%}",
                delta=None
            )
            st.progress(result.module_scores['ocr'])
        
        with conf_col2:
            st.metric(
                label="Image Analysis",
                value=f"{result.module_scores['ela']:.0%}",
                delta=None
            )
            st.progress(result.module_scores['ela'])
        
        with conf_col3:
            st.metric(
                label="Database Check",
                value=f"{result.module_scores['database']:.0%}",
                delta=None
            )
            st.progress(result.module_scores['database'])
        
        # Explanations
        if result.explanations:
            st.subheader("📝 Analysis Details")
            user_friendly_explanations = system['decision_engine'].format_explanations_for_user(result.explanations)
            for explanation in user_friendly_explanations:
                st.write(f"• {explanation}")
        
        # Manual Review Alert
        if result.requires_manual_review:
            st.warning("⚠️ **Manual Review Required** - This document requires human verification due to confidence concerns.")
        
        # Technical Details (Expandable)
        with st.expander("🔧 Technical Details"):
            tech_col1, tech_col2 = st.columns(2)
            
            with tech_col1:
                st.markdown("**Raw OCR Output**")
                st.text_area("", raw_text, height=150, disabled=True)
                
                st.markdown("**Database Status**")
                st.write(db_status)
            
            with tech_col2:
                st.markdown("**Processing Metadata**")
                st.json({
                    "Status": result.status,
                    "Confidence": result.confidence,
                    "Risk Percentage": result.risk_percentage,
                    "Processing Time (ms)": processing_time * 1000,
                    "Image Dimensions": image.size,
                    "Session ID": st.session_state.session_id,
                    "Module Scores": result.module_scores
                })
        
        # Action Buttons
        st.subheader("🎯 Actions")
        action_col1, action_col2, action_col3 = st.columns(3)
        
        with action_col1:
            if st.button("📥 Download Report"):
                # Generate downloadable report
                report_data = {
                    'verification_result': system['decision_engine'].to_dict(result),
                    'extracted_data': extracted_data,
                    'timestamp': result.timestamp,
                    'session_id': st.session_state.session_id
                }
                st.download_button(
                    label="Download JSON Report",
                    data=json.dumps(report_data, indent=2),
                    file_name=f"verification_report_{st.session_state.session_id}.json",
                    mime="application/json"
                )
        
        with action_col2:
            if st.button("🔄 Verify Another Document"):
                st.rerun()
        
        with action_col3:
            if st.button("📊 View Audit Log"):
                history = system['audit_logger'].get_verification_history(10)
                if history:
                    st.write("Recent verification history:")
                    for entry in history:
                        st.write(f"- {entry.get('timestamp', 'Unknown')}: {entry.get('result', {}).get('status', 'Unknown')}")
                else:
                    st.write("No verification history found.")
    except Exception as e:
        st.error(f"Error processing the file: {e}. Please ensure it is a valid image format.")
