import pytesseract
from pdf2image import convert_from_path
from typing import List, Dict
import os

class TextExtractor:
    @staticmethod
    def extract_from_pdf(file_path: str) -> List[Dict[str, str]]:
        """
        Extract text from PDF using OCR if necessary.
        Returns a list of pages with text content.
        """
        pages_content = []
        try:
            # Convert PDF to images for OCR (robust fallback)
            # In a real scenario, we might try pypdf first for text-based PDFs
            images = convert_from_path(file_path)
            
            for i, image in enumerate(images):
                text = pytesseract.image_to_string(image)
                pages_content.append({
                    "page": i + 1,
                    "content": text,
                    "source": os.path.basename(file_path)
                })
        except Exception as e:
            print(f"Error extracting PDF: {e}")
            # Fallback or re-raise
            
        return pages_content

    @staticmethod
    def extract_from_text(file_path: str) -> str:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
