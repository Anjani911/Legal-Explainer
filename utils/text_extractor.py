"""
Text extraction utilities for PDFs and images using PyMuPDF and Tesseract OCR
"""

import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
import os
import streamlit as st
from typing import Optional, List, Tuple
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TextExtractor:
    """Handles text extraction from PDFs and images"""
    
    def __init__(self):
        # Configure Tesseract path if needed (for Windows)
        self._configure_tesseract()
        
    def _configure_tesseract(self):
        """Configure Tesseract path for Windows"""
        try:
            # Test if tesseract is in PATH
            pytesseract.get_tesseract_version()
        except pytesseract.TesseractNotFoundError:
            # Try common Windows installation paths
            possible_paths = [
                r"C:\Program Files\Tesseract-OCR\tesseract.exe",
                r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
                r"C:\Tesseract-OCR\tesseract.exe"
            ]
            
            tesseract_found = False
            for path in possible_paths:
                if os.path.exists(path):
                    pytesseract.pytesseract.tesseract_cmd = path
                    try:
                        pytesseract.get_tesseract_version()
                        tesseract_found = True
                        logger.info(f"Tesseract found at: {path}")
                        break
                    except:
                        continue
            
            if not tesseract_found:
                st.error("""
                Tesseract OCR not found. Please install Tesseract OCR:
                1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
                2. Install to C:\\Program Files\\Tesseract-OCR\\
                3. Or add tesseract.exe to your system PATH
                """)
                st.stop()
    
    def extract_from_pdf(self, pdf_file) -> Tuple[str, bool]:
        """
        Extract text from PDF using PyMuPDF
        
        Args:
            pdf_file: Uploaded PDF file from streamlit
            
        Returns:
            Tuple of (extracted_text, success_flag)
        """
        try:
            # Read the PDF file
            pdf_bytes = pdf_file.read()
            
            # Open PDF with PyMuPDF
            pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")
            
            extracted_text = ""
            
            # Extract text from each page
            for page_num in range(pdf_document.page_count):
                page = pdf_document[page_num]
                text = page.get_text()
                
                if text.strip():  # If text extraction worked
                    extracted_text += f"\n--- Page {page_num + 1} ---\n"
                    extracted_text += text
                else:
                    # Fallback to OCR if no text found
                    st.info(f"No text found on page {page_num + 1}, attempting OCR...")
                    pix = page.get_pixmap()
                    img_data = pix.tobytes("png")
                    img = Image.open(io.BytesIO(img_data))
                    ocr_text = pytesseract.image_to_string(img)
                    extracted_text += f"\n--- Page {page_num + 1} (OCR) ---\n"
                    extracted_text += ocr_text
            
            pdf_document.close()
            
            if not extracted_text.strip():
                return "No text could be extracted from the PDF.", False
                
            return extracted_text, True
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            return f"Error extracting text from PDF: {str(e)}", False
    
    def extract_from_image(self, image_file) -> Tuple[str, bool]:
        """
        Extract text from image using Tesseract OCR
        
        Args:
            image_file: Uploaded image file from streamlit
            
        Returns:
            Tuple of (extracted_text, success_flag)
        """
        try:
            # Open the image
            image = Image.open(image_file)
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Extract text using OCR
            extracted_text = pytesseract.image_to_string(image)
            
            if not extracted_text.strip():
                return "No text could be extracted from the image.", False
                
            return extracted_text, True
            
        except Exception as e:
            logger.error(f"Error extracting text from image: {str(e)}")
            return f"Error extracting text from image: {str(e)}", False
    
    def extract_text(self, uploaded_file) -> Tuple[str, bool]:
        """
        Main method to extract text from uploaded file
        
        Args:
            uploaded_file: Streamlit uploaded file
            
        Returns:
            Tuple of (extracted_text, success_flag)
        """
        if uploaded_file is None:
            return "No file uploaded.", False
        
        file_type = uploaded_file.type
        
        if file_type == "application/pdf":
            return self.extract_from_pdf(uploaded_file)
        elif file_type.startswith("image/"):
            return self.extract_from_image(uploaded_file)
        else:
            return f"Unsupported file type: {file_type}", False
    
    def preprocess_text(self, text: str) -> str:
        """
        Basic text preprocessing
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if line:  # Skip empty lines
                cleaned_lines.append(line)
        
        # Join lines and normalize spacing
        cleaned_text = ' '.join(cleaned_lines)
        
        # Remove multiple spaces
        import re
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
        
        return cleaned_text.strip()