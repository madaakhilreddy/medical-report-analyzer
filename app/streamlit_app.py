import os
import sys

# Add root directory to python path so 'src' can be imported
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import streamlit as st
import json

from src.ocr.ocr_pipeline import OCRPipeline
from src.llm.analyzer import MedicalReportLLMAnalyzer

st.set_page_config(page_title="Medical Report Analyzer", layout="wide", page_icon="🩺")

# ---------------- INIT ---------------- #

@st.cache_resource
def get_ocr_pipeline():
    return OCRPipeline()

@st.cache_resource
def get_llm_analyzer():
    return MedicalReportLLMAnalyzer()

# ---------------- UI ---------------- #

st.title("🩺 AI-Powered Medical Report Analyzer")

st.markdown("""
Upload your medical report and let our AI extract, structure, and explain the results for you.

> **Disclaimer:** This tool is for informational purposes only. Always consult a medical professional for advice.
""")

# ---------------- API KEY ---------------- #

if "GEMINI_API_KEY" not in os.environ:
    api_key = st.sidebar.text_input("Enter Gemini API Key", type="password")
    if api_key:
        os.environ["GEMINI_API_KEY"] = api_key
        st.sidebar.success("API Key saved!")
        st.rerun()
    else:
        st.sidebar.warning("Please enter your Gemini API Key to continue.")

# ---------------- FILE UPLOAD ---------------- #

uploaded_file = st.file_uploader(
    "Upload Medical Report (PDF or Image)",
    type=["pdf", "png", "jpg", "jpeg"]
)

if uploaded_file is not None:
    os.makedirs("data", exist_ok=True)

    file_path = os.path.join("data", uploaded_file.name)

    with open(file_path, "wb") as f:
        f.write(uploaded_file.read())

    st.success("File uploaded successfully!")

    # ---------------- ANALYZE BUTTON ---------------- #

    if st.button("Analyze Report", type="primary"):

        # -------- OCR -------- #
        with st.spinner("Extracting text from report..."):
            ocr = get_ocr_pipeline()
            extracted_text = ocr.process_file(file_path)

        with st.expander("📄 View Extracted Text"):
            st.text(extracted_text)

        # -------- LLM -------- #
        with st.spinner("Analyzing with AI..."):
            analyzer = get_llm_analyzer()
            result = analyzer.analyze(extracted_text)

        # ---------------- RESULT ---------------- #

        if not isinstance(result, dict):
            st.error("Unexpected response from AI")
            st.write(result)
            st.stop()

        if "error" in result:
            st.error(f"Error: {result['error']}")

            if "raw_output" in result:
                with st.expander("⚠️ Raw LLM Output"):
                    st.text(result["raw_output"])

        else:
            # -------- SUMMARY -------- #
            st.header("📊 Analysis Summary")
            st.info(result.get("summary", "No summary available."))

            # -------- ABNORMALITIES -------- #
            st.header("🚨 Abnormal Findings & Explanations")

            abnormalities = result.get("abnormalities", [])

            if not abnormalities:
                st.success("No abnormal findings detected.")
            else:
                for ab in abnormalities:
                    with st.expander(f"{ab.get('test_name')} - {ab.get('status')}"):
                        st.markdown(f"**Meaning:** {ab.get('meaning')}")

                        st.markdown("**Possible Causes:**")
                        for cause in ab.get('possible_causes', []):
                            st.markdown(f"- {cause}")

                        st.markdown("**Suggestions:**")
                        for sug in ab.get('suggestions', []):
                            st.markdown(f"- {sug}")

            # -------- STRUCTURED DATA -------- #
            st.header("📋 All Extracted Data")

            data = result.get("structured_data", [])

            if data:
                st.dataframe(data)
            else:
                st.warning("No structured data found.")