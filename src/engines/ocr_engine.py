"""
OCR Engine Module
==================

Pure text extraction engine using Tesseract OCR.
Extracts all text from images/documents without layout analysis.
"""

from typing import Dict, Any, List, Optional
from PIL import Image
import pytesseract

from src.engines.base import BaseEngine
from src.config import TESSERACT_PATH


# Configure pytesseract path
if TESSERACT_PATH.exists():
    pytesseract.pytesseract.tesseract_cmd = str(TESSERACT_PATH)


class OCREngine(BaseEngine):
    """
    Pure OCR engine for text extraction.
    
    Unlike LayoutEngine, this engine focuses on extracting ALL text
    without analyzing document structure or layout.
    """
    
    def __init__(self, mock_mode: bool = False, **kwargs):
        """
        Initialize OCR Engine.
        
        Args:
            mock_mode: If True, use mock data; if False, use real OCR
            **kwargs: Additional configuration
        """
        super().__init__(mock_mode=mock_mode, **kwargs)
    
    def _load_model(self) -> None:
        """
        No model loading needed - uses Tesseract directly.
        """
        # Verify Tesseract is available
        try:
            pytesseract.get_tesseract_version()
            print("✅ Tesseract OCR is available")
        except Exception as e:
            print(f"⚠️ Tesseract not found: {e}")
            print("   OCR will use mock mode")
    
    def _process_real(self, image: Image.Image, **kwargs) -> Dict[str, Any]:
        """
        Extract all text from image using Tesseract OCR.
        
        Args:
            image: PIL Image object
            **kwargs: Additional options
                - lang: Language code (default: 'eng+ind' for English + Indonesian)
                - config: Tesseract config string
        
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # Get language setting
            lang = kwargs.get('lang', 'eng+ind')
            
            # Extract text
            raw_text = pytesseract.image_to_string(
                image,
                lang=lang,
                config='--psm 6'  # Assume uniform block of text
            )
            
            # Extract text with bounding boxes (optional detailed output)
            data = pytesseract.image_to_data(
                image,
                lang=lang,
                output_type=pytesseract.Output.DICT
            )
            
            # Build word-level details
            words_with_boxes = []
            n_boxes = len(data['text'])
            
            for i in range(n_boxes):
                text = data['text'][i].strip()
                if text:  # Skip empty strings
                    conf = int(data['conf'][i])
                    if conf > 0:  # Skip low confidence (-1 means no text)
                        words_with_boxes.append({
                            'text': text,
                            'bbox': {
                                'x': data['left'][i],
                                'y': data['top'][i],
                                'width': data['width'][i],
                                'height': data['height'][i]
                            },
                            'confidence': conf / 100.0  # Normalize to 0-1
                        })
            
            return {
                'raw_text': raw_text.strip(),
                'words': words_with_boxes,
                'total_words': len(words_with_boxes),
                'language': lang,
                'engine': 'tesseract'
            }
            
        except Exception as e:
            print(f"❌ Error in OCR processing: {e}")
            # Don't fallback to mock in production - raise the error
            raise RuntimeError(f"OCR processing failed: {e}. Please ensure Tesseract is installed correctly.") from e
    
    def _process_mock(self, image: Image.Image, **kwargs) -> Dict[str, Any]:
        """
        Return mock OCR data for testing.
        """
        mock_text = """
        REPUBLIK INDONESIA
        PROVINSI DKI JAKARTA
        KOTA JAKARTA SELATAN
        
        NIK: 3174012345678901
        Nama: BUDI SANTOSO
        Tempat/Tgl Lahir: JAKARTA, 15-08-1990
        Jenis Kelamin: LAKI-LAKI
        Alamat: JL. SUDIRMAN NO. 123
        RT/RW: 001/002
        Kel/Desa: KEBAYORAN BARU
        Kecamatan: KEBAYORAN BARU
        Agama: ISLAM
        Status Perkawinan: BELUM KAWIN
        Pekerjaan: KARYAWAN SWASTA
        Kewarganegaraan: WNI
        Berlaku Hingga: SEUMUR HIDUP
        """
        
        return {
            'raw_text': mock_text.strip(),
            'words': [
                {'text': 'REPUBLIK', 'bbox': {'x': 100, 'y': 50, 'width': 80, 'height': 20}, 'confidence': 0.95},
                {'text': 'INDONESIA', 'bbox': {'x': 190, 'y': 50, 'width': 90, 'height': 20}, 'confidence': 0.96},
                {'text': 'NIK:', 'bbox': {'x': 100, 'y': 150, 'width': 40, 'height': 20}, 'confidence': 0.98},
                {'text': '3174012345678901', 'bbox': {'x': 150, 'y': 150, 'width': 150, 'height': 20}, 'confidence': 0.99},
            ],
            'total_words': 4,
            'language': 'eng+ind',
            'engine': 'mock'
        }
    
    def extract_text(self, image: Image.Image, **kwargs) -> str:
        """
        Convenience method to extract only the text string.
        
        Args:
            image: PIL Image object
            **kwargs: Additional options
        
        Returns:
            Extracted text as string
        """
        result = self.process(image, **kwargs)
        return result.get('raw_text', '')
