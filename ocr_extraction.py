from paddleocr import PaddleOCR
from pathlib import Path

class PatentOCR:
    def __init__(self):
        self.ocr = PaddleOCR(use_angle_cls=True, lang='en')
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from patent document"""
        result = self.ocr.ocr(file_path, cls=True)
        
        # Combine all extracted text
        text = "\n".join([line[0][1] for page in result for line in page])
        return text
    
    def extract_with_metadata(self, file_path: str) -> dict:
        """Extract text and confidence scores"""
        result = self.ocr.ocr(file_path, cls=True)
        
        return {
            "text": "\n".join([line[0][1] for page in result for line in page]),
            "confidence": [line[0][2] for page in result for line in page],
            "page_count": len(result)
        }
