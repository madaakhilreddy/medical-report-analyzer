import fitz  # PyMuPDF

class PDFProcessor:
    def extract_text_from_pdf(self, pdf_path):
        """Extract text directly from PDF (no OCR)"""
        doc = fitz.open(pdf_path)
        full_text = ""

        for page in doc:
            text = page.get_text()
            full_text += text + "\n"

        return full_text