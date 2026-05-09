from .ocr_engine import OCREngine
from .pdf_processor import PDFProcessor

class OCRPipeline:
    def __init__(self):
        self.ocr = OCREngine()
        self.pdf_processor = PDFProcessor()

    def process_file(self, file_path):
        if file_path.lower().endswith(".pdf"):
            return self.pdf_processor.extract_text_from_pdf(file_path)
        else:
            return self.ocr.process_image(file_path)