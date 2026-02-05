import os
from pathlib import Path
from datetime import datetime

class PatentIngestion:
    def __init__(self, storage_path: str):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def upload_patent(self, file_path: str, patent_id: str) -> dict:
        """Upload a patent document and store metadata"""
        source = Path(file_path)
        dest = self.storage_path / f"{patent_id}{source.suffix}"
        
        # Copy file
        dest.write_bytes(source.read_bytes())
        
        return {
            "patent_id": patent_id,
            "file_path": str(dest),
            "uploaded_at": datetime.now().isoformat(),
            "file_size": dest.stat().st_size
        }
    
    def list_patents(self) -> list:
        """List all stored patents"""
        return [f.name for f in self.storage_path.glob("*")]
