import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import streamlit as st
import json
import os

from src.ocr.ocr_pipeline import OCRPipeline
from src.structuring.parser import MedicalReportParser
from src.detection.abnormality_detector import AbnormalityDetector

st.set_page_config(page_title="Medical Report Analyzer", layout="wide")

st.title("🧠 AI Medical Report Analyzer")
st.write("Upload a medical report (PDF) and get structured insights")

uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

if uploaded_file is not None:
    # Save uploaded file temporarily
    file_path = os.path.join("data", uploaded_file.name)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.read())

    st.success("File uploaded successfully!")

    # Initialize pipeline
    ocr = OCRPipeline()
    parser = MedicalReportParser()
    detector = AbnormalityDetector()

    # Step 1: Extract Text
    extracted_text = ocr.process_file(file_path)

    with st.expander("📄 Extracted Text"):
        st.text(extracted_text)

    # Step 2: Structure Data
    structured_data = parser.parse(extracted_text)

    st.subheader("📊 Structured Data")
    st.json(structured_data)

    # Step 3: Detect Abnormalities
    results = detector.detect(structured_data)

    st.subheader("🚨 Abnormality Detection")

    for item in results:
        test = item["test"]
        status = item["status"]
        value = item["value"]
        range_ = item["range"]

        if "HIGH" in status:
            st.error(f"{test}: {value} ({range_}) → {status}")
        elif "LOW" in status:
            st.warning(f"{test}: {value} ({range_}) → {status}")
        else:
            st.success(f"{test}: {value} ({range_}) → {status}")
        
    high = sum(1 for i in results if "HIGH" in i["status"])
    low = sum(1 for i in results if "LOW" in i["status"])

    st.info(f"⚠️ {high} High values, {low} Low values detected")