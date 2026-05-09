import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from src.ocr.ocr_pipeline import OCRPipeline
from src.structuring.parser import MedicalReportParser
from src.detection.abnormality_detector import AbnormalityDetector
import os
import json

def main():
    file_path = input("Enter path to medical report (image/pdf): ").strip()

    if not os.path.exists(file_path):
        print("❌ File not found")
        return

    # Phase 2
    pipeline = OCRPipeline()
    extracted_text = pipeline.process_file(file_path)

    print("\n--- Extracted Text ---\n")
    print(extracted_text)

    # Phase 3
    parser = MedicalReportParser()
    structured_data = parser.parse(extracted_text)

    print("\n--- Structured Data ---\n")
    print(json.dumps(structured_data, indent=2))

    # Save
    with open("data/structured_data.json", "w") as f:
        json.dump(structured_data, f, indent=2)

    print("\n✅ Structured data saved")

    detector = AbnormalityDetector()
    analysis = detector.detect(structured_data)

    print("\n--- Abnormality Detection ---\n")
    for item in analysis:
        print(f"{item['test']} → {item['status']}")

if __name__ == "__main__":
    main()