import easyocr
import cv2
import numpy as np
from PIL import Image
import os

class OCREngine:
    def __init__(self):
        # Initialize EasyOCR reader
        self.reader = easyocr.Reader(['en'])

    def load_image(self, file_path):
        """Load image from path"""
        if file_path.lower().endswith(('.png', '.jpg', '.jpeg')):
            image = cv2.imread(file_path)
            return image
        else:
            raise ValueError("Unsupported file format")

    def preprocess_image(self, image):
        """Apply preprocessing to improve OCR accuracy"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Noise removal
        denoised = cv2.GaussianBlur(gray, (5, 5), 0)

        # Thresholding
        _, thresh = cv2.threshold(denoised, 150, 255, cv2.THRESH_BINARY)

        return thresh

    def extract_text(self, image):
        """Run OCR"""
        results = self.reader.readtext(image)

        extracted_text = []
        for (bbox, text, prob) in results:
            extracted_text.append(text)

        return "\n".join(extracted_text)

    def process_image(self, file_path):
        image = self.load_image(file_path)
        processed = self.preprocess_image(image)
        text = self.extract_text(processed)
        return text