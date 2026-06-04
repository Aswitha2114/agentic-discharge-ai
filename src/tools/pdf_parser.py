"""PDF parsing and text extraction tools."""
import logging
import pdfplumber
import pytesseract
from pdf2image import convert_from_path
from PIL import Image

# Tesseract path - Windows
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

logger = logging.getLogger(__name__)

def extract_text_from_pdf(pdf_path: str) -> str:
    """Reads a PDF and extracts text from it, with fallback to OCR for scanned documents.
    
    Args:
        pdf_path: Absolute or relative path to the PDF file.
        
    Returns:
        The extracted text or an error message.
    """
    try:
        text = ""
        # 1. Try standard text extraction
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                if page_text:
                    text += f"--- Page {i+1} ---\n{page_text}\n"
        
        # 2. Fallback to OCR if no embedded text found (scanned PDF)
        if not text.strip():
            logger.info(f"No embedded text found in {pdf_path}. Falling back to OCR.")
            try:
                images = convert_from_path(pdf_path, dpi=100, thread_count=1)
                for i, img in enumerate(images):
                    ocr_text = pytesseract.image_to_string(img)
                    text += f"--- OCR Page {i+1} ---\n{ocr_text}\n"
            except Exception as ocr_e:
                logger.error(f"OCR failed for {pdf_path}: {ocr_e}")
                return f"ERROR: Document contains only images and OCR failed. Ensure Tesseract is installed. Details: {str(ocr_e)}"
                
        if not text.strip():
            return "ERROR: Document is entirely blank or unreadable."
            
        return text
    except Exception as e:
        logger.error(f"Failed to read PDF {pdf_path}: {e}")
        return f"ERROR: Failed to read PDF: {str(e)}"